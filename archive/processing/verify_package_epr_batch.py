# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

from pathlib import Path
from decimal import Decimal
import csv
import hashlib
import json
import zipfile
from PIL import Image

root=Path(__file__).resolve().parents[1]
out=root/'outputs'/'epr_five_samples'
report=json.loads((root/'work'/'epr_batch_validation.json').read_text(encoding='utf-8'))
source=Path(r'data/local/legacy_exports')
samples=[]
for item in report['samples']:
    assert hashlib.sha256((source/item['filename']).read_bytes()).hexdigest()==item['sha256']
    with (out/f"{item['slug']}_corrected.csv").open(encoding='utf-8-sig',newline='') as handle:
        rows=list(csv.DictReader(handle))
    assert len(rows)==5001
    samples.append(rows)
    with Image.open(out/f"{item['slug']}_spectra.png") as im:
        im.verify()
    for r in rows:
        assert Decimal(r['Corrected_intensity_sample_minus_buffer']) == Decimal(r['Sample_intensity'])-Decimal(r['Buffer_intensity'])
for rows in samples[1:]:
    assert all(Decimal(a['Sample_Field_G'])==Decimal(b['Sample_Field_G']) for a,b in zip(samples[0],rows))
with (out/'all_five_corrected_data.csv').open(encoding='utf-8-sig',newline='') as handle:
    wide=list(csv.DictReader(handle))
assert len(wide)==5001
for i,row in enumerate(wide):
    for item,detail in zip(report['samples'],samples):
        assert Decimal(row[f"{item['slug']}_sample"])==Decimal(detail[i]['Sample_intensity'])
        assert Decimal(row[f"{item['slug']}_corrected"])==Decimal(detail[i]['Corrected_intensity_sample_minus_buffer'])
with Image.open(out/'all_five_corrected.png') as im:
    im.verify()
archive=root/'outputs'/'epr_five_samples_plots_and_data.zip'
files=sorted(out.iterdir())
assert len([p for p in files if p.suffix=='.png'])==6
assert len([p for p in files if p.suffix=='.csv'])==6
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for path in files:
        z.write(path,arcname='epr_five_samples/'+path.name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(files)
print(json.dumps({'sample_count':len(samples),'points_per_sample':5001,
                  'all_saved_subtractions_exact':True,'combined_data_verified':True,
                  'all_sample_field_grids_identical':True,
                  'original_samples_unchanged':True,'plot_images_valid':6,
                  'archive_files':len(files),'archive_bytes':archive.stat().st_size},indent=2))
