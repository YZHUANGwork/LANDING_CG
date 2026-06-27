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
FILE_NAME  = "landing_route3_3.webm"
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
BKGD_COLOR = '#000000' 
      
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

paths = cg.random_walks((0, 10),2, hex_rc_arr, down_weight=5, left_weight=10, right_weight=0, up_weight=0, 
                        seed=42)+cg.random_walks((0, 15),2, hex_rc_arr, down_weight=10, left_weight=10, right_weight=0, up_weight=0, 
                        seed=42)+cg.random_walks((0, 20),2, hex_rc_arr, 
                                                 down_weight=10, left_weight=2, right_weight=2, up_weight=0, 
                                                 seed=42)+cg.random_walks((0, 30),2, hex_rc_arr, 
                                                 down_weight=10, left_weight=0, right_weight=5, up_weight=0, 
                                                 seed=42)
all_paths = [item for sublist in paths for item in sublist]
select_path = cg.select_mask(all_paths, hex_rc_arr)
path_colors = cg.select_normal_color(select_path,  cg.hex_to_rgb("#941c61") , np.ones(3)*sigma_color*3)
hex_colors[select_path] = path_colors

BORDER_LINE = 22
phase0_end = 10
row_step = 1
select_phase0_final = [r < BORDER_LINE - phase0_end * row_step for (r, c) in hex_rc_arr]
hex_colors[select_phase0_final] = cg.select_normal_color(select_phase0_final, cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color*5)  
base_hex_colors = hex_colors.copy()



def draw_char(hex_colors, location, start, n):
    #location, start, n = (6, 10), 'thigh', 4
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_hair, right_hair,  left_albow_start, right_albow_start= char.draw_manager(location[0], location[1], n = n, start = start)
    total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm
    
    left_forearm = cg.draw_block((left_albow_start[0], (left_albow_start[1], left_albow_start[1]+1)), left_albow_start[0]+n+1)
    total_body+=left_forearm
    
    valid_total_body = [(r,c) for r,c in total_body if r >=BORDER_LINE - phase0_end * row_step and (r,c) not in all_paths]
    select_character = cg.select_mask(valid_total_body, hex_rc_arr)
    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#1bbab5"), np.ones(3)*sigma_color*3)
    
    
    hex_colors[select_character] = char_colors
    return hex_colors
    
n_snapshots=40
location = (10, 17)
path2 = cg.random_walks((location[0]+2, location[1]-5),15, hex_rc_arr, down_weight=8, left_weight=15, right_weight=0, up_weight=0, 
                        seed=42)
all_path2 = [item for sublist in path2 for item in sublist]


CHAR_col_step = 1
# ── UPDATE ────────────────────────────────────────────────────────────────────

def update(snapshot):
    
    current_hex_colors = base_hex_colors.copy()
    current_hex_colors = draw_char(current_hex_colors, (location[0], location[1]+snapshot * CHAR_col_step), 'thigh', 4)
    current_all_path2  =[(r, c+snapshot * CHAR_col_step) for r,c in all_path2]
    current_valid_path2 = [(r,c)  for r,c in current_all_path2 if (r,c ) not in all_paths]
    select_current_valid_path2 = cg.select_mask(current_valid_path2, hex_rc_arr)
    
    current_sword = cg.draw_block((0,  (location[1]+5+snapshot * CHAR_col_step, location[1]+6+snapshot * CHAR_col_step)), 19)
    current_valid_sword = [(r,c)  for r,c in current_sword if (r,c ) not in all_paths and r >=BORDER_LINE - phase0_end * row_step]
    select_current_sword = cg.select_mask(current_valid_sword,  hex_rc_arr)

    
    current_hex_colors[select_current_valid_path2] = [0,0,0]
    current_hex_colors[select_current_sword] = cg.select_normal_color(select_current_sword,cg.hex_to_rgb("#ff00ed"), np.ones(3)*sigma_color*3)
    
    pc.set_facecolor(current_hex_colors)
    

    return pc,

#FPS [1/time] = total_frames / total_seconds, definition: Number of frames shown per second
#same thing: image = smapshot = frame
FPS = (n_snapshots / (15*time_UNIT))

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