"""
scene_plot.py
--------------
All plotting/rendering — one combined animation in three phases, back
to back, on a single hex scene:

  phase 1  petals fall and land on the ground       (petal_sol)
  phase 2  a wanderer figure appears, holds a pose   (static, a few frames)
  phase 3  the ground catches fire and burns outward (burn_sol)

petal_simulation.py / burning_simulation.py are physics only — each
exposes main() returning the raw solve_ivp result, nothing is read
from or written to disk in between:

  import TRAJECTRY_petal_sim as petal      # petal.main() -> sol
  import TRAJECTRY_fire_sim as burn     # burn.main()  -> sol

IMPORTANT: cg.make_hex_scene() is called exactly ONCE here. Calling it
twice (once per phase) creates a second fig/pc/hex_colors that shadow
the first, so the figure that the petal-phase frames were drawn into
never gets shown — the animation would only ever render the second
figure. Every phase below reuses the same fig / pc / hex_colors /
hex_rc_arr / detail_info from that single call.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.animation as animation
from matplotlib.colors import Normalize, LinearSegmentedColormap
import astropy.units as u
import os

import cg_plot_fn as cg
import character_plot_fn as char

import TRAJECTRY_petal_sim as petal
import TRAJECTRY_fire_sim as burn

# rng used only for plotting-side randomness (ground/petal colors, which
# adjacent hex a landed petal stains). Independent of the rng inside
# petal_simulation.py, which only drives the physics.
rng = np.random.default_rng(42)


#def build_scene(petal_sol, burn_sol, output_file="last_scene.webm",
#             char_hold_frames=5, total_seconds=80.0):
"""
Stitch petal_sol and burn_sol into one combined animation and save it.

char_hold_frames: how many frames the wanderer's pose phase holds for.
total_seconds:    target wall-clock length used to derive FPS from the
                   total frame count (matches the original 80s figure;
                   pass a different value to retime it).
