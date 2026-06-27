"""
pcle_simulation.py
-------------------
Physics only: N cosmic-ray charged-particle trajectories under the
relativistic Lorentz force in Earth's geomagnetic field (IGRF/WMM),
solved via solve_ivp — one call per particle.

No plotting here.  Call main() to get the list of solve_ivp results.
A plotting script can `import pcle_simulation as pcle`, call
`sols, labels = pcle.main()`, and iterate over sols alongside the
module-level arrays (r0, v0s, NORMs, betas, gammas) to build the scene.

External dependency:
    from IAGA_src import sha_lib as sha   (spherical-harmonic evaluator)
    external_data/igrf13coeffs.txt        (IGRF-13 coefficient file)
    DOWNLOAD FROM https://github.com/IAGA-VMOD/IGRF13eval
Coordinate conventions
    Positions :  Cartesian geocentric  [km]
    Velocities:  Cartesian geocentric  [km s⁻¹]
    B field   :  Cartesian geocentric  [T]
    time      :  seconds               [s]
"""

import numpy as np
import os
import pandas as pd
import time
import sys
import astropy.units as u
import astropy.constants as const

from scipy.integrate import solve_ivp

SIM_DIR = '../git2026_trajectory_sim'
sys.path.insert(0, SIM_DIR)

from IAGA_src import sha_lib as sha

rng = np.random.default_rng(42)

# ── UNITS ─────────────────────────────────────────────────────────────────────
length_UNIT = u.km
time_UNIT   = u.s
vel_UNIT    = length_UNIT / time_UNIT    # km s⁻¹
charge_UNIT = u.C
mass_UNIT   = u.GeV / const.c**2
B_UNIT      = u.T
energy_UNIT = u.GeV

# ── IGRF-13 COEFFICIENTS ──────────────────────────────────────────────────────
IGRF13_FILE = os.path.join(SIM_DIR, 'external_data', 'igrf13coeffs.txt')
IGRF13      = pd.read_csv(IGRF13_FILE, delim_whitespace=True, header=3)

YEAR    = 2020.0
NMAX    = 13
para_gh = np.append(0., IGRF13[str(YEAR)])

# ── EARTH GEOMETRY ────────────────────────────────────────────────────────────
R_EARTH = 6371.2          # km
HEIGHT  = 380.0           # km
R_INJ   = R_EARTH + HEIGHT  # km

# ── PARTICLE PARAMETERS ───────────────────────────────────────────────────────
Z       = 1
MASS_CR = (const.m_p * const.c**2).to(u.GeV).value   # GeV



# ── GEOMAGNETIC FIELD ─────────────────────────────────────────────────────────
def spherical_to_cartesian_rotation_matrix(theta_rad, phi_rad):
    """
    3×3 rotation matrix R such that B_cartesian = R @ [B_r, B_theta, B_phi].
    theta = colatitude [rad], phi = east longitude [rad].
    """
    st, ct = np.sin(theta_rad), np.cos(theta_rad)
    sp, cp = np.sin(phi_rad),   np.cos(phi_rad)
    return np.array([
        [ st * cp,  ct * cp, -sp],
        [ st * sp,  ct * sp,  cp],
        [ ct,      -st,        0.],
    ])


# ── ENSEMBLE ──────────────────────────────────────────────────────────────────
N = 30

# single shared injection point — Cartesian [km]
lon = np.deg2rad(30)#rng.uniform(0, 2 * np.pi)
lat = np.deg2rad(70)#np.arcsin(rng.uniform(-1, 1))

# rotation matrix at r0
theta0 = np.pi/2 - lat
phi0   = lon % (2*np.pi)
rotation_matrix = spherical_to_cartesian_rotation_matrix(theta0, phi0)  # (3,3)

r0 = rotation_matrix @ np.array([R_INJ, 0., 0.])  # (3,) [km]

# N random velocities — isotropic directions, random beta
betas   = rng.uniform(0.4, 0.99, N)
gammas  = 1.0 / np.sqrt(1.0 - betas**2)
speeds  = betas * const.c.to(u.km / u.s).value        # (N,) [km s⁻¹]
# spherical components: v_r > 0 (outward), v_theta and v_phi random
#v_sph       = rng.standard_normal((N, 3))
#v_sph[:, 0] = np.abs(v_sph[:, 0])                     # enforce v_r > 0
#v_sph[:, 1:] *= 0.1                                    # suppress transverse components

v_phi_arr = np.linspace(-np.pi, np.pi, N, endpoint=False)
v_sph = np.zeros((N, 3))
v_sph[:, 0] = 1.0          # v_r > 0, radially outward
v_sph[:, 2] = v_phi_arr    # spread in phi
v_sph /= np.linalg.norm(v_sph, axis=1, keepdims=True)


