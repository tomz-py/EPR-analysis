# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

from pathlib import Path
from decimal import Decimal
import csv
import hashlib
import json
import shutil
import numpy as np
from reportlab.graphics.shapes import Drawing, String, Line, Rect, Group
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics import renderSVG
from reportlab.lib import colors

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = Path(r'data/local/legacy_exports')
OUT = ROOT / 'outputs' / 'epr_five_samples'
OUT.mkdir(parents=True, exist_ok=True)
INPUT_COPY = ROOT / 'work' / 'epr_batch_inputs'
INPUT_COPY.mkdir(exist_ok=True)
BUFFER_NAME = 'WT_IsdG_pH9_2_Mod_10_Kpi_12_2_26_5000G_Rec_At33dB_F_BUFFER_0.1.CSV'
SAMPLES = [
    ('01_Mod10_Rec40dB', 'Mod_10, Rec_At40dB', 'WT_IsdG_pH9_2_Mod_10_Kpi_12_2_26_5000G_Rec_At40dB.CSV'),
    ('02_Rec40dB', 'Rec_At40dB', 'WT_IsdG_pH9_2_Kpi_12_2_26_5000G_Rec_At40dB.CSV'),
    ('03_Rec40_36dB', 'Rec_At40_36dB', 'WT_IsdG_pH9_2_Kpi_12_2_26_5000G_Rec_At40_36dB.CSV'),
    ('04_Rec40_33dB', 'Rec_At40_33dB', 'WT_IsdG_pH9_2_Kpi_12_2_26_5000G_Rec_At40_33dB.CSV'),
    ('05_25dB', '25dB', 'WT_IsdG_pH9_2_Kpi_12_2_26_5000G_25dB.CSV'),
]
TOLERANCE_G = Decimal('0.000001')

