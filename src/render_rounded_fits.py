"""Render saved rounded-surface fits without running another optimization."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from fit_rounded import DISPLAY_NAMES, plot as plot_rounded_fits, predict
from model import sphere_directions
from fit import metrics

ROOT = Path(__file__).resolve().parent.parent
NAVY = "#18324b"
TEAL = "#168b8c"
GRAY = "#73808a"
OUTPUT_NAMES = {
    "rounded_square_like": "9_rounded_square_like_surface.png",
    "rounded_near_sinusoid": "10_rounded_near_sinusoidal_surface.png",
}


def render_case(record, config, case, filename):
    settings = config["rounded"]
    directions = sphere_directions(4096)
    surface, x, rendered, target = predict(
        record["parameters"], "offset", settings, config, directions, 3
    )
    score = metrics(rendered, target)
    n = len(surface.heights)
    vertices = np.arange(n + 1) / n
    heights = np.r_[surface.heights, surface.heights[0]]
    rmse = score["rmse"]

    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.labelcolor": NAVY, "text.color": NAVY,
    })
    fig, axes = plt.subplots(2, 1, figsize=(8.2, 6.4))
    ax = axes[0]
    ax.plot(vertices, heights, color=TEAL, lw=2.2, solid_capstyle="round", label="Fitted surface")
    ax.axhline(0, color=GRAY, ls=(0, (4, 3)), lw=1.1, label="Zero-height reference")
    ax.set(xlabel="X / period", ylabel="Height / period", xlim=(0, 1))
    ax.grid(axis="y", alpha=0.18, lw=0.7)
    ax.legend(loc="upper right", frameon=True, framealpha=0.96, fontsize=9)

    ax = axes[1]
    ax.plot(x, target, color=NAVY, lw=2.1, ls=(0, (5, 2)), label="Target triangle wave")
    ax.plot(x, rendered, color=TEAL, lw=1.8, label="Rendered luminance")
    ax.set(xlabel="X / period", ylabel="Relative linear luminance", xlim=(0, 1))
    ax.grid(alpha=0.18, lw=0.7)
    ax.legend(loc="lower left", frameon=True, framealpha=0.96, fontsize=9)

    low, high = record["corner_bounds"]
    # Keep the title and run details on distinct lines, with a generous buffer
    # before the first panel so neither overlaps when rendered at different DPI.
    fig.suptitle(DISPLAY_NAMES[case], y=0.975, fontsize=13, fontweight="semibold", color=NAVY)
    fig.text(0.5, 0.91,
             f"Offset triangle target · seed {record['seed']} · corners {low:g}–{high:g} · RMSE {rmse:.5f}",
             ha="center", fontsize=9.5, color="#52616b")
    fig.subplots_adjust(left=0.12, right=0.98, bottom=0.09, top=0.82, hspace=0.48)
    fig.savefig(ROOT / "results" / "figures" / filename, dpi=220, facecolor="white")
    plt.close(fig)
    return {"case": case, "display_name": DISPLAY_NAMES[case], "seed": record["seed"],
            "rmse": float(rmse), "directions": len(directions),
            "luminance_positions": len(x), "corner_bounds": [low, high], "target": "offset"}


def main():
    data_path = ROOT / "results" / "data" / "rounded_fits.json"
    data = json.loads(data_path.read_text())
    if data.get("status") != "complete":
        raise ValueError("Complete results/data/rounded_fits.json before rendering rounded fits.")
    config = data["config"]
    figures = ROOT / "results" / "figures"
    plot_rounded_fits(data, figures)
    outputs = []
    for case in ("rounded_square_like", "rounded_near_sinusoid"):
        matches = [r for r in data["runs"] if r["case"] == case and r["target"] == "offset" and r["seed"] == 7]
        if len(matches) != 1:
            raise ValueError(f"Expected one saved seed-7 offset fit for {case}; found {len(matches)}.")
        outputs.append(render_case(matches[0], config, case, OUTPUT_NAMES[case]))
    out_path = ROOT / "results" / "data" / "rounded_surface_fit_renders.json"
    out_path.write_text(json.dumps({"source": "rounded_fits.json seed-7 offset-target records",
                                    "renderer": "src/model.py via src/fit_rounded.py",
                                    "outputs": outputs}, indent=2) + "\n")
    for result in outputs:
        print(f"{result['display_name']}: offset-target RMSE {result['rmse']:.5f}")


if __name__ == "__main__":
    main()
