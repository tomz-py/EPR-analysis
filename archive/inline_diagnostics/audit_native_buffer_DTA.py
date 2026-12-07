# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

# Recovered Python -c body; review original paths/parser assumptions.

from pathlib import Path; import numpy as np,csv,json,hashlib; p=Path(r'data/local/legacy_exports'); d=p/'WT_IsdG_pH9_2_Mod_10_Kpi_12_2_26_5000G_Rec_At40dB_F_BUFFER.DTA'; y=np.fromfile(d,dtype='>f8'); read_space=lambda f:np.array([[float(v) for v in s.split()] for s in f.read_text(encoding='utf-8-sig').splitlines()[1:] if s.strip()]); old=read_space(p/'WT_IsdG_pH9_2_Mod_10_Kpi_12_2_26_5000G_Rec_At33dB_F_BUFFER_0.1.CSV'); samples=[];
for f in sorted(p.glob('*.CSV')):
 if '_BUFFER' in f.name or f.stem.endswith('_F'):continue
 rows=[r for r in list(csv.reader(f.open(encoding='utf-8-sig',newline='')))[1:] if any(v.strip() for v in r)]; a=np.array([[float(v) for v in row] for row in rows]); assert len(a)==len(y); z=a[:,2]-y; samples.append({'filename':f.name,'index_difference_min':float(z.min()),'index_difference_max':float(z.max()),'rms_index_difference':float(np.sqrt(np.mean(z*z)))})
report={'DTA_filename':d.name,'sha256':hashlib.sha256(d.read_bytes()).hexdigest(),'bytes':d.stat().st_size,'candidate_numeric_encoding':'big-endian float64; needs DSC confirmation','candidate_points':len(y),'all_finite':bool(np.isfinite(y).all()),'descriptor_present':d.with_suffix('.DSC').exists() or d.with_suffix('.dsc').exists(),'signal_min':float(y.min()),'signal_max':float(y.max()),'first_intensity':float(y[0]),'last_intensity':float(y[-1]),'max_difference_from_previously_used_buffer_CSV':float(abs(y-old[:,2]).max()),'rms_difference_from_previously_used_buffer_CSV':float(np.sqrt(np.mean((y-old[:,2])**2))),'diagnostic_index_differences_only_field_alignment_unverified':samples}; Path('work/native_buffer_dta_audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2))
