# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

# Recovered Python -c body; review original paths/parser assumptions.

import csv; from pathlib import Path; rows=list(csv.DictReader(Path('outputs/epr_corrected_data.csv').open(encoding='utf-8-sig'))); x=[float(r['Field_G']) for r in rows]; y=[float(r['Corrected_intensity_sample_minus_buffer']) for r in rows]; c=1e13/1.39962449171e10; frequency=9.38; indices=[max((i for i,b in enumerate(x) if 900<=b<=1700),key=lambda i:y[i]),max((i for i,b in enumerate(x) if 2400<=b<=2800),key=lambda i:y[i]),min((i for i,b in enumerate(x) if 3500<=b<=4000),key=lambda i:y[i])]; print('conversion coefficient:',c); print('numerator for 9.38 GHz:',c*frequency); print('feature field g'); [print(x[i],c*frequency/x[i]) for i in indices]; i=next(i for i in range(len(x)-1) if 2900<x[i]<3100 and y[i]>0 and y[i+1]<0); root=x[i]-y[i]*(x[i+1]-x[i])/(y[i+1]-y[i]); print('zero crossing bracket:',x[i],y[i],x[i+1],y[i+1]); print('zero crossing:',root,'g:',c*frequency/root)