v0s = speeds[:, None] * (v_sph @ rotation_matrix.T)   # (N, 3) [km s⁻¹]
# per-particle NORM = q / (γ m)  [s⁻¹]
NORMs = (
    (-const.e.value * u.C * Z / (MASS_CR * u.GeV / const.c**2))
    .decompose()
    .value
    / gammas
)  # (N,)

# ── INTEGRATION PARAMETERS ────────────────────────────────────────────────────
T_MAX  = 30.0
DT     = 0.05
T_SPAN = (0.0, T_MAX)
t_eval = np.arange(0.0, T_MAX, DT)


def get_B_cartesian(position):
    x, y, z = position
    r   = np.sqrt(x*x + y*y + z*z)
    lat = np.arctan2(z, np.sqrt(x*x + y*y))   # geographic latitude [rad]
    lon = np.arctan2(y, x)                     # east longitude [rad]

    theta_rad = np.pi/2 - lat
    phi_rad   = lon % (2*np.pi)
    theta     = np.rad2deg(theta_rad)
    phi       = np.rad2deg(phi_rad)

    bx, by, bz = ((sha.shm_calculator(para_gh, NMAX, r, theta, phi, 'Geocentric')
                   ) * u.nT).to(u.T).value   # North, East, Down [T]

    # spherical components
    br, btheta, bphi = -bz, -bx, by

    B_cartesian = spherical_to_cartesian_rotation_matrix(theta_rad, phi_rad) @ np.array([br, btheta, bphi])
    return B_cartesian   # [T]


# ── EQUATIONS OF MOTION ───────────────────────────────────────────────────────
def eom(t, X, NORM):
    """
    Relativistic Lorentz EOM:  dv/dt = NORM * (v × B)
    X = [x, y, z, vx, vy, vz]  [km, km s⁻¹]
    """
    B_xyz = get_B_cartesian(X[:3])
    drdt  = X[3:]
    dvdt  = NORM * np.cross(X[3:], B_xyz)
    return np.hstack((drdt, dvdt))


# ── TERMINATION EVENTS ────────────────────────────────────────────────────────
def hit_the_earth(t, X, NORM):
    return np.linalg.norm(X[:3]) - R_EARTH

hit_the_earth.terminal  = True
hit_the_earth.direction = -1


def escaped(t, X, NORM):
    return np.linalg.norm(X[:3]) - 500.0 * R_EARTH

escaped.terminal  = True
escaped.direction = +1


# ── SOLVE ─────────────────────────────────────────────────────────────────────
def main():
    """
    Integrate Lorentz EOM for N particles from the same r0 with random v0s.
    Returns sols, labels, indices of kept particles.
    """
    print(f"Solving Lorentz EOM for {N} particles ...")
    print(f"  Z={Z},  M={MASS_CR:.4f} GeV")
    print(f"  r0={r0} [km]")
    print(f"  T_MAX={T_MAX} s,  DT={DT} s  →  {len(t_eval)} frames each")
 
    sols    = []
    labels  = []
    indices = []
    t0      = time.perf_counter()
 
    for i, (v0, NORM) in enumerate(zip(v0s, NORMs)):
        X_init = np.hstack((r0, v0))
 
        # first solve — only hit_the_earth event
        sol2 = solve_ivp(
            eom,
            t_span=T_SPAN,
            y0=X_init,
            method='RK45',
            t_eval=t_eval,
            events=[hit_the_earth],
            args=(NORM,),
            rtol=1e-6,
            atol=1e-8,
        )
 
        final_dist = np.sqrt(sol2.y[0,-1]**2 + sol2.y[1,-1]**2 + sol2.y[2,-1]**2) / R_EARTH
 
        if sol2.status == 0:
            if final_dist > 30:
                # second solve — only escaped event
                sol3 = solve_ivp(
                    eom,
                    t_span=T_SPAN,
                    y0=X_init,
                    method='RK45',
                    t_eval=t_eval,
                    events=[escaped],
                    args=(NORM,),
                    rtol=1e-6,
                    atol=1e-8,
                )
                total_dist = np.sqrt(sol3.y[0,-1]**2 + sol3.y[1,-1]**2 + sol3.y[2,-1]**2) / R_EARTH
                label = 'escaped' if total_dist < 500 else 'trapped_long_dist'
                sols.append(sol3)
            else:
                label = 'trapped'
                sols.append(sol2)
            labels.append(label)
            indices.append(i)
            print(f"  [{i+1:2d}/{N}]  beta={betas[i]:.3f}  gamma={gammas[i]:.2f}"
                  f"  final_dist={final_dist:.1f} R_E  → {label}")
        else:
            print(f"  [{i+1:2d}/{N}]  beta={betas[i]:.3f}  gamma={gammas[i]:.2f}  → hit_earth (discarded)")
 
    print(f"Done — {time.perf_counter()-t0:.1f}s wall-clock")
    return sols, labels, indices

if __name__ == "__main__":
    main()