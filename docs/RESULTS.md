# Simulation results

Numbers on this page come from `results/data/analysis.json`. These are deterministic simulations using the provisional target, not measurements from participants.

## Main result

A fitted bounded periodic surface and vMF light field approximate the target within this model. The N=16 free-surface candidate has dense-grid RMSE **0.04155**, versus **0.34640** for the flat control. An additional N=32 fit reduces RMSE to **0.02110**. Target mean luminance is one; those errors are approximately 4.16% and 2.11% of the target mean. They are not mean percentage errors or observer accuracy scores.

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

The 3D view exaggerates the Z axis; its grayscale is illustrative rather than a calibrated display stimulus.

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

## Rounded square-wave model

Numbers in this section come from `results/data/rounded_fits.json`. The model and settings are described in [METHODS.md](METHODS.md). fitD uses corner values 2 to 20; fitB lowers the corner bound to 0.5. The best of four seeds is shown, scored at 16,384 directions and 15 samples per segment.

| Case | Target | Seed | Dense RMSE | MAE | R-squared | Corners (pos, neg) | Amplitude |
|---|---|---:|---:|---:|---:|---|---:|
| fitD | Offset | 47 | 0.04667 | 0.03586 | 0.9739 | 2.000, 2.017 | 0.139 |
| fitB | Offset | 47 | 0.01835 | 0.01521 | 0.9960 | 1.262, 1.217 | 0.051 |
| fitD | Fixed | 7 | 0.06885 | 0.05512 | 0.9605 | 2.000, 2.000 | 0.095 |
| fitB | Fixed | 29 | 0.02316 | 0.01951 | 0.9955 | 1.266, 1.295 | 0.054 |

![Rounded square-wave fits](../results/figures/7_rounded_fits.png)

**Reproducing the reference plots.** Seed 7 with the offset target is the reference script's own run. Scored as that script scores it (4,096 directions, 300 luminance points), it gives 0.04698 for fitD and 0.02103 for fitB. The reference fitD and fitB plots report 0.0466 and 0.0203. The fitB corner bound is not recorded with its plot; 0.5 is the value that reproduces it, with target minimum 0.0646 and amplitude 0.0695.

**The corner bound decides the shape.** In both fitD cases the corner value sits at its lower bound of 2. With the bound lowered, every run settles between 1.22 and 1.30, a near-sine shape, and the error falls by a factor of 2.5 to 3. Under the rounded model, the fitted surface is a shallow near-sine corrugation unless square-ish corners are imposed; imposing them costs accuracy.

**Comparing with the other families.** Only the fixed-target rows are comparable with the table above. fitB with the fixed target (0.02316) is close to the N=32 free surface (0.02110) and well below the N=16 free surface (0.04155). Part of that gap is resolution: the rounded surfaces have 100 vertices, while 16 straight segments cannot follow a curve more closely than their staircase allows.

![All models against the fixed target](../results/figures/8_fixed_target_comparison.png)

Figure 8 (`src/compare.py`, saved results only) places all seven fixed-target fits side by side. The surfaces with the lowest errors (free N=32 at 0.02110 and fitB at 0.02316) are both smooth, shallow corrugations; the two square-ish shapes (square-like at 0.14801 and fitD at 0.06885) are the worst non-flat fits. The vertex counts differ (16, 32, and 100), so the bar heights mix shape and resolution.

**Identifiability.** With the offset target, the fitted minimum and light intensity trade off against each other. Across fitB seeds the fitted minimum ranged from 0.06 to 0.39 with errors between 0.0184 and 0.0211, so the minimum is weakly determined by the profile.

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
- `tests/test_project.py`: physical/numerical checks and regression tests, including synthetic kappa recovery and equivalence with the unchanged reference script in `tests/fixtures/`.
