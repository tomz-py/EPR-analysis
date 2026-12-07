# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

# Recovered Python -c body; review original paths/parser assumptions.

from pathlib import Path; import numpy as np,json; p=Path(r'data/local/legacy_exports'); read=lambda f:np.array([[float(x) for x in line.split()] for line in f.read_text(encoding='utf-8-sig').splitlines()[1:] if line.strip()]); specs={f.name:read(f) for f in p.glob('*.CSV')}; d=p/'WT_IsdG_pH9_2_Mod_10_Kpi_12_2_26_5000G_Rec_At40dB_F_BUFFER.DTA'; print('DTA byte length',d.stat().st_size); print('DTA candidate byte orders');
for dt in ['>f8','<f8']:
 a=np.fromfile(d,dtype=dt); finite=np.isfinite(a); plausible=bool(finite.all() and abs(a).max()<1e10 and abs(a).max()>1e-12); print(json.dumps({'dtype':dt,'points':len(a),'finite':int(finite.sum()),'plausible':plausible}));
 if plausible:
  print('range',float(a.min()),float(a.max()));
  for n,v in specs.items():
   print(json.dumps({'csv':n,'max_abs_diff':float(abs(a-v[:,2]).max()),'correlation':float(np.corrcoef(a,v[:,2])[0,1])}))
print('CSV structure and feature amplitudes');
for n,v in specs.items():
 print(json.dumps({'file':n,'columns':v.shape[1],'rows':v.shape[0],'sample_at_1111':float(v[np.argmin(abs(v[:,1]-1111)),2]),'sample_at_2586':float(v[np.argmin(abs(v[:,1]-2586)),2]),'sample_at_3002':float(v[np.argmin(abs(v[:,1]-3002)),2])}))
