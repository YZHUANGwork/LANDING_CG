import numpy as np
import matplotlib
import math
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap
import astropy.units as u
import os
import cg_plot_fn as cg
import character_plot_fn as char

rng = np.random.default_rng(42)
time_UNIT   = u.s

# ── SAVE ──────────────────────────────────────────────────────────────────────
FILE_NAME  = "landing_route3_2.webm"
OUTPUT_FOLDER = 'CG'
OUTPUT_FILE = os.path.join(OUTPUT_FOLDER, FILE_NAME)

z_order_max = 5
DPI = 100
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc,_ = cg.make_hex_scene(
    IMG_W=1280, IMG_H=720, HEX_R=22, DPI=DPI, hex_index = False, z_order_max = z_order_max)

sigma_color = 0.03

# ── STREET COLORS ─────────────────────────────────────────────────────────────

start_row = 16
main_road_color = "#e7e2ff"
sky_line_color = "#e7e2ff"
sky_color = "#ffffff"
      
# ── MAIN ROAD ─────────────────────────────────────────────────────────────    
select_ROAD = [row > start_row for row, col in hex_rc_arr]
ROAD_colors = cg.select_normal_color(select_ROAD, cg.hex_to_rgb(main_road_color), np.ones(3)*sigma_color)

# ── SKYLINE ─────────────────────────────────────────────────────────────    
select_SKYLINE = [row== start_row for row, col in hex_rc_arr]
SKYLINE_colors = cg.select_normal_color(select_SKYLINE, cg.hex_to_rgb(sky_line_color), np.ones(3)*sigma_color)

# ── SKY ─────────────────────────────────────────────────────────────    
select_SKY = [row< start_row for row, col in hex_rc_arr]
SKY_colors = cg.select_normal_color(select_SKY, cg.hex_to_rgb(sky_color), np.ones(3)*sigma_color)

hex_colors[select_ROAD] = ROAD_colors 
hex_colors[select_SKYLINE] = SKYLINE_colors 
hex_colors[select_SKY] = SKY_colors 


BKGD_COLOR = '#000000' 

BORDER_LINE = 22
phase0_end = 10
row_step = 1
select_phase0_final = [r < BORDER_LINE - phase0_end * row_step for (r, c) in hex_rc_arr]

n_snapshots = 70


hex_colors[select_phase0_final] = cg.select_normal_color(select_phase0_final, cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color*3)  
base_hex_colors = hex_colors.copy()

# ── UPDATE ────────────────────────────────────────────────────────────────────

def update(snapshot):
    
    current_hex_colors = base_hex_colors.copy()
    n = snapshot if snapshot <= n_snapshots // 2 else n_snapshots - snapshot
    print(n)
    select_CORE = cg.select_mask(cg.hex_neighbours_n(18, 17, n=n, keep_origin=True), hex_rc_arr)
    CORE_colors = cg.select_normal_color(select_CORE, cg.hex_to_rgb("#ff00ed"), np.ones(3)*sigma_color*3)
    current_hex_colors[select_CORE] = CORE_colors
    pc.set_facecolor(current_hex_colors)
    
        
    return pc,

#FPS [1/time] = total_frames / total_seconds, definition: Number of frames shown per second
#same thing: image = smapshot = frame
FPS = (n_snapshots / (0.5*time_UNIT))

#interval definition [time]: time gap between to image
time_gap = ((1/FPS).to(u.ms)).value
ani = animation.FuncAnimation(fig, update, frames=int(n_snapshots),
                               interval=time_gap, blit=False)


# ── SAVE ──────────────────────────────────────────────────────────────────────    
    
print(f"Encoding {OUTPUT_FILE} ...")
writer = animation.FFMpegWriter(
    fps=float(FPS.value), codec='libvpx-vp9',
    extra_args=['-b:v','0','-crf','33','-deadline','good','-cpu-used','2'],
)
ani.save(OUTPUT_FILE, writer=writer, dpi=DPI)
print(f"Saved → {OUTPUT_FILE}")