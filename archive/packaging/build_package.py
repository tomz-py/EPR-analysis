# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

from pathlib import Path
from decimal import Decimal
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "work" / "package" / "IsdG_EPR"
PRIOR = ROOT.parent / "historical_workspace" / "work"
SOURCES = [
    ("sample", PRIOR / "source_sample.txt", "Pasted text (2).txt",
     "59d0020831eabcc55c372f6e635838e57aedb354f38c444dbe23f9cc48926d2c"),
    ("buffer", PRIOR / "source_buffer.txt", "Pasted text(20261205-235157).txt",
     "8c653177b23e62fad53a9dc3ebbf993cdbfdb896044740286fb4b867f3d0f87b"),
]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def original_rows(path):
    lines = [s.strip() for s in path.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
    assert "Field [G]" in lines[0] and "Intensity []" in lines[0]
    rows = [line.split() for line in lines[1:]]
    assert len(rows) == 5001
    for i, row in enumerate(rows, 1):
        assert len(row) == 3 and Decimal(row[0]) == i
        assert all(Decimal(s).is_finite() for s in row)
    assert all(Decimal(b[1]) > Decimal(a[1]) for a, b in zip(rows, rows[1:]))
    return rows

all_rows = {}
for role, source, original_name, expected in SOURCES:
    assert sha(source) == expected, "Source fingerprint changed: " + str(source)
    rows = original_rows(source)
    all_rows[role] = rows
    shutil.copyfile(source, PACKAGE / "raw_sources" / original_name)
    header = (
        "# RECOVERED USER EXPERIMENTAL EXPORT - " + role.upper() + "\n"
        "# Source: " + original_name + "\n"
        "# Two columns: Field_G Intensity_as_exported\n"
        "# Index column removed; numerical tokens otherwise unchanged.\n"
        "# Acquisition settings and instrument processing are unknown.\n"
    )
    contents = header + "\n".join(row[1] + "\t" + row[2] for row in rows) + "\n"
    (PACKAGE / (role + ".txt")).write_bytes(contents.replace("\n", "\r\n").encode("utf-8"))
    saved = [line.split() for line in contents.splitlines() if line and not line.startswith("#")]
    assert saved == [row[1:] for row in rows], "Numeric token mismatch"

srows, brows = all_rows["sample"], all_rows["buffer"]
assert all(Decimal(s[1]) == Decimal(b[1]) for s, b in zip(srows, brows))

provenance = """RECOVERED DATA AND SCRIPT PROVENANCE

The linked chat's accessible history contains EasySpin simulation fragments
and two screenshots, but no complete downloadable fit_IsdG.m. A new fitting
function was therefore developed using the installed EasySpin 6.0.15 reference
documentation and the explicitly provisional spin-system starts in that chat.

Earlier upload copies were recovered from the related local EPR work:

sample.txt:
  Earlier upload name: Pasted text (2).txt
  Original header: index(sample) [tab] Field [G] [tab] Intensity []
  Identity basis: explicitly marked as sample in its header.
  Original SHA-256:
  59d0020831eabcc55c372f6e635838e57aedb354f38c444dbe23f9cc48926d2c

buffer.txt:
  Earlier upload name: Pasted text(20261205-235157).txt
  Original header: index [tab] Field [G] [tab] Intensity []
  Identity basis: the other file in the earlier sample/buffer two-file workflow.
  Its header does not independently name the chemical identity of the blank.
  Original SHA-256:
  8c653177b23e62fad53a9dc3ebbf993cdbfdb896044740286fb4b867f3d0f87b

Unmodified originals are retained in raw_sources/. That folder name means
unmodified source exports, not a guarantee of unprocessed instrument data.

Conversion:
  Removed the sequential index column and replaced the header with comments.
  Field and intensity numerical strings were copied unchanged, without
  arithmetic, interpolation, smoothing, normalization, or subtraction.
  All 5001 rows from each source were retained and independently compared.
  Every field value matches exactly between the pair using decimal arithmetic.

Selection:
  Other WT-IsdG CSV exports from the earlier work were also found. They are
  different sample traces and were not silently substituted for the explicitly
  labelled original sample. The main pair reproduces the earlier two-file
  sample/buffer workflow, not a selection among those five other samples.
  A native buffer DTA was also located, but no matching DSC was available;
  an earlier audit found a different intensity array from the CSV/text blank.
  It was not substituted or assigned an inferred field axis. Confirm the
  intended matched blank from the experiment records before subtraction.

No actual acquisition settings were recoverable from the selected exports.
No fitted parameters, spin populations, or concentration measurements are
claimed. The comment-only files under templates/ contain no numerical data.
"""
(PACKAGE / "PROVENANCE.txt").write_text(provenance, encoding="utf-8")
report = {
    "points_each": len(srows),
    "field_unit": "G",
    "field_min_G": srows[0][1],
    "field_max_G": srows[-1][1],
    "exact_field_matches": 5001,
    "sample_and_buffer_numeric_strings_preserved": True,
    "original_source_hashes_verified": True,
}
(ROOT / "work" / "data_validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
