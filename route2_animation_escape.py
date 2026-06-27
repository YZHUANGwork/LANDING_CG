"""
LOOP_animation.py
------------------
Animation of cosmic-ray particle trajectories on a hex canvas.

Physics from TRAJECTRY_pcle_sim.py (no plotting there).
Each trajectory is projected as (r, phi) onto the hex grid:
  - center hex  = injection point r0, anchored on the ground row
  - r           = radial distance from Earth in R_Earth units -> rows above center
  - phi         = azimuthal angle from injection point       -> cols left/right of center

One hex = 1 R_Earth.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.animation as animation
import astropy.units as u
import os
import sys
import cg_plot_fn as cg

import TRAJECTRY_pcle_sim as pcle



# ── RUN PHYSICS ───────────────────────────────────────────────────────────────
sols, labels, indices = pcle.main()
R_EARTH = pcle.R_EARTH   # km
# ── DATA CLEANING — escaped only, xyz in R_Earth units, r <= 30 ──────────────
traj_xyz = []
for sol, label in zip(sols, labels):
    if label != 'escaped':
        continue
    x = sol.y[0] / R_EARTH
    y = sol.y[1] / R_EARTH
    z = sol.y[2] / R_EARTH
    r = np.sqrt(x**2 + y**2 + z**2)
    mask = r <= 30.0
    traj_xyz.append(np.array([x[mask], y[mask], z[mask]]))
    
    

 
# ── CANVAS ────────────────────────────────────────────────────────────────────
IMG_W, IMG_H, HEX_R = 1280, 720, 22
DPI         = 100
z_order_max = 5
GROUND_ROW  = int(IMG_H / (HEX_R * 1.5)) - 2   # near bottom of canvas
 
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc, detail_info = cg.make_hex_scene(
    IMG_W=IMG_W, IMG_H=IMG_H, HEX_R=HEX_R, DPI=DPI, hex_index=False, z_order_max=z_order_max)
 
rc_to_idx = {rc: i for i, rc in enumerate(hex_rc_arr)}
 
# ── CENTER HEX = injection point ──────────────────────────────────────────────
n_cols    = int(IMG_W / (detail_info[3])) + 3
center_rc = (GROUND_ROW, 17)
 
# ── TRAJECTORY -> HEX MAPPING ─────────────────────────────────────────────────
# compute s = r*cos(phi) and r for all cleaned trajectories
traj_s = []
traj_r_1d = []
for xyz in traj_xyz:
    x, y, z = xyz
    r   = np.sqrt(x**2 + y**2 + z**2)
    phi = np.arctan2(y, x) % (2 * np.pi)
    
    traj_s.append(r * np.cos(phi))
    traj_r_1d.append(r) #PLOT AS R AND S, 

# global range from cleaned data
all_s = np.concatenate(traj_s)
all_r = np.concatenate(traj_r_1d)
 
traj_hexes = [
    cg.world_metres_to_hex_index(
        np.concatenate([all_s, s]),
        np.concatenate([all_r, r]),
        detail_info
    )[len(all_s):]
    for s, r in zip(traj_s, traj_r_1d)
]
 
# shift cols so each trajectory starts at center_rc col
traj_hexes = [
    [(row, col + (center_rc[1] - hexes[0][1])) for row, col in hexes]
    for hexes in traj_hexes
]
 
# filter out hex coords outside the canvas
traj_hexes = [
    [rc for rc in hexes if rc in rc_to_idx]
    for hexes in traj_hexes
]
traj_hexes = [hexes for hexes in traj_hexes if len(hexes) > 0]


# ── COLORS ────────────────────────────────────────────────────────────────────

sigma_color  =0.03
BKGD_COLOR = '#360202' 
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color*3)  




 
# ── ANIMATION ─────────────────────────────────────────────────────────────────
n_traj         = len(traj_hexes)
frames_per_traj = max(len(h) for h in traj_hexes)
n_snapshots    = n_traj * frames_per_traj
particle_colors = np.array([cg.select_normal_color([True], cg.hex_to_rgb("#ffbf00"), np.ones(3)*sigma_color*3)[0] for _ in range(n_traj)])
 
def update(frame):
    colors  = hex_colors.copy()
    traj_i  = frame // frames_per_traj
    local_f = frame %  frames_per_traj
 
    if traj_i < n_traj and local_f < len(traj_hexes[traj_i]):
        #f  = min(local_f, len(traj_hexes[traj_i]) - 1)
        rc = traj_hexes[traj_i][local_f]
        if rc in rc_to_idx:
            colors[rc_to_idx[rc]] = particle_colors[traj_i]
 
    pc.set_facecolor(colors)
    return [pc]
total_seconds = 10.0
FPS           = n_snapshots / total_seconds
time_gap      = 1000.0 / FPS   # ms
 
ani = animation.FuncAnimation(fig, update, frames=n_snapshots,
                               interval=time_gap, blit=False)
 
# ── SAVE ──────────────────────────────────────────────────────────────────────
OUTPUT_FOLDER = 'CG'
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
OUTPUT_FILE   = os.path.join(OUTPUT_FOLDER, 'route2_animation_escape.webm')

print(f"Encoding {OUTPUT_FILE} ...")
writer = animation.FFMpegWriter(
    fps=FPS, codec='libvpx-vp9',
    extra_args=['-b:v', '0', '-crf', '33', '-deadline', 'good', '-cpu-used', '2'],
)
ani.save(OUTPUT_FILE, writer=writer, dpi=DPI)
print(f"Saved → {OUTPUT_FILE}")