# Simulation results

Numbers on this page come from `results/data/analysis.json`. These are deterministic simulations using the provisional target, not measurements from participants.

## Main result

A fitted bounded periodic surface and vMF light field approximate the target within this model. The N=16 free-surface candidate has dense-grid RMSE **0.04155**, versus **0.34640** for the flat control. An additional N=32 fit reduces RMSE to **0.02110**, the lowest score in the common fixed-target comparison. Target mean luminance is one; those errors are approximately 4.16% and 2.11% of the target mean. They are not mean percentage errors or observer accuracy scores.

| Model | N | Dense RMSE | MAE | R-squared |
|---|---:|---:|---:|---:|
| Flat control | 16 | 0.34640 | 0.30000 | -0.0000 |
| Sinusoid | 16 | 0.05928 | 0.04822 | 0.9707 |
| Square-like | 16 | 0.14801 | 0.11537 | 0.8174 |
| Free surface | 16 | 0.04155 | 0.03588 | 0.9856 |
| Free surface: resolution check | 32 | 0.02110 | 0.01813 | 0.9963 |

Primary comparisons use 16,384 directions and 15 sample points per segment. The N=32 case is an additional one-seed sensitivity run; it does not have the same three-seed search and fine-refinement protocol as the primary N=16 comparison. R-squared is descriptive profile matching, not an inferential test.

![Fitted geometries and luminance](../results/figures/4_model_comparison.png)

![N=32 geometry and luminance](../results/figures/5_best_fit_N32.png)

Figure 5 shows the fitted cross-section repeated over three periods. The surface is constant along Y, so this view focuses on its varying X-Z profile.

## What the fitted surface tells us

The free fit is a shallow corrugation; its geometry is not constrained to look like a rectangular square wave. Its maximum absolute reference height is 0.03365 periods and maximum absolute slope is 0.24840. It satisfies the height and slope bounds. The fitted reference light has azimuth 140.70 degrees, elevation 14.56 degrees, and kappa 21.628.

This establishes a candidate image match for a bounded height field. It does not demonstrate that the particular square-like surface an observer reports seeing has been recovered. Shape/light parameters are nonunique, and the Y-invariant geometry makes mirror directions equivalent in the exact integral.

## Numerical resolution matters

For the same selected N=16 parameters, midpoint-only evaluation gives RMSE 0.00215. Evaluating the entire segments with 15 samples gives 0.04155; 31 samples gives 0.04162. A midpoint-only error would therefore materially overstate the fit quality.

At fixed 15 samples per segment, raising the direction count from 16,384 to 32,768 changes RMSE from 0.04155 to 0.04154. This light-sampling change is small relative to the total residual for this candidate. Geometry resolution remains influential: N=8, 16, and 32 do not represent the same set of surfaces.

| Change from reference | Dense RMSE |
|---|---:|
| N8 | 0.08322 |
| N32 | 0.02110 |
| no_smoothness | 0.04158 |
| stronger_smoothness | 0.04156 |
| kappa60 | 0.04154 |

![Sensitivity and convergence](../results/figures/6_sensitivity.png)

The sensitivity cases are warm-started, one-seed diagnostics. They do not exhaust the larger parameter spaces. The kappa60 case raises the permitted upper bound on kappa to 60; the fitted kappa itself is saved in the JSON.

## Rounded Lambertian surface analysis

Dr. Tadamasa Sawada suggested adding this analysis to the project. The rounded surface was implemented with the shared renderer and compared under two shape constraints. The best of four seeds is reported for each target; errors are evaluated at 16,384 light directions and 15 samples per segment.

| Surface constraint | Target | Seed | Dense RMSE | MAE | R-squared | Corners (positive, negative) | Amplitude |
|---|---|---:|---:|---:|---:|---|---:|
| Rounded square-like surface (corners 2–20) | Offset | 47 | 0.04667 | 0.03586 | 0.9739 | 2.000, 2.017 | 0.139 |
| Rounded near-sinusoidal surface (corners 0.5–20) | Offset | 47 | 0.01835 | 0.01521 | 0.9960 | 1.262, 1.217 | 0.051 |
| Rounded square-like surface (corners 2–20) | Fixed | 7 | 0.06885 | 0.05512 | 0.9605 | 2.000, 2.000 | 0.095 |
| Rounded near-sinusoidal surface (corners 0.5–20) | Fixed | 29 | 0.02316 | 0.01951 | 0.9955 | 1.266, 1.295 | 0.054 |

