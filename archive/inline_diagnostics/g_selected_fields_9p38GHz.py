# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

# Recovered Python -c body; review original paths/parser assumptions.

import csv,numpy as np; from pathlib import Path; r=list(csv.DictReader(Path('outputs/epr_corrected_data.csv').open(encoding='utf-8-sig'))); x=np.array([float(v['Field_G']) for v in r]); y=np.array([float(v['Corrected_intensity_sample_minus_buffer']) for v in r]); c=1e13/1.39962449171e10; v=9.38; pts=[('low-field positive maximum',1110.877824),('middle low-field positive maximum',2585.582883),('middle derivative zero crossing',2973.90395983031),('high-field negative minimum',3733.353329)]; print('g=714.47735155*nu_GHz/B_G'); [print(label,round(b,4),'G; g=',round(c*v/b,6)) for label,b in pts]; print('g at derivative positive/negative peaks',[(b,round(c*v/b,5)) for b in [2945.510898,3002.4995]]); print('all raw and corrected values near selected peaks'); [print(b,[(k,row[k]) for k in ['Field_G','Sample_intensity','Buffer_intensity','Corrected_intensity_sample_minus_buffer']]) for b in [1110.877824,2585.582883,3733.353329] for row in r if abs(float(row['Field_G'])-b)<0.00001]
