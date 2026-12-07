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
OUT = ROOT / 'outputs'
OUT.mkdir(exist_ok=True)
SOURCES = [
    Path(r'data/local/original_uploads\Pasted text (2).txt'),
    Path(r'data/local/original_uploads\Pasted text(20261205-235157).txt'),
]

def read_spectrum(path):
    text = path.read_text(encoding='utf-8-sig')
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    header = lines[0]
    if 'Field [G]' not in header or 'Intensity []' not in header:
        raise ValueError(f'Unexpected header: {path.name}: {header}')
    rows = []
    for line_number, line in enumerate(lines[1:], 2):
        parts = line.split()
        if len(parts) != 3:
            raise ValueError(f'Expected three columns at line {line_number} in {path.name}')
        row = tuple(Decimal(part) for part in parts)
        if not all(value.is_finite() for value in row):
            raise ValueError(f'Nonfinite value in {path.name} at line {line_number}')
        if row[0] != len(rows) + 1:
            raise ValueError(f'Nonsequential index in {path.name} at line {line_number}')
        rows.append(row)
    if not rows:
        raise ValueError(f'No numerical data: {path.name}')
    if not all(rows[i][1] > rows[i-1][1] for i in range(1, len(rows))):
        raise ValueError(f'Fields must be unique and strictly increasing: {path.name}')
    return {'path': path, 'header': header, 'rows': rows,
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}

spectra = [read_spectrum(path) for path in SOURCES]
sample_candidates = [s for s in spectra if 'index(sample)' in s['header'].lower()]
if len(sample_candidates) != 1:
    raise ValueError('The header must identify exactly one sample.')
sample = sample_candidates[0]
buffer = next(s for s in spectra if s is not sample)
if len(sample['rows']) != len(buffer['rows']):
    raise ValueError('Sample and buffer row counts differ; direct subtraction aborted.')
field_differences = [abs(s[1] - b[1]) for s, b in zip(sample['rows'], buffer['rows'])]
if any(field_differences):
    raise ValueError('Fields do not align exactly; direct subtraction aborted.')
if any(s[0] != b[0] for s, b in zip(sample['rows'], buffer['rows'])):
    raise ValueError('Sample and buffer indices do not match.')

result = [(s[0], s[1], s[2], b[2], s[2] - b[2])
          for s, b in zip(sample['rows'], buffer['rows'])]
columns = ['Index', 'Field_G', 'Sample_intensity', 'Buffer_intensity',
           'Corrected_intensity_sample_minus_buffer']
