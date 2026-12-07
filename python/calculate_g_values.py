"""Convert specified magnetic-field positions to approximate feature-based g values."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

# 10^13 / (Bohr magneton in Hz/T), from NIST 2022 CODATA.
G_FIELD_COEFFICIENT = Decimal("714.47735155")


def positive_decimal(value, name):
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(name + " must be numerical.") from exc
    if not number.is_finite() or number <= 0:
        raise ValueError(name + " must be finite and positive.")
    return number


def g_from_field(frequency_ghz, field, field_unit="G"):
    frequency = positive_decimal(frequency_ghz, "Frequency")
    field = positive_decimal(field, "Field")
    if field_unit not in ("G", "mT"):
        raise ValueError("Field unit must be G or mT.")
    field_g = field * (Decimal("10") if field_unit == "mT" else Decimal("1"))
    return G_FIELD_COEFFICIENT * frequency / field_g


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frequency-ghz", required=True)
    parser.add_argument("--field-unit", choices=["G", "mT"], required=True)
    parser.add_argument("--fields", nargs="+", required=True)
    parser.add_argument("--output-csv", type=Path)
    args = parser.parse_args()
    try:
        rows = [(str(positive_decimal(field, "Field")),
                 str(g_from_field(args.frequency_ghz, field, args.field_unit)))
                for field in args.fields]
    except ValueError as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(f"Field_{args.field_unit},g")
    for field, g_value in rows:
        print(f"{field},{float(g_value):.8f}")
    if args.output_csv:
        args.output_csv.parent.mkdir(parents=True, exist_ok=True)
        with args.output_csv.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["Field_" + args.field_unit, "g"])
            writer.writerows(rows)
    print("Feature-based estimates; these are not automatically fitted principal g values.")


if __name__ == "__main__":
    main()
