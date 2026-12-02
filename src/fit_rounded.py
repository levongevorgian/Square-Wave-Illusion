"""Rounded square-wave fits (rounded_square_like and rounded_near_sinusoid) on the shared renderer.

Each case is fitted against two targets. "offset" has peak-to-trough one with a
fitted minimum, plus a fitted light intensity, scored by error alone. "fixed" is
this repository's target (mean one, contrast 0.6) with fixed light intensity and
the same height/slope penalty as fit.py, so its scores are comparable with the
flat, sinusoid, square-like, and free families.
"""
import argparse
import json
import time
from pathlib import Path
import numpy as np
from scipy.optimize import differential_evolution, minimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from model import Surface, sphere_directions, light_direction, render, triangle_target, rounded_wave
from fit import metrics

ROOT = Path(__file__).resolve().parent.parent
CASES = ("rounded_square_like", "rounded_near_sinusoid")
DISPLAY_NAMES = {
    "rounded_square_like": "Rounded square-like surface",
    "rounded_near_sinusoid": "Rounded near-sinusoidal surface",
}
TARGETS = ("offset", "fixed")


def decode(parameters, target, settings):
    corner_pos, corner_neg, ratio, phase, amplitude, azimuth, elevation, kappa = parameters[:8]
    surface = Surface(amplitude * rounded_wave(corner_pos, corner_neg, ratio, phase, settings["vertices"]))
    intensity, minimum = (parameters[8], parameters[9]) if target == "offset" else (1.0, None)
    return surface, light_direction(azimuth, elevation), float(kappa), float(intensity), minimum


def target_profile(x, minimum, settings, config):
    if minimum is None:
        return triangle_target(x, mean=config["target_mean"], contrast=config["target_contrast"])
    return minimum + settings["lum_amplitude"] * 2 * np.abs((x % 1) - 0.5)


def predict(parameters, target, settings, config, directions, samples_per_segment):
    surface, mu, kappa, intensity, minimum = decode(parameters, target, settings)
    x, y = render(surface, directions, mu, kappa, samples_per_segment=samples_per_segment)
    return surface, x, intensity * y, target_profile(x, minimum, settings, config)


def objective(parameters, target, settings, config, directions):
    surface, _, y, goal = predict(parameters, target, settings, config, directions, settings["samples_per_segment"])
    error = float(np.mean((y - goal) ** 2))
    if target == "offset":
        return error
    heights = surface.heights - surface.heights.mean()
    slopes = np.diff(np.r_[heights, heights[0]]) * len(heights)
    return error + 1000 * float(np.sum(np.maximum(0, np.abs(heights) - config["height_bound"]) ** 2)
                                + np.sum(np.maximum(0, np.abs(slopes) - config["slope_bound"]) ** 2))


def bounds_and_start(case, target, settings, config):
    s, start = settings, settings["initial"]
    bounds = [s["corner_bounds"][case]] * 2 + [s["ratio_bounds"], s["phase_bounds"], s["amplitude_bounds"],
              config["azimuth_bounds"], config["elevation_bounds"], s["kappa_bounds"]]
    initial = [start["corner"]] * 2 + [start["ratio"], start["phase"], start["amplitude"],
               start["azimuth"], start["elevation"], start["kappa"]]
    if target == "offset":
        bounds += [s["intensity_bounds"], s["minimum_bounds"]]
        initial += [start["intensity"], start["minimum"]]
    return [tuple(b) for b in bounds], np.array(initial, dtype=float)


def evaluate(parameters, target, settings, config, count, samples_per_segment):
    surface, _, y, goal = predict(parameters, target, settings, config, sphere_directions(count), samples_per_segment)
    heights = surface.heights - surface.heights.mean()
    return {"directions": count, "samples_per_segment": samples_per_segment, **metrics(y, goal),
            "max_abs_height": float(np.max(np.abs(heights))),
            "max_abs_slope": float(np.max(np.abs(np.diff(np.r_[heights, heights[0]]) * len(heights))))}


