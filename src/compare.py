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
    for case, name in (("fitD", "Rounded, corners ≥ 2 (fitD)"), ("fitB", "Rounded, corners ≥ 0.5 (fitB)")):
        table.append((name, rounded["config"]["rounded"]["vertices"], ROUNDED, best[case], smooth(best[case])))
    return config, table


def plot(config, table):
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=(16, 5), layout="constrained", gridspec_kw={"width_ratios": [1.25, 1, 1]})

    labels = [f"{name}, {n} vertices" for name, n, *_ in table]
    rmse = [record["evaluation_metrics"]["rmse"] for _, _, _, record, _ in table]
    bars = axes[0].barh(labels[::-1], rmse[::-1], color=[c for _, _, c, _, _ in table][::-1])
    axes[0].bar_label(bars, fmt="%.4f", padding=3, fontsize=9)
    axes[0].set(title="Error against the fixed target", xlabel="Dense-grid RMSE", xlim=(0, 1.2 * max(rmse)))

    directions = sphere_directions(16384)
    shown = ("Free surface", "Free surface (one seed)", "Rounded, corners ≥ 2 (fitD)", "Rounded, corners ≥ 0.5 (fitB)")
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
    axes[1].legend(fontsize=8, loc="upper right")
    for ax in axes[1:]:
        ax.grid(alpha=0.15)
    fig.suptitle("All models against the fixed target (mean 1, contrast 0.6)\n"
                 "16,384 light directions; 15 samples per segment; rounded fits are the best of four seeds",
                 fontsize=14, fontweight="bold")
    fig.savefig(FIGURES / "8_fixed_target_comparison.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    config, table = rows()
    for name, n, _, record, _ in table:
        print(f"{name:32s} {n:3d} vertices  RMSE {record['evaluation_metrics']['rmse']:.5f}")
    plot(config, table)
