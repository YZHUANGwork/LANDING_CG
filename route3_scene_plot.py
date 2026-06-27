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

DOC = 'png'
if DOC == 'png':
    HEX_INDEX = False
elif DOC == 'pdf':
    HEX_INDEX = True
    
z_order_max = 5
DPI = 100
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc,_ = cg.make_hex_scene(
    IMG_W=1280, IMG_H=720, HEX_R=22, DPI=DPI, hex_index = HEX_INDEX, z_order_max = z_order_max)


cg_time = "002"

cg_name ='route3_scene_'+cg_time+'.'+DOC
print(cg_time, cg_name)

path_num = 2 if '001' in cg_time else 5
sigma_color = 0.03


if '002' in cg_time:
    sigma_color*=5
# ── STREET COLORS ─────────────────────────────────────────────────────────────

start_row = 16
main_road_color = "#e7e2ff" if '001' in cg_time else '#dd1b3e'

sky_color = "#ffffff" if '001' in cg_time else '#9b0000'
BKGD_COLOR = '#000000' 
      
# ── MAIN ROAD ─────────────────────────────────────────────────────────────    
select_ROAD = [row >= start_row for row, col in hex_rc_arr]
ROAD_colors = cg.select_normal_color(select_ROAD, cg.hex_to_rgb(main_road_color), np.ones(3)*sigma_color)

# ── SKY ─────────────────────────────────────────────────────────────    
select_SKY = [row< start_row for row, col in hex_rc_arr]
SKY_colors = cg.select_normal_color(select_SKY, cg.hex_to_rgb(sky_color), np.ones(3)*sigma_color)

hex_colors[select_ROAD] = ROAD_colors 

hex_colors[select_SKY] = SKY_colors 

paths = cg.random_walks((0, 10),path_num, hex_rc_arr, down_weight=5, left_weight=10, right_weight=0, up_weight=0, 
                        seed=42)+cg.random_walks((0, 15),path_num, hex_rc_arr, down_weight=10, left_weight=10, right_weight=0, up_weight=0, 
                        seed=42)+cg.random_walks((0, 20),path_num, hex_rc_arr, 
                                                 down_weight=10, left_weight=2, right_weight=2, up_weight=0, 
                                                 seed=42)+cg.random_walks((0, 30),path_num, hex_rc_arr, 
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

# ── FIGURE ────────────────────────────────────────────────────────────────────
pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)


plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')