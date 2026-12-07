# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

# Recovered Python -c body; review original paths/parser assumptions.

from pathlib import Path; from decimal import Decimal; import csv,json; p=Path(r'data/local/legacy_exports'); reference=[tuple(Decimal(v) for v in line.split()) for line in (p/'WT_IsdG_pH9_2_Mod_10_Kpi_12_2_26_5000G_Rec_At40dB_F.CSV').read_text(encoding='utf-8-sig').splitlines()[1:] if line.strip()]; f=p/'WT_IsdG_pH9_2_Mod_10_Kpi_12_2_26_5000G_Rec_At40dB.CSV'; rows=[tuple(Decimal(v) for v in r) for r in list(csv.reader(f.open(encoding='utf-8-sig',newline='')))[1:] if any(v.strip() for v in r)]; out=[{'field_G':str(reference[i][1]),'original_F_sample_intensity':str(reference[i][2]),'new_trace_intensity':str(rows[i][2]),'original_F_minus_new_trace':str(reference[i][2]-rows[i][2])} for i in [611,2086,2503]]; print(json.dumps({'diagnostic_only_not_a_confirmed_buffer_assignment':True,'points':out},indent=2))