![Rounded surface fits](../results/figures/7_rounded_fits.png)

The lower bound on the corner parameter controls how square-like a surface may be. In both square-like fits the corner parameter reaches its lower bound of 2. When the bound is lowered to 0.5, the optimized corners settle around 1.2–1.3, yielding a near-sinusoidal surface and lower error. On the fixed target, the near-sinusoidal fit (0.02316) is close to the N=32 free-surface candidate (0.02110) and below the N=16 free-surface candidate (0.04155). These comparisons use the same target, though the smooth rounded models have 100 vertices versus 16 or 32 in the other families.

Figures 9 and 10 are generated from the saved seed-7 offset-target fits using the project renderer. They show the rounded square-like and rounded near-sinusoidal surfaces, respectively. The offset target fits its minimum and a light intensity, and has a peak-to-trough range of one; it differs from the common fixed target (mean one, contrast 0.6). Therefore its RMSE should not be ranked against the fixed-target N=32 score. The fixed-target comparison still gives the N=32 candidate the lowest reported error.

![Rounded square-like surface fitted to the offset target](../results/figures/9_rounded_square_like_surface.png)

![Rounded near-sinusoidal surface fitted to the offset target](../results/figures/10_rounded_near_sinusoidal_surface.png)

With the offset target, fitted minimum and light intensity trade off. Across near-sinusoidal seeds, the fitted minimum ranged from 0.06 to 0.39 with errors between 0.0184 and 0.0211, so the minimum is weakly determined by the luminance profile.

![All models against the fixed target](../results/figures/8_fixed_target_comparison.png)

Figure 8 places all seven fixed-target fits together using saved results. The N=32 free-surface candidate (0.02110) and rounded near-sinusoidal surface (0.02316) have the lowest errors. The flat control and square-like models fit less closely. Because model families use different vertex counts, this bar comparison reflects both geometry flexibility and resolution.

## Search status

All three reference free-surface differential-evolution searches hit their iteration cap; the final selected local Powell refinements terminated successfully. A local stopping message is not a proof of global optimality. The three free runs share a fixed-shape initialization. Differences across seeds reflect search variability, not biological uncertainty or confidence intervals.

## Limitations

**Target.** The baseline is an ideal triangle-wave luminance profile with mean one, Michelson contrast 0.6, and period one. No brightness gain or offset is fitted. Harmonic approximations and measured luminance profiles would provide additional target conditions.

**Shape and illumination.** The surface is an opaque periodic height field, extruded along Y and viewed orthographically. The free surface is not constrained to a rectangular cross-section, so a low luminance residual does not establish a match to a particular perceived shape. Illumination is a single full-sphere von Mises-Fisher radiance distribution with fixed total angular radiance. Interreflection, specular reflection, overhangs, display calibration, and any perceptual response model are outside the current model.

**Numerics.** Global free-surface searches reached their iteration budgets and share a fixed-shape initialization. Whole-profile errors must include multiple positions within each segment. The N=32 result is a single additional search rather than a three-seed comparison.

**Interpretation.** The results establish candidate physical image matches under the stated assumptions. Shape and illumination are not uniquely identifiable from one profile. Error metrics describe deterministic luminance matching, not observer performance or a psychological mechanism. No human-participant data are included.

## Future work

Alternative target profiles, other admissible shape classes, multiple illumination lobes, interreflection, higher geometry resolution with more search initializations, stricter error tolerances, and a separate perceptual study of whether the rendered surfaces correspond to the reported percept.

## Where the evidence is

- `results/data/fits.json`: all 12 reference searches, parameters, settings, timings, and solver messages.
- `results/data/analysis.json`: refined candidates, dense evaluations, all seed reevaluations, sensitivity cases (including all N=32 heights and lighting), convergence values, and the software versions used.
- `results/data/rounded_fits.json`: all 16 rounded-model searches (two cases, two targets, four seeds), with both scorings and the selected fits.
- `results/data/rounded_surface_fit_renders.json`: settings and metrics for figures 9–10, rendered from saved rounded-surface fits.
- `tests/test_project.py`: physical/numerical checks and regression tests, including synthetic kappa recovery and equivalence with the unchanged reference script in `tests/fixtures/`.
