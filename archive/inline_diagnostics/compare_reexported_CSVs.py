# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

# Recovered Python -c body; review original paths/parser assumptions.

from pathlib import Path; from decimal import Decimal; import csv,json; root=Path.cwd(); folder=Path(r'data/local/legacy_exports'); summary=json.loads((root/'work'/'epr_batch_validation.json').read_text(encoding='utf-8')); report=[];
for item in summary['samples']:
 f=folder/item['filename']; data=[];
 for fields in list(csv.reader(f.open(encoding='utf-8-sig',newline='')))[1:]:
  if not any(v.strip() for v in fields): continue
  assert len(fields)==3; row=tuple(Decimal(v.strip()) for v in fields); assert all(v.is_finite() for v in row); assert row[0]==len(data)+1; data.append(row)
 previous=[tuple(Decimal(v) for v in line.split()) for line in (root/'work'/'epr_batch_inputs'/item['filename']).read_text(encoding='utf-8-sig').splitlines()[1:] if line.strip()]; assert len(data)==len(previous)==5001; assert all(data[i][1]>data[i-1][1] for i in range(1,len(data))); differences=[abs(a[2]-b[2]) for a,b in zip(data,previous)]; rounded_matches=sum(b[2].quantize(Decimal(1).scaleb(a[2].as_tuple().exponent))==a[2] for a,b in zip(data,previous)); report.append({'label':item['label'],'points':len(data),'maximum_intensity_change':str(max(differences)),'matches_previous_at_new_export_precision':rounded_matches,'minimum':str(min(r[2] for r in data)),'maximum':str(max(r[2] for r in data)),'intensity_near_2586G':str(data[2086][2]),'intensity_near_3002G':str(data[2503][2])})
(root/'work'/'reuploaded_csv_audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2))
