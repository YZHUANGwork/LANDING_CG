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
FILE_NAME  = "landing_route3_1.webm"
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

bkgd_only_colors = hex_colors.copy()

BKGD_COLOR = '#000000' 
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color*3)  

base_hex_colors  = hex_colors.copy()  # snapshot: pure BKGD_COLOR before white mask\

phase0_end = 10

n_snapshots = phase0_end
BORDER_LINE = 22
row_step = 1

# ── UPDATE ────────────────────────────────────────────────────────────────────

def update(snapshot):
    
    current_hex_colors = base_hex_colors.copy()

    sweep_threshold = BORDER_LINE - snapshot * row_step
    print(f"snapshot={snapshot}, sweep_threshold={sweep_threshold}")

    # reveal from bottom up, but only down to phase0_end rows from the bottom
    select_unmasked = [r >= sweep_threshold for (r, c) in hex_rc_arr]
    current_hex_colors[select_unmasked] = bkgd_only_colors[select_unmasked]

    pc.set_facecolor(current_hex_colors)
   
        
    return pc,

#FPS [1/time] = total_frames / total_seconds, definition: Number of frames shown per second
#same thing: image = smapshot = frame
FPS = (n_snapshots / (10*time_UNIT))

#interval definition [time]: time gap between to image
time_gap = ((1/FPS).to(u.ms)).value
ani = animation.FuncAnimation(fig, update, frames=int(n_snapshots),
                               interval=time_gap, blit=False)


# ── SAVE ──────────────────────────────────────────────────────────────────────    
    
print(f"Encoding {OUTPUT_FILE} ...")
writer = animation.FFMpegWriter(
    fps=FPS.value, codec='libvpx-vp9',
    extra_args=['-b:v','0','-crf','33','-deadline','good','-cpu-used','2'],
)
ani.save(OUTPUT_FILE, writer=writer, dpi=DPI)
print(f"Saved → {OUTPUT_FILE}")