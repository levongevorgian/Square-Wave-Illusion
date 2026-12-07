# Square-wave illusion: physical simulation

**Design and Analysis of Experiments**

In the square-wave illusion ([Leguire, Blake, and Sloane, 1981](https://doi.org/10.1126/science.212.4499.1172)), a triangle-wave brightness pattern can appear to contain sharp bars. This project tests whether a corrugated matte surface under directional illumination can physically produce that luminance profile.

## Main result

Within the simulated model, a shallow, smooth corrugation reproduces the target closely. The free-surface candidate with 32 vertices has the lowest reported error on the common fixed target (RMSE 0.02110); it is a one-seed resolution search, not a claim of a global optimum. The rounded near-sinusoidal model is close (0.02316). Square-like geometries fit less closely. `config.json` keeps 16 segments as the common baseline for the primary model-family comparison; the 32-segment fit is a one-seed resolution-sensitivity check, so it is reported separately rather than treated as the fully repeated primary fit.

![All model fits against the common fixed target](results/figures/8_fixed_target_comparison.png)


Additionally, an *interactive demonstration* of the project — **"Light Lab"** — can be found in the following link.

https://inspiring-beijinho-3708c0.netlify.app/#watch 


## Full project report

The complete written report, [report.pdf](report.pdf), describes the simulation, optimization methods, results, and limitations of the study.

## Lambertian surface analysis

Dr. Tadamasa Sawada suggested adding a rounded Lambertian surface analysis to the project. We implemented the analysis with the shared renderer and compared two shape constraints: a **rounded square-like surface** (corner values 2–20) and a **rounded near-sinusoidal surface** (corner values 0.5–20). The latter typically settles near corner values 1.2–1.3 and fits the fixed target more closely. Both models are evaluated against a fixed target and an offset target; offset-target errors are not ranked against the main fixed-target results.

The rounded model uses 100 vertices and five shape parameters. Four seeds are searched per model and target, and the best result is retained. The detailed methods, settings, saved scores, and limitations are in [METHODS.md](docs/METHODS.md) and [RESULTS.md](docs/RESULTS.md).

![Rounded-wave surface fits](results/figures/7_rounded_fits.png)

![Rounded square-like surface: offset target](results/figures/9_rounded_square_like_surface.png)

![Rounded near-sinusoidal surface: offset target](results/figures/10_rounded_near_sinusoidal_surface.png)

## Figures

1. `1_target.png` — target triangle-wave luminance.
2. `2_forward_model.png` — preset surface profiles and rendered luminance.
3. `3_shadow_check.png` — visible and shadowed surface samples.
4. `4_model_comparison.png` — four fitted surface families.
5. `5_best_fit_N32.png` — best 32-vertex free-surface profile and luminance.
6. `6_sensitivity.png` — sensitivity to resolution and settings.
7. `7_rounded_fits.png` — rounded surface fits under both target definitions.
8. `8_fixed_target_comparison.png` — all model families compared on the fixed target.
9. `9_rounded_square_like_surface.png` — rounded square-like surface fitted to the offset target.
10. `10_rounded_near_sinusoidal_surface.png` — rounded near-sinusoidal surface fitted to the offset target.

## Project layout

```text
config.json              Target, parameter bounds, and search settings
src/model.py             Geometry, visibility, illumination, and renderer
src/fit.py               Main model-family fitting
src/analyze.py           Refinement, dense scoring, sensitivity, figures 4–6
src/fit_rounded.py       Rounded-surface fitting and figure 7
src/compare.py           Fixed-target model comparison, figure 8
src/render_best_fit.py   Regenerate the 32-vertex result figure
src/render_rounded_fits.py Regenerate rounded-surface figures from saved fits
src/demo.py              Explanatory figures 1–3
run_all.py               Reproduction pipeline
Square_Wave_Illusion_Analysis.ipynb  Walkthrough with saved outputs
results/figures/         Generated figures
results/data/            Fitting and analysis records
```

## Quick start

Use Python 3.10 or newer.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_all.py --quick
```

Install all project and notebook dependencies with `python -m pip install -r requirements.txt`. `--quick` regenerates figures 1–3 and runs the project checks. To reproduce the optimization and analysis figures, run `python run_all.py --full`; this reruns the searches and replaces generated files in `results/`. To regenerate figures 7, 9, and 10 from the saved rounded fits without searching again, run `python src/render_rounded_fits.py`. Open the notebook with `jupyter lab Square_Wave_Illusion_Analysis.ipynb`.

## Reproducibility

Saved results were produced with Python 3.12.2. Package versions are listed in `requirements.txt` and recorded in `results/data/analysis.json`. Fixed seeds and single-thread BLAS make runs repeatable, though final digits can differ across machines. `SHA256SUMS.txt` lists checksums of the project files.
