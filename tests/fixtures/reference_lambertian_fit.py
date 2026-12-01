"""Minimal free-shape Lambertian inverse rendering demo.

Adapted from https://github.com/levongevorgian/Square-Wave-Illusion
Starts from a FLAT periodic surface; no fixed-shape models or warm starts.

Install: pip install numpy scipy matplotlib
Run:     python free_lambertian_fit.py
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import differential_evolution, minimize

# ---- Settings -----------------------------------------------------------
num_surface_params = 5

CORNER_BOUNDS = (2.0,20)
WAVE_RATIO_BOUNDS = (0.45,0.55)
WAVE_PHASE_BOUNDS = (-0.1,+0.1)
WAVE_AMP_BOUNDS  = (0.05,0.5)

LIGHT_AZIMUTH_BOUNDS = (0,180)
LIGHT_ELEVATION_BOUNDS = (5,85)
LIGHT_KAPPA_BOUNDS = (0,40)
LIGHT_INTENSITY_BOUNDS = (0.2,3)
MINIMUM_BOUNDS = (0.0, 1.0)

init_corner =3
init_ratio = 0.5
init_phase = 0
init_amp = 0.1

init_azimuth = 45
init_elevation = np.mean(LIGHT_ELEVATION_BOUNDS)
init_kappa = 10
init_intensity = 1
init_min = np.mean(MINIMUM_BOUNDS)


#N = 16                    # Number of free surface segments per period
M = 512                   # Light samples for fitting
MAXITER = 175             # Differential-evolution generations
SEED = 7
SMOOTHNESS = 1e-5
HEIGHT_LIMIT = 0.25
SLOPE_LIMIT = 6.0
LUM_AMPLITUDE = 1.0     # Exactly max(target) - min(target)



def Surface_RectWaveRounded(corner_pos=2, corner_neg=2, wave_ratio=0.5, wave_phase=0, num_xs=100):
    xs = np.arange(num_xs) / num_xs
    xs_shifted = (xs + wave_phase) % 1
    temp_ys = np.where(
        xs_shifted < wave_ratio,
        np.sin(np.pi * xs_shifted / wave_ratio),
        -np.sin(np.pi * (xs_shifted - wave_ratio) / (1 - wave_ratio))
    )
    corner = np.where(xs_shifted < wave_ratio, corner_pos, corner_neg)
    ys = np.sign(temp_ys) * (1 - (1 - np.abs(temp_ys))**corner)
    return xs, ys

def Analyze_Surface_Geometry(surface_xs, surface_zs):
    dxs = np.diff(np.r_[surface_xs, surface_xs[0] + 1])
    dzs = np.roll(surface_zs, -1) - surface_zs
    slopes = dzs / dxs
    return dxs, dzs, slopes

def Fibonacci_Sphere_Points(num_points):
    """Approximately equal-solid-angle segments on a Fibonacci sphere."""
    i = np.arange(num_points)
    z = 1 - 2 * (i + 0.5) / num_points
    angle = i * np.pi * (3 - np.sqrt(5))
    r = np.sqrt(1 - z**2)
    return np.column_stack((r * np.cos(angle), r * np.sin(angle), z))

def Unit_Sphere_XYZ(azimuth_deg, elevation_deg):
    # Spherical coordinate system to unit vector
    a, e = np.deg2rad([azimuth_deg, elevation_deg])
    return np.array([np.cos(e) * np.cos(a),
                     np.cos(e) * np.sin(a),
                     np.sin(e)])

def VonMises_Fisher_Distribution(samples, azimuth_deg, elevation_deg, kappa):
    if kappa == 0: # == Uniform distribution
        return np.ones(len(samples))
    mu = Unit_Sphere_XYZ(azimuth_deg, elevation_deg)
    factor = 2 * kappa / -np.expm1(-2 * kappa)
    return factor * np.exp(kappa * (samples @ mu - 1))


def Luminance_Target(lum_xs, lum_min):
    # Triangle wave with peak-to-trough amplitude of 1.
    # Triangle(0)   = lum_min + 1
    # Triangle(1)   = lum_min + 1
    # Triangle(0.5) = lum_min + 0
    return lum_min + LUM_AMPLITUDE * 2 * np.abs((lum_xs % 1) - 0.5)


def Parameter_Decoder(parameters):
    # num_surface_params: Surface parameters
    #  4  Light parameters
    #  1  Luminance parameter
    surface_params = parameters[:num_surface_params]
    light_azimuth_deg, light_elevation_deg, light_kappa, light_intensity, lum_min = parameters[num_surface_params:]
    return surface_params, light_azimuth_deg, light_elevation_deg, light_kappa, light_intensity, lum_min


def NonOcclusion_Range(lum_xs, surface_zs_at_lum_xs, surface_xs, surface_zs):
    diff_zs_matrix = surface_zs[None, :] - surface_zs_at_lum_xs[:, None]

    diff_xs_right_matrix = ( surface_xs[None, :] - lum_xs[:, None] ) % 1
    diff_xs_left_matrix  = (-surface_xs[None, :] + lum_xs[:, None] ) % 1

    def one_side(distance_xs):
        valid = distance_xs > 1e-12
        slopes = np.divide(
            diff_zs_matrix,
            distance_xs,
            out=np.full(distance_xs.shape, -np.inf, dtype=float),
            where=valid
        )
        return np.maximum(0, np.max(slopes, axis=1))

    return one_side(diff_xs_left_matrix), one_side(diff_xs_right_matrix)


def Render(surface_xs, surface_zs, light_samples,
           light_azimuth_deg, light_elevation_deg,
           light_kappa, light_intensity, n_lum=300):

    dxs, dzs, slopes = Analyze_Surface_Geometry( surface_xs, surface_zs )

    lum_xs = (np.arange(n_lum) + 0.5) / n_lum

    # Find the segment containing each luminance sample.
    segment = (
        np.searchsorted(surface_xs, lum_xs, side="right") - 1
    ) % len(surface_xs)

    distance_xs = (lum_xs - surface_xs[segment]) % 1

    # Height and slope at each luminance sample.
    slopes_at_lum_xs = slopes[segment]

    surface_zs_at_lum_xs = (
        surface_zs[segment] + slopes_at_lum_xs * distance_xs
    )

    # Surface normals.
    normals_at_lum_xs = np.column_stack((
        -slopes_at_lum_xs,
        np.zeros_like(slopes_at_lum_xs),
        np.ones_like(slopes_at_lum_xs)
    ))

    normals_at_lum_xs /= np.linalg.norm(
        normals_at_lum_xs, axis=1, keepdims=True )

    # Self-shadowing.
    occlusion_limit_left, occlusion_limit_right = (
        NonOcclusion_Range(
            lum_xs,
            surface_zs_at_lum_xs,
            surface_xs,
            surface_zs) )

    horizon = np.where(
        light_samples[None, :, 0] >= 0,
        occlusion_limit_right[:, None],
        occlusion_limit_left[:, None] )

    visible = ( light_samples[None, :, 2] > horizon * np.abs(light_samples[None, :, 0]) )

    cosine = np.maximum(0, normals_at_lum_xs @ light_samples.T)

    light_distribution = VonMises_Fisher_Distribution(
        light_samples,
        light_azimuth_deg,
        light_elevation_deg,
        light_kappa
    )

    light_distribution *= light_intensity

    lum_vals_rendered = (
        (4 / len(light_samples))
        * ((cosine * visible) @ light_distribution)
    )

    return lum_xs, lum_vals_rendered


def Objective(parameters, light_samples):
    surface_params, light_azimuth_deg, light_elevation_deg, light_kappa, light_intensity, lum_min = Parameter_Decoder(parameters)

    surface_xs, surface_zs = Surface_RectWaveRounded(corner_pos=surface_params[0],
                                                     corner_neg=surface_params[1],
                                                     wave_ratio=surface_params[2],
                                                     wave_phase=surface_params[3])
    surface_zs *= surface_params[4]
    
    lum_xs, lum_vals_rendered = Render(surface_xs, surface_zs, light_samples, light_azimuth_deg, light_elevation_deg, light_kappa, light_intensity)
    lum_vals_target = Luminance_Target(lum_xs, lum_min)

    
    dxs, dzs, slopes = Analyze_Surface_Geometry( surface_xs, surface_zs )

    # Height and slope penalties.
    penalty = 1000 * ( np.sum(np.maximum(0, np.abs(surface_zs)-HEIGHT_LIMIT)**2)
                     + np.sum(np.maximum(0, np.abs(slopes)-SLOPE_LIMIT     )**2) )

    # Smoothness for nonuniform vertex spacing.
    vertex_weights = (dxs + np.roll(dxs, 1)) / 2
    curvatures = ( slopes - np.roll(slopes, 1) ) / vertex_weights

    return float(np.mean( (lum_vals_rendered - lum_vals_target)**2 ))
                # + float(SMOOTHNESS * np.sum(vertex_weights * curvatures**2))
                # + float(penalty)



def main():
    light_samples = Fibonacci_Sphere_Points(M)
    bounds = ([CORNER_BOUNDS, CORNER_BOUNDS,
               WAVE_RATIO_BOUNDS, WAVE_PHASE_BOUNDS, WAVE_AMP_BOUNDS]
              + [LIGHT_AZIMUTH_BOUNDS, LIGHT_ELEVATION_BOUNDS, LIGHT_KAPPA_BOUNDS, LIGHT_INTENSITY_BOUNDS, MINIMUM_BOUNDS])
              #+ [(0, 180), (5, 85), (0, 40), (0.2, 3), MINIMUM_BOUNDS])

    initial = np.r_[[init_corner,init_corner, init_ratio,init_phase,init_amp],
                    [init_azimuth, init_elevation, init_kappa, init_intensity, init_min]]
                    #[45.0, 40.0, 10.0, 1.0, 0.5]]

    print(f"Initial loss: {Objective(initial, light_samples):.6f}")

    result = differential_evolution(
        lambda p: Objective(p, light_samples), bounds, x0=initial,
        seed=SEED, maxiter=MAXITER, popsize=5,
        tol=1e-5, polish=False
    )
    refined = minimize(lambda p: Objective(p, light_samples), result.x,
                       method="Powell", bounds=bounds,
                       options={"maxfev": 2500})
    best = refined.x if refined.fun < result.fun else result.x

    surface_params, light_azimuth_deg, light_elevation_deg, light_kappa, light_intensity, lum_min = Parameter_Decoder(best)
    surface_xs, surface_zs = Surface_RectWaveRounded(corner_pos=surface_params[0],
                                                     corner_neg=surface_params[1],
                                                     wave_ratio=surface_params[2],
                                                     wave_phase=surface_params[3])
    surface_zs *= surface_params[4]

    # Plot on a denser set of directions/samples than was used to fit.
    lum_xs, lum_vals_rendered = Render(surface_xs,surface_zs, Fibonacci_Sphere_Points(4096),
                          light_azimuth_deg, light_elevation_deg, light_kappa, light_intensity)
    target = Luminance_Target(lum_xs, lum_min)
    rmse = np.sqrt(np.mean((lum_vals_rendered - target)**2))
    print(f"Final dense RMSE: {rmse:.5f}")
    print(f"Target: lum_min={lum_min:.4f}, maximum={lum_min + LUM_AMPLITUDE:.4f}, "
          f"amplitude={LUM_AMPLITUDE:.1f}")
    print(f"Lighting: light_azimuth_deg={light_azimuth_deg:.1f}°, light_elevation_deg={light_elevation_deg:.1f}°, "
          f"light_kappa={light_kappa:.2f}, light_intensity={light_intensity:.3f}")
    print(f"Surface: corner_pos={surface_params[0]:.4f}, "
          f"corner_neg={surface_params[1]:.4f}, "
          f"wave_ratio={surface_params[2]:.4f}, "
          f"wave_phase={surface_params[3]:.4f}, "
          f"wave_amp={surface_params[4]:.4f}" )

    fig, axes = plt.subplots(2, 1, figsize=(9, 6), constrained_layout=True)
    axes[0].plot( np.r_[surface_xs, surface_xs[0] + 1],
                  np.r_[surface_zs, surface_zs[0]], "o-" )
    axes[0].axhline(0, color="gray", ls="--", lw=1, label="Initial flat shape")
    axes[0].set(ylabel="Height surface_zs_at_lum_xs(lum_xs)", title="Optimized free surface")
    axes[0].legend()
    axes[1].plot(lum_xs, target, "k--", label="Target triangle wave")
    axes[1].plot(lum_xs, lum_vals_rendered, label="Rendered luminance")
    axes[1].set(xlabel="lum_xs / period", ylabel="Luminance",
                title=f"Dense validation (RMSE = {rmse:.4f})")
    axes[1].legend()
    fig.savefig("free_lambertian_fit.png", dpi=160)
    print("Saved plot: free_lambertian_fit.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
