# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

# Recovered Python -c body; review original paths/parser assumptions.

import csv, numpy as np; from pathlib import Path; r=list(csv.DictReader(Path('outputs/epr_corrected_data.csv').open(encoding='utf-8-sig'))); x=np.array([float(t['Field_G']) for t in r]); y=np.array([float(t['Corrected_intensity_sample_minus_buffer']) for t in r]); factor=6.62607015e-34*1e13/9.2740100657e-24; print('g conversion multiplier:',factor); print('Assumed frequency for illustration only: 9.5 GHz'); windows=[(900,1700),(2400,2800),(2800,3200),(3500,4000)]; [(print('window',lo,hi,'maximum',x[np.where((x>=lo)&(x<=hi))[0][np.argmax(y[(x>=lo)&(x<=hi)])]],'minimum',x[np.where((x>=lo)&(x<=hi))[0][np.argmin(y[(x>=lo)&(x<=hi)])]])) for lo,hi in windows]; roots=[x[i]-y[i]*(x[i+1]-x[i])/(y[i+1]-y[i]) for i in range(len(x)-1) if y[i]>0 and y[i+1]<0]; print('positive-to-negative zero crossings',roots); print('illustrative g at roots',[(v,factor*9.5/v) for v in roots])
