# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

from pathlib import Path
from decimal import Decimal
import hashlib
import json

FOLDER = Path(r'data/local/legacy_exports')
ROOT = Path(__file__).resolve().parents[1]

def read_spectrum(path):
    lines = [line.strip() for line in path.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    rows = []
    for line in lines[1:]:
        parts = line.replace(',', ' ').split()
        if len(parts) != 3:
            raise ValueError((path.name, line))
        row = tuple(Decimal(v) for v in parts)
        assert all(v.is_finite() for v in row)
        assert row[0] == len(rows) + 1
        rows.append(row)
    assert all(rows[i][1] > rows[i-1][1] for i in range(1, len(rows)))
    return lines[0], rows

paths = sorted(FOLDER.glob('*.CSV'))
paths += [ROOT/'work'/'source_sample.txt', ROOT/'work'/'source_buffer.txt']
datasets = []
for path in paths:
    header, rows = read_spectrum(path)
    ys = [row[2] for row in rows]
    datasets.append((path, rows))
    print(json.dumps({'name': path.name, 'rows':len(rows), 'header':header,
                      'first_row': [str(v) for v in rows[0]],
                      'middle_row': [str(v) for v in rows[len(rows)//2]],
                      'last_row': [str(v) for v in rows[-1]],
                      'minimum': str(min(ys)), 'maximum':str(max(ys)),
                      'numeric_hash':hashlib.sha256(str(rows).encode()).hexdigest()}))

reference = datasets[-1][1]
print('FIELD ALIGNMENT TO PREVIOUS BUFFER')
for path, rows in datasets:
    if len(rows) != len(reference):
        print(path.name, 'ROW COUNT DIFFERS')
        continue
    differences = [abs(r[1]-b[1]) for r,b in zip(rows, reference)]
    rounding_matches = sum(r[1].quantize(Decimal(1).scaleb(b[1].as_tuple().exponent)) == b[1]
                           for r,b in zip(rows,reference))
    print(json.dumps({'name':path.name,'max_field_difference_G':str(max(differences)),
                      'fields_matching_at_buffer_export_precision':rounding_matches}))

print('PAIRWISE INTENSITY COMPARISON')
for i,(path_a, a) in enumerate(datasets):
    for path_b,b in datasets[i+1:]:
        if len(a)==len(b):
            diffs=[abs(x[2]-y[2]) for x,y in zip(a,b)]
            equal=sum(v==0 for v in diffs)
            print(json.dumps({'a':path_a.name,'b':path_b.name,'equal_intensities':equal,
                              'max_intensity_difference':str(max(diffs))}))
