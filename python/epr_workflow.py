"""Validate two EPR spectra, subtract the configured blank, and save the result."""

import argparse
import csv
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def finite_decimal(value, label):
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(label + " must be numerical.") from exc
    if not number.is_finite():
        raise ValueError(label + " must be finite.")
    return number


def read_spectrum(path):
    """Read two columns, or sequential index/field/intensity, without dropping rows."""
    path = Path(path)
    text = path.read_text(encoding="utf-8-sig")
    if "PLACEHOLDER" in text.upper():
        raise ValueError(str(path) + " is a placeholder; supply measured data.")
    rows = []
    header_seen = False
    width = None
    for line_number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith(("#", "%")):
            continue
        lower = line.lower()
        if not rows and not header_seen and "field" in lower and (
                "intensity" in lower or "sample" in lower):
            header_seen = True
            continue
        parts = [x.strip() for x in line.split(",")] if "," in line else line.split()
        if len(parts) not in (2, 3):
            raise ValueError(f"{path.name}, line {line_number}: expected 2 or 3 columns.")
        if width is not None and len(parts) != width:
            raise ValueError(f"{path.name}, line {line_number}: inconsistent column count.")
        width = len(parts)
        values = [finite_decimal(v, f"{path.name}, line {line_number}") for v in parts]
        if width == 3:
            if values[0] != len(rows) + 1:
                raise ValueError(f"{path.name}, line {line_number}: index must run 1,2,3,...")
            values = values[1:]
        rows.append(tuple(values))
    if len(rows) < 3:
        raise ValueError(path.name + " needs at least three measured rows.")
    steps = [b[0] - a[0] for a, b in zip(rows, rows[1:])]
    if all(value < 0 for value in steps):
        rows.reverse()
    elif not all(value > 0 for value in steps):
        raise ValueError(path.name + ": fields must be unique and strictly monotonic.")
    return rows


def subtract_rows(sample, buffer, scale=Decimal("1"), tolerance=Decimal("0")):
    """Return sample field, buffer field, raw values, scale, and difference."""
    scale = finite_decimal(scale, "Buffer scale")
    tolerance = finite_decimal(tolerance, "Field tolerance")
    if scale < 0 or tolerance < 0:
        raise ValueError("Buffer scale and field tolerance must be nonnegative.")
    if len(sample) != len(buffer):
        raise ValueError("Sample and buffer row counts differ; subtraction stopped.")
    if not sample:
        raise ValueError("No data rows.")
    result = []
    with localcontext() as context:
        context.prec = 50
        for index, (s, b) in enumerate(zip(sample, buffer), 1):
            if abs(s[0] - b[0]) > tolerance:
                raise ValueError(f"Field mismatch at point {index}; no interpolation is applied.")
            result.append((s[0], b[0], s[1], b[1], scale, s[1] - scale * b[1]))
    return result


def plot_difference(rows, unit, output_dir, show=False):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    factor = Decimal("0.1") if unit == "G" else Decimal("1")
    field = [float(row[0] * factor) for row in rows]
    intensity = [float(row[5]) for row in rows]
    scale = rows[0][4]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(field, intensity, color="#087e8b", linewidth=1.2)
    ax.axhline(0, color="#64748b", linestyle="--", linewidth=0.8)
    ax.set(xlabel="Magnetic field (mT)", ylabel="Difference (exported intensity units)",
           title=f"EPR sample minus scaled buffer (multiplier = {scale})")
    ax.set_xlim(field[0], field[-1])
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.18)
    fig.text(0.12, 0.035, "Direct subtraction; acquisition matching is unverified.",
             fontsize=9, color="#475569")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    for extension in ("png", "svg"):
        fig.savefig(output_dir / ("IsdG_sample_minus_buffer." + extension),
                    dpi=180, facecolor="white")
    if show:
        plt.show()
    plt.close(fig)


def process(sample_path, buffer_path, output_dir, field_unit,
            buffer_scale="1", field_tolerance="0", make_plot=True, show=False):
    if field_unit not in ("G", "mT"):
        raise ValueError("Field unit must be G or mT.")
    sample_path, buffer_path, output_dir = map(Path, (sample_path, buffer_path, output_dir))
    csv_path = output_dir / "IsdG_sample_minus_buffer.csv"
    targets = [csv_path, output_dir / "processing_metadata.json",
               output_dir / "IsdG_sample_minus_buffer.png",
               output_dir / "IsdG_sample_minus_buffer.svg"]
    inputs = {sample_path.resolve(), buffer_path.resolve()}
    if any(path.resolve() in inputs for path in targets):
        raise ValueError("An output would overwrite an input file; choose another output folder.")
    sample, buffer = read_spectrum(sample_path), read_spectrum(buffer_path)
    rows = subtract_rows(sample, buffer, buffer_scale, field_tolerance)
    output_dir.mkdir(parents=True, exist_ok=True)
    factor_to_g = Decimal("1") if field_unit == "G" else Decimal("10")
    columns = ["Field_G", "Field_mT", "Buffer_Field_G", "Sample", "Buffer",
               "Buffer_scale", "Sample_minus_buffer"]
    exported = []
    with localcontext() as context:
        context.prec = 50
        for sf, bf, sy, by, scale, difference in rows:
            exported.append((sf * factor_to_g, sf * factor_to_g / Decimal("10"),
                             bf * factor_to_g, sy, by, scale, difference))
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows([[format(v, "f") for v in row] for row in exported])
    # Verify the numerical values actually written, not only in-memory arrays.
    with csv_path.open(encoding="utf-8-sig", newline="") as handle:
        reread = [tuple(Decimal(row[name]) for name in columns)
                  for row in csv.DictReader(handle)]
    if reread != exported:
        raise RuntimeError("CSV verification failed.")
    metadata = {
        "sample_file": sample_path.name,
        "buffer_file": buffer_path.name,
        "sample_sha256": hashlib.sha256(sample_path.read_bytes()).hexdigest(),
        "buffer_sha256": hashlib.sha256(buffer_path.read_bytes()).hexdigest(),
        "points": len(rows),
        "input_field_unit": field_unit,
        "buffer_scale": str(rows[0][4]),
        "field_tolerance_in_input_units": str(finite_decimal(field_tolerance, "Tolerance")),
        "maximum_field_mismatch_in_input_units": str(max(abs(r[0] - r[1]) for r in rows)),
        "operation": "sample - buffer_scale * buffer",
        "interpolation": False,
        "smoothing": False,
        "baseline_correction": False,
        "csv_verified": True,
        "acquisition_matching_verified": False,
    }
    (output_dir / "processing_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    if make_plot:
        plot_difference(rows, field_unit, output_dir, show=show)
    return {"csv": csv_path, "rows": rows, "metadata": metadata}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, required=True)
    parser.add_argument("--buffer", type=Path, required=True)
    parser.add_argument("--field-unit", choices=["G", "mT"], required=True)
    parser.add_argument("--buffer-scale", default="1")
    parser.add_argument("--field-tolerance", default="0",
                        help="Allowed export-rounding mismatch, in the input field unit.")
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT / "results")
    parser.add_argument("--no-plot", action="store_true")
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()
    try:
        result = process(args.sample, args.buffer, args.output_dir, args.field_unit,
                         args.buffer_scale, args.field_tolerance,
                         make_plot=not args.no_plot, show=args.show)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(f"Processed {len(result['rows']):,} aligned points.")
    print(f"Saved: {result['csv']}")
    print("No smoothing or baseline correction. Acquisition matching remains unverified.")


if __name__ == "__main__":
    main()
