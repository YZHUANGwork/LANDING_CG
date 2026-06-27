"""
burning_simulation.py
----------------------
Physics only: a reaction-diffusion combustion equation on a regular
grid, solved via solve_ivp (plain diffusion can't do this — it would
just bleed the heat outward and fade; the reaction term is what keeps
it lit and pushes the front outward instead of letting it die).

No plotting here. Call main() to get the raw solve_ivp result.
A plotting script can `import burning_simulation as burn`, call
`sol = burn.main()`, and then use both `sol` and the module-level
arrays below (X, Y, NROW, NCOL, T_MAX, ...) to build the scene —
burning_simulation.py never touches matplotlib.

PDE: ∂u/∂t = α∇²u + k·u²·(1-u)·(u > u_ign)
  α∇²u                 diffusion: heat spreads outward to unburned fuel
  k·u²·(1-u)·(u>u_ign) combustion: ignited fuel keeps generating heat,
                        which is what makes the front expand instead of
                        just diffusing away
u is a normalized burn state in [0, 1], not degrees — it's what drives
the color, from dry-field through ember-red to white-hot.
"""
import numpy as np
from scipy.integrate import solve_ivp
import astropy.units as u

# dimension:
length_UNIT = u.m
time_UNIT   = u.s

# ── PHYSICAL DOMAIN ──────────────────────────────────────────────────────────
DOMAIN_W = (7.0 * length_UNIT).value   # x-extent, metres
DOMAIN_H = (4.0 * length_UNIT).value   # y-extent, metres
NCOL = 70                              # grid columns across DOMAIN_W
NROW = 40                              # grid rows across DOMAIN_H

x = np.linspace(0, DOMAIN_W, NCOL)
y = np.linspace(0, DOMAIN_H, NROW)
X, Y = np.meshgrid(x, y)               # physical (x, y) of every grid cell
dx = x[1] - x[0]

# front speed ~ sqrt(2*alpha*k) — bigger alpha (diffusion) and k (reaction)
# both push the front speed up
alpha  = 0.15    # diffusivity — how fast heat spreads to unburned fuel
k      = 2.0     # reaction rate — how fast ignited fuel burns
u_ign  = 0.15    # ignition threshold

# ── INITIAL CONDITION: one ignition point, mid-right-bottom ──────────────────
# row index 0 = bottom of the screen, row NROW-1 = top; col index 0 = left,
# NCOL-1 = right (matches the world_metres_to_hex_index / make_hex_scene
# convention used by the plotting side)
u0 = np.zeros((NROW, NCOL))
r0, c0 = 8, 36     # ~20% up from the bottom, ~80% across to the right
patch_r = 5
u0[max(0, r0 - patch_r):r0 + patch_r + 1, max(0, c0 - patch_r):c0 + patch_r + 1] = 1.0
y0 = u0.ravel()

T_MAX = 25.0
times = np.linspace(0, T_MAX, 100)


# ── REACTION-DIFFUSION (COMBUSTION) EQUATION ──────────────────────────────────
def rhs(t, yv):
    field = yv.reshape(NROW, NCOL)
    lap = np.zeros_like(field)
    lap[1:-1, 1:-1] = (
        field[2:, 1:-1] + field[:-2, 1:-1] + field[1:-1, 2:] + field[1:-1, :-2]
        - 4 * field[1:-1, 1:-1]
    ) / dx**2
    # zero-flux (Neumann) boundaries
    lap[0, 1:-1]  = (field[1, 1:-1]  - field[0, 1:-1])  / dx**2
    lap[-1, 1:-1] = (field[-2, 1:-1] - field[-1, 1:-1]) / dx**2
    lap[1:-1, 0]  = (field[1:-1, 1]  - field[1:-1, 0])  / dx**2
    lap[1:-1, -1] = (field[1:-1, -2] - field[1:-1, -1]) / dx**2

    reaction = k * field**2 * (1 - field) * (field > u_ign)
    return (alpha * lap + reaction).ravel()


# ── SOLVE ──────────────────────────────────────────────────────────────────────
def main():
    """Solve the combustion PDE and return the raw solve_ivp result (sol)."""
    print("Solving combustion equation ...")
    sol = solve_ivp(rhs, (times[0], times[-1]), y0, t_eval=times, method="BDF")
    print(f"Done — {sol.t.shape[0]} frames")
    return sol


if __name__ == "__main__":
    main()