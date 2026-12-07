# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

from pathlib import Path
from decimal import Decimal
import csv
import hashlib
import json

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
DATA = Path(r"data/local")
OUT.mkdir(exist_ok=True)

def read_data(path):
    raw = path.read_text(encoding="utf-8-sig")
    if "PLACEHOLDER" in raw.upper():
        raise ValueError("Placeholder is not measured data: " + str(path))
    rows = []
    for number, line in enumerate(raw.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith(("#", "%")):
            continue
        fields = line.replace(",", " ").split()
        assert len(fields) == 2, (path, number)
        row = tuple(Decimal(s) for s in fields)
        assert all(v.is_finite() for v in row)
        rows.append(row)
    assert len(rows) >= 3
    assert all(b[0] > a[0] for a, b in zip(rows, rows[1:]))
    return rows

sample_path = DATA / "sample.txt"
buffer_path = DATA / "buffer.txt"
sample = read_data(sample_path)
buffer = read_data(buffer_path)
assert len(sample) == len(buffer) == 5001
assert all(s[0] == b[0] for s, b in zip(sample, buffer))
rows = [(s[0], s[0]/Decimal(10), s[1], b[1], s[1]-b[1])
        for s, b in zip(sample, buffer)]
names = ["Field_G", "Field_mT", "Sample", "Buffer", "Sample_minus_buffer"]
csv_path = OUT / "IsdG_sample_minus_buffer.csv"
with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(names)
    writer.writerows([[str(v) for v in row] for row in rows])
with csv_path.open(encoding="utf-8-sig", newline="") as handle:
    reread = [tuple(Decimal(r[k]) for k in names) for r in csv.DictReader(handle)]
assert reread == rows
assert all(row[4] == row[2]-row[3] for row in reread)

x = np.array([float(row[1]) for row in rows])
y = np.array([float(row[4]) for row in rows])
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 12,
    "axes.labelsize": 12,
    "axes.titlesize": 19,
    "svg.fonttype": "none",
})
fig, ax = plt.subplots(figsize=(10.8, 6.6))
fig.subplots_adjust(left=.11, right=.97, top=.83, bottom=.22)
fig.text(.11, .94, "IsdG EPR: sample \N{MINUS SIGN} buffer",
         fontsize=19, weight="bold", color="#172a3a")
fig.text(.11, .885, "Direct pointwise subtraction  |  buffer multiplier = 1",
         fontsize=12, color="#475569")
ax.plot(x, y, color="#087e8b", linewidth=1.25)
ax.axhline(0, color="#64748b", linewidth=.9, linestyle="--", zorder=0)
ax.set_xlim(x[0], x[-1])
ax.set_ylim(min(-.65, y.min()-.05), max(.85, y.max()+.05))
ax.set_xlabel("Magnetic field (mT)", labelpad=10)
ax.set_ylabel("Difference (exported intensity units)", labelpad=10)
ax.xaxis.set_major_locator(MultipleLocator(100))
ax.yaxis.set_major_locator(MultipleLocator(.2))
ax.grid(True, alpha=.18, linewidth=.7)
ax.spines[["right", "top"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color("#94a3b8")
ax.tick_params(colors="#334155")
fig.text(.11, .105, "5,001 matched field points \N{BULLET} No smoothing, normalization, or baseline correction",
         fontsize=10, color="#475569")
fig.text(.11, .065, "Sample/buffer acquisition matching and the appropriate physical scale remain unverified.",
         fontsize=10, color="#475569")
for extension in ("png", "svg"):
    fig.savefig(OUT / ("IsdG_sample_minus_buffer." + extension), dpi=190,
                facecolor="white")
plt.close(fig)

validation = {
    "source_sample_sha256": hashlib.sha256(sample_path.read_bytes()).hexdigest(),
    "source_buffer_sha256": hashlib.sha256(buffer_path.read_bytes()).hexdigest(),
    "rows_each": len(rows),
    "exactly_aligned_decimal_fields": True,
    "exported_differences_verified_exactly": True,
    "buffer_multiplier": 1,
    "field_range_mT": [str(rows[0][1]), str(rows[-1][1])],
    "minimum_difference": str(min(row[4] for row in rows)),
    "maximum_difference": str(max(row[4] for row in rows)),
    "physical_acquisition_matching_verified": False,
    "HS_LS_population_ratio": None,
}
(ROOT / "work" / "difference_validation.json").write_text(
    json.dumps(validation, indent=2), encoding="utf-8")

notes = """IsdG EPR: direct sample-minus-buffer difference

Source: the sample.txt and buffer.txt now in the user's IsdG_EPR folder.
All 5001 fields align exactly as exported. Each difference is computed as
sample intensity minus 1 times buffer intensity, using decimal arithmetic.
The CSV was reread and every exported difference checked exactly.
Field is converted from G to mT by division by 10 for plotting.
There is no interpolation, smoothing, intensity normalization, or baseline
correction. Original files are unchanged.

The multiplier of 1 implements the requested arithmetic subtraction; it is not
evidence that sample and buffer were measured with the same response. Different
gain, power, modulation, temperature, and averaging can affect a physical blank
correction. The selected exported files contain no acquisition metadata.

HS:LS population ratio
No numerical population ratio is reported. Relative derivative peak heights
are not relative numbers of high-spin and low-spin centers. Their intensities
also depend on transition probabilities, linewidths, level populations,
temperature, saturation, and overlap between the species.

A simultaneous quantitative HS/LS model needs actual frequency and temperature,
appropriate Hamiltonians and transition intensities, a justified background,
and acquisition conditions consistent with quantitative measurements.
An unknown overall common scale can cancel in a relative fit, but the response
per HS center versus per LS center does not cancel automatically.
The earlier 9.5 GHz, 10 K and D/E examples are not measured values for this data.
No such values were inserted to produce an assumed ratio.

Source references:
EasySpin official documentation, experimental settings (temperature/intensities):
https://easyspin.org/documentation/cwepr_exp.html

Gupta et al., J. Am. Chem. Soc. 132, 1098-1109 (2010), original heme study.
Methods describe simulations including intensity factors for quantitation:
https://feradical.utsa.edu/labdoc/JACS2010_TDO.pdf

Files:
IsdG_sample_minus_buffer.png - difference plot.
IsdG_sample_minus_buffer.svg - vector plot.
IsdG_sample_minus_buffer.csv - field, raw sample, raw buffer, and difference.
plot_IsdG_difference.m - MATLAB plot of the supplied difference CSV.
"""
(OUT / "IsdG_difference_notes.txt").write_text(notes, encoding="utf-8")
print(json.dumps(validation, indent=2))
