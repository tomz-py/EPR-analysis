# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

# Recovered Python -c body; review original paths/parser assumptions.

from pathlib import Path; from decimal import Decimal; import numpy as np,json; p=Path(r'data/local/legacy_exports'); a=np.fromfile(p/'WT_IsdG_pH9_2_Mod_10_Kpi_12_2_26_5000G_Rec_At40dB_F_BUFFER.DTA',dtype='>f8'); print('binary buffer first/last intensities',float(a[0]),float(a[-1]));
for f in p.glob('*.CSV'):
 rows=[line.split() for line in f.read_text(encoding='utf-8-sig').splitlines()[1:] if line.strip()]; y=np.array([float(r[2]) for r in rows]); d=abs(a-y); print(json.dumps({'file':f.name,'points_matching_binary_buffer_within_5e-15':int(sum(d<=5e-15)),'points':len(y),'rms_diff':float(np.sqrt(np.mean(d*d)))}))
