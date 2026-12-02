"""Combined fixed-target comparison of all model families (figure 8).

Reads saved results only; run analyze.py and fit_rounded.py first. Only fixed-target
fits are included, because the offset target scores a different profile.
"""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from model import sphere_directions, render, triangle_target
from fit import decode
import fit_rounded

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "results" / "data"
FIGURES = ROOT / "results" / "figures"
PIECEWISE, ROUNDED = "#147d92", "#c8702a"


def rows():
    """(label, vertices, colour, saved record, renderer) for every fixed-target fit, in display order."""
    analysis = json.loads((DATA / "analysis.json").read_text())
    rounded = json.loads((DATA / "rounded_fits.json").read_text())
    if analysis["status"] != "complete" or rounded["status"] != "complete":
        raise ValueError("Finish analyze.py and fit_rounded.py first")
    config, segments = analysis["config"], analysis["config"]["segments"]
    fits = {r["family"]: r for r in analysis["selected_fits"]}
    n32 = next(r for r in analysis["sensitivity"] if r["label"] == "N32")
    best = {r["case"]: r for r in rounded["selected_fits"] if r["target"] == "fixed"}

    def piecewise(record, n, family):
        def draw(directions):
            surface, mu, kappa = decode(record["parameters"], family, n)
            x, y = render(surface, directions, mu, kappa, samples_per_segment=15)
            return surface.heights, x, y
        return draw

    def smooth(record):
        def draw(directions):
            surface, x, y, _ = fit_rounded.predict(record["parameters"], "fixed", rounded["config"]["rounded"],
                                                   rounded["config"], directions, 15)
            return surface.heights, x, y
        return draw

    table = [("Flat control", segments, PIECEWISE, fits["flat"], piecewise(fits["flat"], segments, "flat")),
             ("Sinusoid", segments, PIECEWISE, fits["sinusoid"], piecewise(fits["sinusoid"], segments, "sinusoid")),
             ("Square-like", segments, PIECEWISE, fits["square_like"],
              piecewise(fits["square_like"], segments, "square_like")),
             ("Free surface", segments, PIECEWISE, fits["free"], piecewise(fits["free"], segments, "free")),
             ("Free surface (one seed)", 32, PIECEWISE, n32, piecewise(n32, 32, "free"))]
    for case, name in (("rounded_square_like", "Rounded square-like surface"),
                       ("rounded_near_sinusoid", "Rounded near-sinusoidal surface")):
        table.append((name, rounded["config"]["rounded"]["vertices"], ROUNDED, best[case], smooth(best[case])))
    return config, table


def plot(config, table):
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
    fig = plt.figure(figsize=(17, 6.5))
    grid = fig.add_gridspec(1, 3, left=0.235, right=0.985, bottom=0.14, top=0.68,
                            wspace=0.42, width_ratios=[1.55, 1, 1])
    axes = [fig.add_subplot(grid[0, i]) for i in range(3)]

    labels = [f"{name}, {n} vertices" for name, n, *_ in table]
    rmse = [record["evaluation_metrics"]["rmse"] for _, _, _, record, _ in table]
    bars = axes[0].barh(labels[::-1], rmse[::-1], color=[c for _, _, c, _, _ in table][::-1])
    axes[0].bar_label(bars, fmt="%.4f", padding=3, fontsize=9)
    axes[0].set(title="Error against the fixed target", xlabel="Dense-grid RMSE", xlim=(0, 1.2 * max(rmse)))

    directions = sphere_directions(16384)
    shown = ("Free surface", "Free surface (one seed)",
             "Rounded square-like surface", "Rounded near-sinusoidal surface")
    styles = dict(zip(shown, [(PIECEWISE, "--"), (PIECEWISE, "-"), (ROUNDED, "--"), (ROUNDED, "-")]))
    x_target = np.linspace(0, 1, 601)
    axes[2].plot(x_target, triangle_target(x_target, mean=config["target_mean"], contrast=config["target_contrast"]),
                 color="#172b45", lw=2.4, label="Target")
    for name, n, _, record, draw in table:
        if name not in shown:
            continue
        heights, x, y = draw(directions)
        heights = heights - heights.mean()
        colour, line = styles[name]
        label = f"{name}, {n} vertices"
        axes[1].plot(np.arange(n + 1) / n, np.r_[heights, heights[0]], line, color=colour, lw=1.6, label=label)
        axes[2].plot(x, y, line, color=colour, lw=1.4, label=label)
    axes[1].set(title="Fitted geometry", xlabel="X / period", ylabel="Height / period", xlim=(0, 1), ylim=(-0.15, 0.15))
    axes[2].set(title="Target and fitted luminance", xlabel="X / period", ylabel="Relative linear luminance",
                xlim=(0, 1), ylim=(0.2, 1.8))
    handles, legend_labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, legend_labels, loc="upper center", bbox_to_anchor=(0.61, 0.79),
               ncol=2, fontsize=8.5, frameon=True, framealpha=0.96)
    for ax in axes[1:]:
        ax.grid(alpha=0.15)
    # Center the full heading block over the plotted panels, not the reserved label margin.
    fig.suptitle("Model comparison on the fixed target", x=0.61, y=0.975, fontsize=16, fontweight="bold")
    fig.text(0.61, 0.925,
             "Mean 1 · contrast 0.6 · 16,384 light directions · 15 samples per segment",
             ha="center", fontsize=10, color="#52616b")
    fig.text(0.61, 0.89, "Rounded fits show the best of four seeds", ha="center", fontsize=9.5,
             color="#52616b")
    fig.savefig(FIGURES / "8_fixed_target_comparison.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    config, table = rows()
    for name, n, _, record, _ in table:
        print(f"{name:32s} {n:3d} vertices  RMSE {record['evaluation_metrics']['rmse']:.5f}")
    plot(config, table)