def read_spectrum(path):
    lines = [line.strip() for line in path.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    if 'Field [G]' not in lines[0] or 'Intensity []' not in lines[0]:
        raise ValueError(f'Unexpected header: {path.name}')
    rows = []
    for line in lines[1:]:
        parts = line.replace(',', ' ').split()
        if len(parts) != 3:
            raise ValueError(f'Expected index, field, intensity: {path.name}')
        row = tuple(Decimal(value) for value in parts)
        if not all(v.is_finite() for v in row) or row[0] != len(rows) + 1:
            raise ValueError(f'Invalid data or nonsequential index: {path.name}')
        rows.append(row)
    if not rows or not all(rows[i][1] > rows[i-1][1] for i in range(1, len(rows))):
        raise ValueError(f'Fields must be unique and increasing: {path.name}')
    return rows

buffer_path = SOURCE_DIR / BUFFER_NAME
buffer_rows = read_spectrum(buffer_path)
old_buffer = read_spectrum(ROOT / 'work' / 'source_buffer.txt')
if len(buffer_rows) != len(old_buffer):
    raise ValueError('Original buffer is not the same length as previous buffer.')
if not all(abs(a[2]-b[2]) <= Decimal('0.0000000005') for a,b in zip(buffer_rows,old_buffer)):
    raise ValueError('Full precision buffer does not match previous buffer intensities.')
if not all(abs(a[1]-b[1]) <= TOLERANCE_G for a,b in zip(buffer_rows,old_buffer)):
    raise ValueError('Original buffer fields do not match the previous buffer.')
shutil.copyfile(buffer_path, INPUT_COPY / buffer_path.name)

results = []
columns = ['Index', 'Sample_Field_G', 'Buffer_Field_G', 'Sample_intensity',
           'Buffer_intensity', 'Corrected_intensity_sample_minus_buffer']
for slug, label, filename in SAMPLES:
    source_path = SOURCE_DIR / filename
    sample_rows = read_spectrum(source_path)
    if len(sample_rows) != len(buffer_rows):
        raise ValueError(f'Row count mismatch: {filename}')
    differences = [abs(a[1]-b[1]) for a,b in zip(sample_rows, buffer_rows)]
    if max(differences) > TOLERANCE_G:
        raise ValueError(f'Field mismatch exceeds tolerance for {filename}: {max(differences)} G')
    rows = [(s[0], s[1], b[1], s[2], b[2], s[2]-b[2])
            for s,b in zip(sample_rows, buffer_rows)]
    data_path = OUT / f'{slug}_corrected.csv'
    with data_path.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows([[format(v, 'f') for v in row] for row in rows])
    with data_path.open(encoding='utf-8-sig', newline='') as handle:
        exported = list(csv.DictReader(handle))
    if len(exported) != len(rows):
        raise ValueError(f'Exported row count mismatch: {filename}')
    for original, saved in zip(rows,exported):
        restored = tuple(Decimal(saved[col]) for col in columns)
        if restored != original or restored[5] != restored[3]-restored[4]:
            raise ValueError(f'Saved subtraction failed exact validation: {filename}')
    shutil.copyfile(source_path, INPUT_COPY / filename)
    results.append({
        'slug':slug, 'label':label, 'filename':filename, 'rows':rows,
        'x':np.array([float(r[1]) for r in rows]),
        'sample':np.array([float(r[3]) for r in rows]),
        'buffer':np.array([float(r[4]) for r in rows]),
        'corrected':np.array([float(r[5]) for r in rows]),
        'maximum_field_difference_G':str(max(differences)),
        'exact_field_matches':sum(v==0 for v in differences),
        'sha256':hashlib.sha256(source_path.read_bytes()).hexdigest(),
    })

TEXT = colors.HexColor('#202C36')
BLUE, ORANGE, GREEN = '#0072B2', '#D55E00', '#008060'

def text(drawing,x,y,value,size=10,bold=False,anchor='start',color=TEXT):
    drawing.add(String(x,y,value,fontName='Helvetica-Bold' if bold else 'Helvetica',
                       fontSize=size,fillColor=color,textAnchor=anchor))

def base(width,height):
    drawing=Drawing(width,height)
    drawing.add(Rect(0,0,width,height,fillColor=colors.white,strokeColor=None))
    return drawing

def limits(series,zero=False):
    lo=min(float(v.min()) for v in series)
    hi=max(float(v.max()) for v in series)
    if zero:
        lo,hi=min(lo,0),max(hi,0)
    pad=(hi-lo)*0.08 or 0.01
    return lo-pad,hi+pad

def panel(drawing,item,x,y,width,height,title,corrected=True,ylim=None,compact=False,xlabel=True):
    series=[item['corrected']] if corrected else [item['sample'],item['buffer']]
    palette=[GREEN] if corrected else [BLUE,ORANGE]
    if ylim is None:
        ylim=limits(series,zero=corrected)
    plot=LinePlot()
    plot.x,plot.y,plot.width,plot.height=x,y,width,height
    plot.data=[list(zip(item['x'].tolist(),values.tolist())) for values in series]
    plot.joinedLines=1
    plot.xValueAxis.valueMin=float(item['x'][0])
    plot.xValueAxis.valueMax=float(item['x'][-1])
    plot.xValueAxis.valueSteps=[500,1500,2500,3500,4500,5499.0002]
    plot.xValueAxis.labelTextFormat=lambda value:f'{value:,.0f}'
    plot.yValueAxis.valueMin,plot.yValueAxis.valueMax=ylim
    plot.yValueAxis.labelTextFormat=lambda value:f'{value:.2f}'
    plot.yValueAxis.maximumTicks=5 if compact else 7
    plot.yValueAxis.visibleGrid=True
    plot.yValueAxis.gridStrokeColor=colors.HexColor('#E5E9EC')
    plot.yValueAxis.gridStrokeWidth=0.5
    for axis in [plot.xValueAxis,plot.yValueAxis]:
        axis.strokeColor=colors.HexColor('#67737D')
        axis.strokeWidth=0.6
        axis.labels.fontName='Helvetica'
        axis.labels.fontSize=8 if compact else 9
        axis.labels.fillColor=TEXT
    for i,color in enumerate(palette):
        plot.lines[i].strokeColor=colors.HexColor(color)
        plot.lines[i].strokeWidth=0.65 if compact else 0.8
        plot.lines[i].symbol=None
    if corrected and ylim[0] <= 0 <= ylim[1]:
        zero_y=y+height*(0-ylim[0])/(ylim[1]-ylim[0])
        drawing.add(Line(x,zero_y,x+width,zero_y,
                         strokeColor=colors.HexColor('#89949C'),strokeWidth=0.65,
                         strokeDashArray=[4,3]))
    drawing.add(plot)
    text(drawing,x,y+height+20,title,size=12 if compact else 14,bold=True)
    rotated=Group()
    rotated.add(String(0,0,'Intensity (exported units)',fontName='Helvetica',
                       fontSize=8.5 if compact else 10,textAnchor='middle',fillColor=TEXT))
    rotated.rotate(90)
    rotated.translate(y+height/2,-(x-58))
    drawing.add(rotated)
    if xlabel:
        text(drawing,x+width/2,y-34,'Magnetic field (G)',size=9 if compact else 11,anchor='middle')
    if not compact:
        entries=[('Sample - buffer',GREEN)] if corrected else [('Sample',BLUE),('Buffer',ORANGE)]
        lx=x+width-(145 if corrected else 165)
        for label,color in entries:
            drawing.add(Line(lx,y+height+23,lx+20,y+height+23,
                             strokeColor=colors.HexColor(color),strokeWidth=1.8))
            text(drawing,lx+26,y+height+20,label,size=10)
            lx+=90

def save_svg(drawing,path):
    svg=renderSVG.drawToString(drawing)
    svg=svg.replace('font-family: Helvetica-Bold;','font-family: Arial, sans-serif; font-weight: 700;')
    svg=svg.replace('font-family: Helvetica;','font-family: Arial, sans-serif;')
    path.write_text(svg,encoding='utf-8')

for item in results:
    drawing=base(900,800)
    text(drawing,92,766,f"WT IsdG-heme: {item['label']}",size=19,bold=True)
    text(drawing,92,743,item['filename'],size=8.5,color=colors.HexColor('#4D5760'))
    text(drawing,92,720,'5,001 points. Buffer subtraction uses the original buffer export.',size=10.5)
    panel(drawing,item,92,430,758,230,'Raw sample and buffer',corrected=False,xlabel=False)
    panel(drawing,item,92,110,758,230,'Buffer-subtracted spectrum',corrected=True)
    text(drawing,92,37,'Corrected intensity = sample - buffer. Scaling factor = 1.',size=9)
    text(drawing,92,20,'No smoothing, normalization, interpolation, or additional baseline correction.',size=9)
    save_svg(drawing,OUT/f"{item['slug']}_spectra.svg")

common_ylim=limits([item['corrected'] for item in results],zero=True)
drawing=base(1120,1060)
text(drawing,85,1020,'WT IsdG-heme: five buffer-subtracted spectra',size=21,bold=True)
text(drawing,85,994,'Direct subtraction of the same buffer. All panels use the same intensity scale.',size=12)
positions=[(85,720),(650,720),(85,405),(650,405),(85,90)]
for item,(x,y) in zip(results,positions):
    panel(drawing,item,x,y,425,220,item['label'],corrected=True,ylim=common_ylim,compact=True)
text(drawing,650,302,'Processing',size=15,bold=True)
for y,line in zip([274,252,230,208,186,164,142,120],[
    '5,001 points per sample.',
    'Magnetic field: 500-5,499.0002 G.',
    'Original buffer export, full intensity precision.',
    'Field mismatch below 0.000001 G.',
    'Pointwise sample - buffer; scaling factor = 1.',
    'No smoothing or normalization.',
    'Files share many identical intensity values.',
    'dB labels are retained exactly as supplied.',
]):
    text(drawing,650,y,line,size=10)
save_svg(drawing,OUT/'all_five_corrected.svg')

# One wide CSV supports direct comparison while retaining per-file exports.
with (OUT/'all_five_corrected_data.csv').open('w',encoding='utf-8-sig',newline='') as handle:
    writer=csv.writer(handle)
    writer.writerow(['Index','Sample_Field_G','Buffer_Field_G','Buffer_intensity']+
                    [f"{item['slug']}_sample" for item in results]+
                    [f"{item['slug']}_corrected" for item in results])
    for i,first in enumerate(results[0]['rows']):
        writer.writerow([format(v,'f') for v in [first[0],first[1],first[2],first[4]]+
                         [item['rows'][i][3] for item in results]+
                         [item['rows'][i][5] for item in results]])

pairwise=[]
for i,a in enumerate(results):
    for b in results[i+1:]:
        equal=sum(x[3]==y[3] for x,y in zip(a['rows'],b['rows']))
        pairwise.append({'a':a['label'],'b':b['label'],'identical_points':equal,
                         'total_points':len(a['rows'])})
summary={
    'buffer_filename':BUFFER_NAME,
    'buffer_sha256':hashlib.sha256(buffer_path.read_bytes()).hexdigest(),
    'buffer_matches_previous_intensities_within': '0.0000000005',
    'field_alignment_tolerance_G':str(TOLERANCE_G),
    'operation':'sample intensity minus buffer intensity, no scaling',
    'smoothing':False,'normalization':False,'interpolation':False,
    'acquisition_metadata':'CSV headers contain only index, Field [G], Intensity []. dB labels not interpreted.',
    'samples':[{k:v for k,v in item.items() if k not in ['rows','x','sample','buffer','corrected']}|
               {'points':len(item['rows']),
                'corrected_min':str(min(r[5] for r in item['rows'])),
                'corrected_max':str(max(r[5] for r in item['rows'])),
                'export_reread_and_verified_exactly':True} for item in results],
    'pairwise_identical_intensities':pairwise,
}
(ROOT/'work'/'epr_batch_validation.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
notes=[
    'WT IsdG-heme: five-sample buffer subtraction', '',
    'Method: corrected intensity = sample intensity - buffer intensity.',
    'Buffer scaling factor: 1. No receiver-gain or microwave-power scaling applied.',
    'No smoothing, normalization, interpolation, or additional baseline correction.',
    'Only the five files explicitly requested were processed as samples.', '',
    f'Buffer: {BUFFER_NAME}',
    'This original export matches the previously used buffer intensities within 5e-10.',
    'The original export was used to retain all available intensity precision.', '',
    'Alignment: all sample and buffer files contain 5,001 finite numerical rows.',
    'Indices match, and fields are unique and strictly increasing.',
    'The sample and buffer field grids differ only at sub-microgauss precision.',
    f'Alignment tolerance: {TOLERANCE_G} G, compared with about 0.9998 G per point.',
    'Both original field columns are retained in each per-sample data CSV.',
    'Subtraction and export use decimal arithmetic; every saved CSV row was checked.', '',
    'Intensity units are unspecified in the source headers and are retained as exported.',
    'CSV files do not contain acquisition settings. dB labels are retained without interpretation.',
    'Physical comparability of unscaled subtraction assumes matching acquisition response.', '',
    'Source files and maximum field differences:',
]
for item in results:
    notes += [f"{item['slug']}: {item['filename']}",
              f"  Maximum field difference: {item['maximum_field_difference_G']} G",
              f"  Source SHA-256: {item['sha256']}"]
notes += ['', 'The source files share many exactly identical intensity values:',
          *[f"{r['a']} vs {r['b']}: {r['identical_points']}/{r['total_points']} identical points" for r in pairwise],
          '', 'Each individual figure shows raw sample/buffer above and corrected spectrum below.',
          'The overview shows all five corrected spectra with the same intensity scale.',
          'Individual figures use ranges suitable for that sample.',
          'The combined data CSV contains the raw values and corrected values for all five samples.',
          'Original input files are unchanged.']
(OUT/'processing_notes.txt').write_text('\n'.join(notes)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2))