csv_path = OUT / 'epr_corrected_data.csv'
with csv_path.open('w', encoding='utf-8-sig', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(columns)
    writer.writerows([[format(value, 'f') for value in row] for row in result])

# Verify the saved values exactly, independently of floating point plotting.
with csv_path.open(encoding='utf-8-sig', newline='') as file:
    exported = list(csv.DictReader(file))
if len(exported) != len(result):
    raise ValueError('Export row count is incorrect.')
for source, row in zip(result, exported):
    values = tuple(Decimal(row[col]) for col in columns)
    if values != source or values[4] != values[2] - values[3]:
        raise ValueError('Export failed exact numerical verification.')

fields = np.array([float(row[1]) for row in result])
sample_y = np.array([float(row[2]) for row in result])
buffer_y = np.array([float(row[3]) for row in result])
corrected_y = np.array([float(row[4]) for row in result])

SAMPLE_COLOR, BUFFER_COLOR, CORRECTED_COLOR = '#0072B2', '#D55E00', '#008060'
TEXT_COLOR = colors.HexColor('#202C36')

def label(drawing, x, y, text, size=10, bold=False, anchor='start', color=TEXT_COLOR):
    drawing.add(String(x, y, text, fontName='Helvetica-Bold' if bold else 'Helvetica',
                       fontSize=size, fillColor=color, textAnchor=anchor))

def draw_panel(drawing, y, height, corrected=False, xlabel=True):
    x, width = 92, 758
    title = 'Buffer-subtracted EPR spectrum' if corrected else 'Raw sample and buffer spectra'
    label(drawing, x, y + height + 24, title, size=14, bold=True)
    series = [corrected_y] if corrected else [sample_y, buffer_y]
    palette = [CORRECTED_COLOR] if corrected else [SAMPLE_COLOR, BUFFER_COLOR]
    plot = LinePlot()
    plot.x, plot.y, plot.width, plot.height = x, y, width, height
    plot.data = [list(zip(fields.tolist(), values.tolist())) for values in series]
    plot.joinedLines = 1
    plot.xValueAxis.valueMin = float(fields[0])
    plot.xValueAxis.valueMax = float(fields[-1])
    plot.xValueAxis.valueSteps = [500, 1500, 2500, 3500, 4500, 5499.0002]
    plot.xValueAxis.labelTextFormat = lambda value: f'{value:,.0f}'
    min_y = min(float(values.min()) for values in series)
    max_y = max(float(values.max()) for values in series)
    if corrected:
        min_y, max_y = min(min_y, 0), max(max_y, 0)
    padding = (max_y - min_y) * 0.08
    plot.yValueAxis.valueMin, plot.yValueAxis.valueMax = min_y - padding, max_y + padding
    plot.yValueAxis.labelTextFormat = lambda value: f'{value:.2f}'
    plot.yValueAxis.maximumTicks = 7
    plot.yValueAxis.visibleGrid = True
    plot.yValueAxis.gridStrokeColor = colors.HexColor('#E5E9EC')
    plot.yValueAxis.gridStrokeWidth = 0.5
    for axis in [plot.xValueAxis, plot.yValueAxis]:
        axis.strokeColor = colors.HexColor('#67737D')
        axis.strokeWidth = 0.6
        axis.labels.fontName = 'Helvetica'
        axis.labels.fontSize = 9
        axis.labels.fillColor = TEXT_COLOR
    for i, color in enumerate(palette):
        plot.lines[i].strokeColor = colors.HexColor(color)
        plot.lines[i].strokeWidth = 0.85
        plot.lines[i].symbol = None
    if corrected:
        zero_y = y + height * (0 - plot.yValueAxis.valueMin) / (plot.yValueAxis.valueMax - plot.yValueAxis.valueMin)
        drawing.add(Line(x, zero_y, x + width, zero_y,
                         strokeColor=colors.HexColor('#9AA4AB'), strokeWidth=0.6,
                         strokeDashArray=[4, 3]))
    drawing.add(plot)
    rotated = Group()
    rotated.add(String(0, 0, 'Intensity (exported units)', fontName='Helvetica',
                       fontSize=10, textAnchor='middle', fillColor=TEXT_COLOR))
    rotated.rotate(90)
    rotated.translate(y + height / 2, -24)
    drawing.add(rotated)
    if xlabel:
        label(drawing, x + width / 2, y - 40, 'Magnetic field (G)', size=11, anchor='middle')
    legends = [('Sample - buffer', CORRECTED_COLOR)] if corrected else [('Sample', SAMPLE_COLOR), ('Buffer', BUFFER_COLOR)]
    legend_x = x + width - (140 if corrected else 165)
    legend_y = y + height + 25
    for name, color in legends:
        drawing.add(Line(legend_x, legend_y + 3, legend_x + 20, legend_y + 3,
                         strokeColor=colors.HexColor(color), strokeWidth=1.8))
        label(drawing, legend_x + 26, legend_y, name, size=10)
        legend_x += 90

def base_drawing(height):
    drawing = Drawing(900, height)
    drawing.add(Rect(0, 0, 900, height, fillColor=colors.white, strokeColor=None))
    return drawing

drawing = base_drawing(760)
label(drawing, 92, 724, 'EPR spectra: raw comparison and buffer correction', size=18, bold=True)
label(drawing, 92, 698,
      f'{len(result):,} aligned points  |  {fields[0]:g}-{fields[-1]:.4f} G',
      size=11, color=colors.HexColor('#4D5760'))
draw_panel(drawing, 410, 230, corrected=False, xlabel=False)
draw_panel(drawing, 100, 230, corrected=True)
label(drawing, 92, 24,
      'Direct subtraction. No smoothing, normalization, or additional baseline correction.',
      size=9, color=colors.HexColor('#4D5760'))
renderSVG.drawToFile(drawing, str(OUT / 'epr_spectra.svg'))
for filename, corrected in [('epr_raw_comparison.svg', False),
                             ('epr_corrected_spectrum.svg', True)]:
    drawing = base_drawing(470)
    draw_panel(drawing, 82, 320, corrected=corrected)
    renderSVG.drawToFile(drawing, str(OUT / filename))

for spec, filename in [(sample, 'source_sample.txt'), (buffer, 'source_buffer.txt')]:
    shutil.copyfile(spec['path'], ROOT / 'work' / filename)

steps = np.diff(fields)
summary = {
    'sample_filename': sample['path'].name,
    'sample_header': sample['header'],
    'buffer_filename': buffer['path'].name,
    'buffer_header': buffer['header'],
    'identity_basis': 'Sample explicitly marked index(sample); the other of the two provided files is treated as buffer.',
    'points_each': len(result),
    'field_min_G': str(result[0][1]),
    'field_max_G': str(result[-1][1]),
    'exact_field_matches': sum(d == 0 for d in field_differences),
    'maximum_field_mismatch_G': str(max(field_differences)),
    'median_field_step_G': float(np.median(steps)),
    'min_field_step_G': float(steps.min()),
    'max_field_step_G': float(steps.max()),
    'operation': 'Sample intensity minus buffer intensity at each matching field.',
    'interpolation': False, 'smoothing': False, 'normalization': False,
    'additional_baseline_correction': False,
    'units': 'Field: G. Intensity: no unit specified in the source headers.',
    'acquisition_settings': 'Not present in supplied files; equivalence of acquisition settings could not be verified.',
    'sample_sha256': sample['sha256'], 'buffer_sha256': buffer['sha256'],
    'saved_csv_verified_exactly': True,
    'first_row': [str(x) for x in result[0]],
    'last_row': [str(x) for x in result[-1]],
    'corrected_min': float(corrected_y.min()),
    'corrected_max': float(corrected_y.max()),
}
(ROOT / 'work' / 'validation.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
notes = f'''EPR buffer subtraction

Sample: {sample['path'].name}
Header: {sample['header']}
Buffer: {buffer['path'].name}
Header: {buffer['header']}
The sample header explicitly contains "index(sample)". The other file is treated as buffer.

Alignment verification
Both files contain {len(result):,} finite numerical data rows with sequential indices.
All {len(result):,} field values match exactly, using decimal arithmetic.
Maximum field mismatch: {max(field_differences)} G.
Fields are unique and strictly increasing, from {result[0][1]} to {result[-1][1]} G.
Median field increment: {np.median(steps):.7f} G.
No rows were omitted; no interpolation was required.

Calculation
Corrected intensity = sample intensity - buffer intensity.
Subtraction and CSV export used decimal arithmetic to preserve the supplied precision.
The saved CSV was reread and every exported subtraction was verified exactly.
No smoothing, normalization, scaling, or additional baseline correction was applied.
All plots show the complete supplied field range.

Units and acquisition settings
Magnetic field is in Gauss (G), as specified by the headers.
Intensity units are unspecified ("Intensity []"); exported numerical units are retained.
Acquisition settings (including receiver gain, microwave power, and modulation amplitude)
are absent from these files, so their equivalence could not be verified.

Files
epr_corrected_data.csv: index, magnetic field, raw sample, raw buffer, corrected intensity.
epr_spectra.png: two-panel raw comparison and corrected spectrum.
epr_spectra.svg: vector version of the two-panel figure.
epr_raw_comparison.png: separate raw comparison plot.
epr_corrected_spectrum.png: separate corrected spectrum plot.

Source SHA-256 fingerprints
Sample: {sample['sha256']}
Buffer: {buffer['sha256']}
'''
(OUT / 'epr_analysis_notes.txt').write_text(notes, encoding='utf-8')
print(json.dumps(summary, indent=2))
