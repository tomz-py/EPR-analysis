"""Plot the EPR spectrum shown in the reference image.

Provide a legacy reference-format CSV with --data, or put your file at
data/local/epr_corrected_data.csv. No measured spectrum ships with this repository.
From the repository root:
py python/plot_epr_reference.py --data data/local/epr_corrected_data.csv
Install the plotting dependency first: py -m pip install matplotlib
"""

import argparse
import csv
from decimal import Decimal
from pathlib import Path


FOLDER = Path(__file__).resolve().parents[1]
DATA_FILE = FOLDER / "data" / "local" / "epr_corrected_data.csv"
PNG_FILE = FOLDER / "results" / "epr_reference_spectrum.png"
SVG_FILE = FOLDER / "results" / "epr_reference_spectrum.svg"


def load_spectrum(path):
    """Read the aligned data and calculate sample minus buffer exactly once."""
    field = []
    corrected = []

    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"Field_G", "Sample_intensity", "Buffer_intensity"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("The CSV must contain: " + ", ".join(sorted(required)))

        previous_field = None
        for line_number, row in enumerate(reader, start=2):
            b = Decimal(row["Field_G"])
            sample = Decimal(row["Sample_intensity"])
            buffer = Decimal(row["Buffer_intensity"])
            if not all(value.is_finite() for value in (b, sample, buffer)):
                raise ValueError(f"Non-finite data at CSV line {line_number}.")
            if previous_field is not None and b <= previous_field:
                raise ValueError("Magnetic field must be unique and increasing.")

            # Direct subtraction: no smoothing, scaling, or baseline adjustment.
            difference = sample - buffer
            saved = row.get("Corrected_intensity_sample_minus_buffer")
            if saved and difference != Decimal(saved):
                raise ValueError(f"Saved correction disagrees at line {line_number}.")

            field.append(float(b))
            corrected.append(float(difference))
            previous_field = b

    if len(field) < 2:
        raise ValueError("At least two data points are required.")
    return field, corrected


def main():
    parser = argparse.ArgumentParser(description='Plot the legacy reference-format EPR CSV.')
    parser.add_argument('--data',type=Path,default=DATA_FILE)
    parser.add_argument('--output-dir',type=Path,default=FOLDER/'results')
    parser.add_argument('--no-show',action='store_true')
    args = parser.parse_args()
    data_file = args.data
    args.output_dir.mkdir(parents=True,exist_ok=True)
    png_file = args.output_dir/'epr_reference_spectrum.png'
    svg_file = args.output_dir/'epr_reference_spectrum.svg'
    if args.no_show:
        import matplotlib
        matplotlib.use('Agg')
    if not data_file.is_file():
        raise SystemExit(f"Provide the legacy reference CSV with --data. Expected default:\n{data_file}")

    field, corrected = load_spectrum(data_file)

    try:
        import matplotlib.pyplot as plt
        from matplotlib.ticker import StrMethodFormatter
    except ImportError:
        raise SystemExit("Install Matplotlib, then run again:\npy -m pip install matplotlib")

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans"],
        "font.size": 10,
        "svg.fonttype": "none",
    })

    fig, ax = plt.subplots(figsize=(12, 4.5), facecolor="white")
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.25, top=0.94)

    ax.plot(field, corrected, color="#008060", linewidth=0.85)
    ax.axhline(0, color="#CBD3DB", linewidth=0.8, linestyle=(0, (4, 3)))

    ax.set_xlabel("Magnetic field (G)", labelpad=15)
    ax.set_ylabel("Intensity (exported units)", labelpad=20)
    ax.set_xlim(field[0], field[-1])
    ax.set_xticks([500, 1500, 2500, 3500, 4500, field[-1]])
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))

    padding = 0.08 * (max(corrected) - min(corrected))
    padding = padding or 0.01
    ax.set_ylim(min(corrected) - padding, max(corrected) + padding)
    ax.set_yticks([-0.5, 0.0, 0.5])
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:.2f}"))

    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#E5E9ED", linewidth=0.7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#8A969F")
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(colors="#263441", labelsize=9)

    fig.text(
        0.11, 0.035,
        "Direct subtraction. No smoothing, normalization, or additional baseline correction.",
        fontsize=8.5, color="#4D5760",
    )

    # Save before showing: closing the plot window will not lose the files.
    fig.savefig(png_file, dpi=300, facecolor="white")
    fig.savefig(svg_file, facecolor="white")
    print(f"Plotted {len(field):,} points from {field[0]:g} to {field[-1]:.4f} G.")
    print(f"Saved: {png_file}")
    print(f"Saved: {svg_file}")
    if not args.no_show:
        plt.show()


if __name__ == "__main__":
    main()