def fit_one(case, target, seed, settings, config):
    """Differential evolution then Powell, with the settings of the reference script."""
    directions = sphere_directions(settings["directions"])
    bounds, initial = bounds_and_start(case, target, settings, config)
    fun = lambda p: objective(p, target, settings, config, directions)
    start = time.perf_counter()
    global_result = differential_evolution(fun, bounds, x0=initial, seed=seed, maxiter=settings["maxiter"],
                                           popsize=settings["popsize"], tol=settings["tol"], polish=False)
    local_result = minimize(fun, global_result.x, method="Powell", bounds=bounds,
                            options={"maxfev": settings["powell_maxfev"]})
    refined = local_result.fun < global_result.fun
    p = local_result.x if refined else global_result.x
    names = ["corner_pos", "corner_neg", "wave_ratio", "wave_phase", "wave_amp",
             "azimuth_deg", "elevation_deg", "kappa"] + (["light_intensity", "lum_min"] if target == "offset" else [])
    return {"case": case, "target": target, "seed": seed, "corner_bounds": settings["corner_bounds"][case],
            "parameters": p.tolist(), "named_parameters": dict(zip(names, map(float, p))),
            "objective": float(min(global_result.fun, local_result.fun)),
            "selected_candidate": "final Powell refinement" if refined else "differential evolution",
            "global_optimizer_message": str(global_result.message), "global_evaluations": int(global_result.nfev),
            "coarse_validation": evaluate(p, target, settings, config, 4096, settings["samples_per_segment"]),
            "evaluation_metrics": evaluate(p, target, settings, config, 16384, 15),
            "seconds": time.perf_counter() - start}


def run(config, destination, figures):
    settings = config["rounded"]
    destination.mkdir(parents=True, exist_ok=True)
    result = {"config": config, "status": "in_progress", "runs": []}
    save = lambda: (destination / "rounded_fits.json").write_text(json.dumps(result, indent=2) + "\n")
    for case in CASES:
        for target in TARGETS:
            for seed in settings["seeds"]:
                record = fit_one(case, target, seed, settings, config)
                result["runs"].append(record)
                save()
                print(f"{case} {target:6s} seed={seed:2d} dense RMSE={record['evaluation_metrics']['rmse']:.5f} "
                      f"(coarse check {record['coarse_validation']['rmse']:.5f}) {record['seconds']:.1f}s", flush=True)
    result["selected_fits"] = [min((r for r in result["runs"] if r["case"] == c and r["target"] == t),
                                   key=lambda r: r["objective"]) for t in TARGETS for c in CASES]
    result["status"] = "complete"
    save()
    plot(result, figures)
    return result


def plot(result, figures):
    config, settings = result["config"], result["config"]["rounded"]
    figures.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(4, 2, figsize=(12, 12.5))
    for row, r in enumerate(result["selected_fits"]):
        surface, x, y, goal = predict(r["parameters"], r["target"], settings, config, sphere_directions(16384), 15)
        heights = surface.heights - surface.heights.mean()
        vertices = np.arange(len(heights) + 1) / len(heights)
        low, high = r["corner_bounds"]
        axes[row, 0].plot(vertices, np.r_[heights, heights[0]], "-", color="#184b6b")
        axes[row, 0].set(title=f"{DISPLAY_NAMES[r['case']]} · corners {low:g}–{high:g} · {r['target']} target · seed {r['seed']}",
                         xlabel="X / period", ylabel="Height / period", xlim=(0, 1), ylim=(-0.15, 0.15))
        axes[row, 1].plot(x, goal, color="#172b45", lw=2, label="Target")
        axes[row, 1].plot(x, y, color="#0b8b91", lw=1.6, label="Fitted render")
        axes[row, 1].set(title=f"Dense-grid RMSE = {r['evaluation_metrics']['rmse']:.4f}", xlabel="X / period",
                         ylabel="Relative linear luminance", xlim=(0, 1))
        axes[row, 1].grid(alpha=0.15)
        if row == 0:
            axes[row, 1].legend(fontsize=9)
    fig.suptitle("Rounded-wave surface fits", fontsize=16, fontweight="bold", y=0.985)
    fig.text(0.5, 0.958, "Best of four seeds per case · 16,384 light directions · 15 samples per segment",
             ha="center", fontsize=10, color="#52616b")
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.06, top=0.91, hspace=0.42, wspace=0.24)
    fig.savefig(figures / "7_rounded_fits.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "data")
    parser.add_argument("--figures", type=Path, default=ROOT / "results" / "figures")
    args = parser.parse_args()
    run(json.loads(args.config.read_text()), args.output, args.figures)
