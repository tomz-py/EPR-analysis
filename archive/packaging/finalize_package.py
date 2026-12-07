# Archived workflow example: review the prerequisites in docs/script_catalog.md.
# Personal installation/input paths were replaced for this repository.
# This is reference code; it is not a standalone supported entry point.

from pathlib import Path
from decimal import Decimal
import hashlib
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "work" / "package" / "IsdG_EPR"
OUTPUT = ROOT / "outputs" / "IsdG_EPR.zip"
OUTPUT.parent.mkdir(exist_ok=True)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

# Confirm against the actual original-upload preview files still available.
originals = {
    "Pasted text (2).txt":
        Path(r"data/local/original_uploads\Pasted text (2).txt"),
    "Pasted text(20261205-235157).txt":
        Path(r"data/local/original_uploads\Pasted text(20261205-235157).txt"),
}
for name, original in originals.items():
    assert original.exists(), "Original uploaded file unavailable"
    assert sha(original) == sha(PACKAGE / "raw_sources" / name)

for role in ("sample", "buffer"):
    text = (PACKAGE / (role + ".txt")).read_text(encoding="utf-8")
    assert "PLACEHOLDER" not in text.upper()
    rows = [line.split() for line in text.splitlines() if line and not line.startswith("#")]
    assert len(rows) == 5001
    assert all(len(row) == 2 and all(Decimal(v).is_finite() for v in row) for row in rows)
    original_name = list(originals)[0 if role == "sample" else 1]
    original_lines = [line.split() for line in originals[original_name].read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    assert rows == [line[1:] for line in original_lines[1:]]
    template_lines = (PACKAGE / "templates" / (role + ".txt")).read_text().splitlines()
    assert all(not line.strip() or line.startswith("#") for line in template_lines)
    assert "PLACEHOLDER" in "\n".join(template_lines)

expected = {
    "fit_IsdG.m", "sample.txt", "buffer.txt", "README_FIRST.txt",
    "ACQUISITION_PARAMETERS.txt", "PROVENANCE.txt", "VALIDATION.txt",
    "raw_sources/Pasted text (2).txt",
    "raw_sources/Pasted text(20261205-235157).txt",
    "templates/sample.txt", "templates/buffer.txt",
}
actual = {p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob("*") if p.is_file()}
assert actual - {"SHA256SUMS.txt"} == expected, (actual, expected)
manifest = "\n".join(sha(PACKAGE / name) + "  " + name for name in sorted(expected)) + "\n"
(PACKAGE / "SHA256SUMS.txt").write_text(manifest, encoding="utf-8")
files = sorted(p for p in PACKAGE.rglob("*") if p.is_file())
with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for path in files:
        archive.write(path, path.relative_to(PACKAGE.parent).as_posix())
with zipfile.ZipFile(OUTPUT) as archive:
    assert archive.testzip() is None
    assert len(archive.namelist()) == len(files) == 12
    for path in files:
        name = path.relative_to(PACKAGE.parent).as_posix()
        assert archive.read(name) == path.read_bytes()
        assert name.startswith("IsdG_EPR/") and ".." not in name.split("/")
print("PASS: original upload hashes, 10002 preserved data rows, blank templates.")
print("PASS: ZIP integrity and all 12 archived files match the package.")
print("ZIP:", OUTPUT)
print("Bytes:", OUTPUT.stat().st_size)
print("SHA256:", sha(OUTPUT))
