from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "image.png"
OUTPUT_DIR = ROOT / "figure_s2_absolute"
OUTPUT_PNG = OUTPUT_DIR / "figure_s2_absolute_by_isolate.png"
OUTPUT_CSV = OUTPUT_DIR / "figure_s2_digitized_counts.csv"

# Pixel coordinates at the highest labeled y-axis tick and at zero:
# (class, y of labeled tick, y of zero baseline, tick value).
PANELS = (("Aliphatic hydrocarbons", 8, 39, 253, 40),
          ("Aromatic hydrocarbons", 398, 418, 644, 35),
          ("Polycyclic aromatic hydrocarbons (PAHs)", 792, 806, 1035, 25))
PLOT_X0, PLOT_X1 = 60, 860
BAR_DARK_THRESHOLD = 80


def column_runs(values: np.ndarray, threshold: int) -> list[tuple[int, int]]:
    active = np.flatnonzero(values > threshold)
    runs: list[tuple[int, int]] = []
    for value in active:
        if not runs or value > runs[-1][1] + 1:
            runs.append((int(value), int(value)))
        else:
            runs[-1] = (runs[-1][0], int(value))
    return runs


def detect_bars(gray: np.ndarray) -> tuple[list[tuple[int, int]], list[int]]:
    _, plot_top, _, baseline, _ = PANELS[0]
    darkness = (gray[plot_top + 5:baseline - 1, PLOT_X0:PLOT_X1] < BAR_DARK_THRESHOLD).sum(axis=0)
    runs = column_runs(darkness, 18)
    # The y-axis and grid lines are excluded by the interior x limits and threshold.
    if len(runs) != 68:
        raise ValueError(f"Expected 68 isolate bars in panel A, detected {len(runs)}")
    centers = [PLOT_X0 + (left + right) // 2 for left, right in runs]
    return runs, centers


def panel_values(gray: np.ndarray, centers: list[int]) -> list[list[int]]:
    values_by_panel: list[list[int]] = []
    for _, plot_top, tick_y, baseline, tick_value in PANELS:
        values = []
        for center in centers:
            # Median across the black bar width dampens antialiasing at its edges.
            x0, x1 = max(PLOT_X0, center - 2), min(PLOT_X1, center + 3)
            black_rows = np.flatnonzero((gray[plot_top:baseline, x0:x1] < BAR_DARK_THRESHOLD).mean(axis=1) > 0.6)
            if not len(black_rows):
                raise ValueError(f"Could not read bar at x={center}, panel={plot_top}")
            bar_top = plot_top + int(black_rows[0])
            pixel_height = baseline - bar_top
            value = round(pixel_height / (baseline - tick_y) * tick_value)
            values.append(max(0, value))
        values_by_panel.append(values)
    return values_by_panel


def make_figure(image: Image.Image, centers: list[int], counts: list[list[int]]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    labels = [str(i) for i in range(1, len(centers) + 1)]
    colors = ["#2A9D8F", "#E9A23B", "#5267A8"]
    fig, ax = plt.subplots(figsize=(23, 8.4))
    x = np.arange(len(centers), dtype=float)
    bar_width = 0.27
    offsets = (-bar_width, 0, bar_width)
    for (class_name, *_), values, color, offset in zip(PANELS, counts, colors, offsets):
        ax.bar(x + offset, values, color=color, width=bar_width, label=class_name,
               edgecolor="white", linewidth=0.25)
    ax.set_ylabel("Absolute gene count per class")
    ax.set_title("Figure S2 | Absolute pollutant-metabolism and degradation gene counts", pad=12)
    ax.set_xlim(-0.5, len(centers) - 0.5)
    ymax = int(np.ceil(max(max(values) for values in counts) / 5) * 5)
    ax.set_ylim(0, ymax)
    ax.grid(axis="y", color="#d9dee5", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(title="Functional class", frameon=False, ncol=3, loc="upper right")
    ax.set_xticks([])
    fig.text(
        0.5, 0.015,
        "Class-specific absolute counts digitized from the supplied image; categories may overlap and are not summed. "
        "Values are image-derived estimates, not recovered raw counts.",
        ha="center", fontsize=9, color="#58616b",
    )
    fig.subplots_adjust(left=0.06, right=0.99, top=0.91, bottom=0.06)
    fig.savefig(OUTPUT_PNG, dpi=220, facecolor="white")
    plt.close(fig)

    # Preserve the original isolate/taxon labels from panel A instead of guessing OCR.
    label_strip = image.crop((PLOT_X0, 251, PLOT_X1, 385))
    chart = Image.open(OUTPUT_PNG).convert("RGB")
    plot_left = round(chart.width * 0.06)
    plot_width = round(chart.width * (0.99 - 0.06))
    label_height = round(label_strip.height * plot_width / label_strip.width)
    label_strip = label_strip.resize((plot_width, label_height), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (chart.width, chart.height + label_strip.height + 20), "white")
    canvas.paste(chart, (0, 0))
    canvas.paste(label_strip, (plot_left, chart.height))
    canvas.save(OUTPUT_PNG)

    with OUTPUT_CSV.open("w", encoding="utf-8", newline="") as handle:
        import csv

        writer = csv.writer(handle)
        writer.writerow(["source_order", *(panel[0] for panel in PANELS)])
        for index in range(len(centers)):
            writer.writerow([index + 1, *(values[index] for values in counts)])


def main() -> None:
    image = Image.open(SOURCE).convert("RGB")
    gray = np.asarray(image.convert("L"))
    runs, centers = detect_bars(gray)
    counts = panel_values(gray, centers)
    print("detected bars:", len(runs))
    print("panel class totals:", [sum(values) for values in counts])
    print("first/last counts:", [(values[:5], values[-5:]) for values in counts])
    make_figure(image, centers, counts)


if __name__ == "__main__":
    main()