"""

petal_sol = petal.main()
burn_sol  = burn.main()


GROUND_ROWS = 3
IMG_W, IMG_H, HEX_R = 1280, 720, 22
DPI = 100
z_order_max = 5
sigma_color = 0.03
N       = petal.N
x0      = petal.x0
z0      = petal.z0
t_spawn = petal.t_spawn

# ── RESHAPE + FREEZE PETALS AT GROUND ───────────────────────────────────
n_steps = petal_sol.t.shape[0]
R_vec = petal_sol.y[0:3*N, :].reshape(3, N, -1)   # (3, N, n_steps) m

for i in range(N):
    hit = np.where(R_vec[2, i, :] <= 0)[0]
    if len(hit):
        f0 = hit[0]
        R_vec[:, i, f0:] = R_vec[:, i, f0:f0+1]
        R_vec[2, i, f0:] = 0.0

# ── FIGURE — built exactly ONCE, shared by every phase ──────────────────
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc, detail_info = cg.make_hex_scene(
    IMG_W=IMG_W, IMG_H=IMG_H, HEX_R=HEX_R, DPI=DPI, hex_index=False, z_order_max=z_order_max)

_IMG_W, _IMG_H, _HEX_R, dx_hex_center, dy_hex_center = detail_info
rows = int(_IMG_H / dy_hex_center) + 3
rc_to_idx   = {rc: i for i, rc in enumerate(hex_rc_arr)}
hex_row_arr = np.array([rc[0] for rc in hex_rc_arr])
first_ground_row = rows - 2 - GROUND_ROWS

# ── WORLD -> SCREEN MAPPING (petals) ─────────────────────────────────────
# fixed bounds so z=0 (physical ground) always lands on first_ground_row
x0_span     = x0.max() - x0.min()
tw          = x0_span / 0.7
margin      = (tw - x0_span) / 2
X_WORLD_MIN = x0.min() - margin
X_WORLD_MAX = x0.max() + margin
Z_WORLD_MAX = z0.max() * 0.95
Z_WORLD_MIN = -Z_WORLD_MAX * (GROUND_ROWS * dy_hex_center) / (IMG_H - GROUND_ROWS * dy_hex_center)

def world_to_hex_index(wx, wz):
    sx = (wx - X_WORLD_MIN) / (X_WORLD_MAX - X_WORLD_MIN) * IMG_W
    sy = (1 - (wz - Z_WORLD_MIN) / (Z_WORLD_MAX - Z_WORLD_MIN)) * IMG_H
    hex_row = np.round(sy / dy_hex_center).astype(int)
    HEX_apothem = np.sqrt(3) / 2 * HEX_R
    odd_row_stagger = np.where(hex_row % 2 == 1, HEX_apothem, 0.0)
    hex_col = np.round((sx - odd_row_stagger) / dx_hex_center).astype(int)
    return list(zip(hex_row, hex_col))

# ── INITIAL GROUND COLORS ────────────────────────────────────────────────
ROTTEN_color_range = [[0.62, 0.38, 0.38], [0.72, 0.48, 0.48]]
DUST_color_range   = [[0.68, 0.58, 0.54], [0.78, 0.68, 0.64]]
FRESH_color_range  = [[0.88, 0.55, 0.65], [1, 0.82, 0.85]]

select_ROTTEN_SAKURA = [row == 22 or row == 21 for row, col in hex_rc_arr]
select_DUST_SAKURA   = [row == 21 for row, col in hex_rc_arr]
select_FRESH_SAKURA  = [row == 20 for row, col in hex_rc_arr]

ROTTEN_SAKURA_colors = cg.select_uniform_color(select_ROTTEN_SAKURA, ROTTEN_color_range[0], ROTTEN_color_range[1])
DUST_SAKURA_colors   = cg.select_uniform_color(select_DUST_SAKURA, DUST_color_range[0], DUST_color_range[1])
FRESH_SAKURA_colors  = cg.select_uniform_color(select_FRESH_SAKURA, FRESH_color_range[0], FRESH_color_range[1])

hex_colors[select_ROTTEN_SAKURA] = ROTTEN_SAKURA_colors
hex_colors[select_DUST_SAKURA]   = DUST_SAKURA_colors
hex_colors[select_FRESH_SAKURA]  = FRESH_SAKURA_colors

FALLING_color_range = [[0.90, 0.72, 0.74], [0.98, 0.84, 0.86]]
select_FALL = np.ones(N, dtype=bool)
color_fall  = cg.select_uniform_color(select_FALL, FALLING_color_range[0], FALLING_color_range[1])  # (N,3)

color_land = np.column_stack([
    rng.uniform(0.62, 0.75, N),
    rng.uniform(0.52, 0.65, N),
    rng.uniform(0.48, 0.60, N),
])  # (N, 3)
#color_land = colors_landed

# persistent base layer phases 1–2 mutate frame to frame
#init_colors = hex_colors

# ── WORLD -> HEX MAPPING (ALL FRAMES, ALL PETALS) ────────────────────────
HORIZONTAL_traj = R_vec[0].ravel()
VERTICAL_traj   = R_vec[2].ravel()
hex_coord = world_to_hex_index(HORIZONTAL_traj, VERTICAL_traj)
flat_idx  = np.array([rc_to_idx.get(rc, -1) for rc in hex_coord])
idx_per_frame = flat_idx.reshape(N, n_steps)
Z_arr = R_vec[2].T

# ── PRECOMPUTE GROUND ROW ADJACENCY ──────────────────────────────────────
# pointy-top hex: row r col c -> row r+1 neighbours:
# if r even: (r+1, c-1) and (r+1, c); if r odd: (r+1, c) and (r+1, c+1)
hex_row_below = {}
for (r, c), hi in rc_to_idx.items():
    nb_cols = [c - 1, c] if r % 2 == 0 else [c, c + 1]
    nbs = [rc_to_idx[(r+1, nc)] for nc in nb_cols if (r+1, nc) in rc_to_idx]
    if nbs:
        hex_row_below[hi] = nbs

# ── PHYSICAL COORD -> HEX (burn grid), reusing the SAME detail_info ──────
# no second make_hex_scene call needed — detail_info (image dims, hex
# radius, hex center spacing) is identical for both phases since they
# share one hex scene
grid_hex_rc = cg.world_metres_to_hex_index(burn.X.ravel(), burn.Y.ravel(), detail_info)
hex_to_grid_idx = {}
for flat_i, rc in enumerate(grid_hex_rc):
    hex_to_grid_idx.setdefault(rc, []).append(flat_i)
hex_pos_to_grid_idx = {
    rc_to_idx[rc]: idxs
    for rc, idxs in hex_to_grid_idx.items()
    if rc in rc_to_idx
}
'''
#FIELD_RGB = cg.hex_to_rgb('#390404')   # unburned dry-field color, also
                                        # used for hexes outside the grid
fire_cmap = LinearSegmentedColormap.from_list('fire_field', [
    (0.00, '#ffffff'),   # ignition
    (0.25, '#c80000'),
    (0.50, '#c80000'),   # burning
    (0.75, '#c80000'),
    (1.00, '#c80000'),   # blazing
])
norm = Normalize(vmin=0, vmax=1)
def burn_state_to_hex_colors(u_flat):
    # writes straight into hex_colors — only the hexes the burn grid
    # maps onto change; everything else (whatever phase 1/2 left there)
    # is simply never touched, so it stays as-is with no extra bookkeeping
    for pos, idxs in hex_pos_to_grid_idx.items():
        hex_colors[pos] = fire_cmap(norm(u_flat[idxs].mean()))[:3]
    return hex_colors
'''

norm = Normalize(vmin=0, vmax=1)
BURN_THRESHOLD = 0.5   # below this, hex is left exactly as-is; at/above, it goes red
RED = np.array(cg.hex_to_rgb('#c80000'))
def burn_state_to_hex_colors(u_flat):
    for pos, idxs in hex_pos_to_grid_idx.items():
        t = norm(u_flat[idxs].mean())
        if t >= BURN_THRESHOLD:
            hex_colors[pos] = RED
        # else: untouched — whatever phase 1/2 put there stays
    return hex_colors    



# ── PHASE BOUNDARIES ──────────────────────────────────────────────────────
char_hold_frames = 30
phase1_end  = n_steps                          # petals fall + land
phase2_end  = phase1_end + char_hold_frames     # wanderer holds pose
phase3_end = phase2_end  + len(burn_sol.t)  # + fire spreads

# ── UPDATE (phase-dispatched) ─────────────────────────────────────────────
colored = set()

def update(snapshot):
    # ── phase 1: petals fall ──
    if snapshot < phase1_end:
        ts = snapshot
        idx   = idx_per_frame[:, ts]
        idx_1 = idx_per_frame[:, ts-1]
 
        valid   = idx   >= 0   # False if this trajectory point fell outside the calibrated grid
        valid_1 = idx_1 >= 0
 
        row_now  = np.where(valid,   hex_row_arr[np.clip(idx,   0, None)], 10**6)
        row_prev = np.where(valid_1, hex_row_arr[np.clip(idx_1, 0, None)], 10**6)
 
        # disposable per-snapshot copy: this frame's falling petals get
        # painted onto it and it's thrown away after drawing — hex_colors
        # itself is never touched by falling petals, only by landings
        frame = hex_colors.copy()
        spawned = petal_sol.t[ts] >= t_spawn
        falling = spawned & valid & (Z_arr[ts] > 0) & (row_now < first_ground_row)
        frame[idx[falling]] = color_fall[falling]
 
        # landing is permanent: written straight to hex_colors, once, stays forever
        just_landed = valid & (row_now >= first_ground_row) & (row_prev < first_ground_row)
        for ni in np.where(just_landed)[0]:
            col = hex_rc_arr[idx[ni]][1]
            hi  = rc_to_idx.get((first_ground_row, col))
            if hi is not None and hi in hex_row_below:
                chosen = hex_row_below[hi][rng.integers(len(hex_row_below[hi]))]
                hex_colors[chosen] = color_land[ni]
 
        pc.set_facecolor(frame)
        if snapshot == phase1_end-1:
            hex_colors[:] = frame
    
 
    
    # ── phase 2: wanderer appears, holds pose ──
    if  snapshot >= phase1_end and snapshot < phase2_end:
        char_location, char_n, char_start = (3, 16), 2, 'head'
        (head, neck, body, left_arm, right_arm, pelvis, thigh, left_calf, right_calf,
 left_foot, right_foot, left_albow_start, right_albow_start) = char.draw_wanderer(
        char_location[0], char_location[1], n=char_n, start=char_start)
        total_body = (head + neck + body + right_arm)
        right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1] + char_n))])
        total_body += right_forearm


        select_character = cg.select_mask(total_body, hex_rc_arr)

        path_left = cg.random_walks((min(r for r, c in left_arm), 
                                    max(c for r, c in left_arm)), 3
                                    , hex_rc_arr, down_weight=6, left_weight=8, right_weight=0, up_weight=0, 
                                    seed=42)
        select_path_left =  cg.select_mask([item for sublist in path_left for item in sublist], hex_rc_arr)

        path_left_colors = cg.select_normal_color(select_path_left, cg.hex_to_rgb("#ff11d2"), np.ones(3)*sigma_color*3)

        path_right = cg.random_walks(char_location, 3, hex_rc_arr, down_weight=10, left_weight=5, right_weight=5, up_weight=0, seed=42)
        select_path_right =  cg.select_mask([item for sublist in path_right for item in sublist], hex_rc_arr)
        path_right_colors = cg.select_normal_color(select_path_right, cg.hex_to_rgb("#c4016a"), np.ones(3)*sigma_color*3)

        select_CORE= cg.select_mask(cg.hex_neighbours_n(char_location[0]+2+2*char_n,char_location[1], n=char_n-1, keep_origin = True), hex_rc_arr)
        CORE_colors = cg.select_normal_color(select_CORE, cg.hex_to_rgb("#1bbab5"), np.ones(3)*sigma_color*3)

        hex_colors[select_path_right] = path_right_colors 
        hex_colors[select_path_left] = path_left_colors 
        hex_colors[select_character] = [0, 0, 0]
        hex_colors[select_CORE] = CORE_colors
        pc.set_facecolor(hex_colors)
        
        
        if snapshot == phase2_end-1:
            hex_colors[:] = hex_colors
    
    # ── phase 3: the ground burns ──
    if  snapshot >= phase2_end and snapshot<phase3_end:
        burn_state_to_hex_colors(burn_sol.y[:, snapshot - phase2_end])
        pc.set_facecolor(hex_colors)
        
    #if snapshot >=phase3_end:
    return [pc]
n_snapshots = phase3_end+5   
#output_file="last_scene.webm"

total_seconds=60.0
    
# FPS [1/time] = total_frames / total_seconds
FPS = (n_snapshots / (total_seconds * u.s))
time_gap = ((1 / FPS).to(u.ms)).value
ani = animation.FuncAnimation(fig, update, frames=int(n_snapshots),
                               interval=time_gap, blit=False)

# ── SAVE ──────────────────────────────────────────────────────────────────
FILE_NAME  = "route3_animation.webm"
OUTPUT_FOLDER = 'CG'
OUTPUT_FILE = os.path.join(OUTPUT_FOLDER, FILE_NAME)



print(f"Encoding {OUTPUT_FILE} ...")
writer = animation.FFMpegWriter(
    fps=FPS.value, codec='libvpx-vp9',
    extra_args=['-b:v', '0', '-crf', '33', '-deadline', 'good', '-cpu-used', '2'],
)
ani.save(OUTPUT_FILE, writer=writer, dpi=DPI)
print(f"Saved → {OUTPUT_FILE}")


