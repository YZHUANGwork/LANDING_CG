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

cg_name ='route4_scene_'+cg_time+'.'+DOC
print(cg_time, cg_name)

path_num = 2 if '001' in cg_time else 5
sigma_color = 0.03


BKGD_COLOR = "#ffffff" if '001' in cg_time else "#e7e2ff"
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color)

if '002' in cg_time: 
        
    
    location, start, n = (6, 17), 'head', 10
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(location[0], location[1], n = n, start = start)
    total_body =  head+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm

    select_character = cg.select_mask(total_body, hex_rc_arr)
    hex_colors[select_character] = cg.select_normal_color(select_character, cg.hex_to_rgb("#00f0ff"), np.ones(3)*sigma_color*15)
    
    select_SUN = cg.select_mask(cg.hex_neighbours_n(location[0], location[1], n=2, keep_origin = False, return_frontier=True)[-1]+
                                cg.hex_neighbours_n(location[0], location[1], n=4, keep_origin = False, return_frontier=True)[-1]+
                                cg.hex_neighbours_n(location[0], location[1], n=6, keep_origin = False, return_frontier=True)[-1]
                                , hex_rc_arr)
    SUN_colors = cg.select_normal_color(select_SUN, cg.hex_to_rgb("#ff1700"), np.ones(3)*sigma_color*12)
    hex_colors[select_SUN] = SUN_colors 
    
    
    paths = cg.random_walks((0,location[1]-n), 3, hex_rc_arr, 
                            down_weight=10, left_weight=10, right_weight=3, up_weight=2, seed=42
                           )+ cg.random_walks((0,location[1]+n), 3, hex_rc_arr, 
                                              down_weight=10, left_weight=3, right_weight=10, up_weight=2, seed=42
                                             )
    all_paths =  [item for sublist in paths for item in sublist]
    valid_paths = [item for item in all_paths if item not in total_body]
    select_path = cg.select_mask(valid_paths, hex_rc_arr)
    path_colors = cg.select_normal_color(select_path, cg.hex_to_rgb("#290b3d"), np.ones(3)*sigma_color)
    hex_colors[select_path] = path_colors 
    
    
    
    paths = cg.random_walks((location[0],location[1]-n), 8, hex_rc_arr, 
                            down_weight=6, left_weight=10, right_weight=3, up_weight=2, seed=42
                           )+ cg.random_walks((location[0],location[1]+n), 8, hex_rc_arr, 
                                              down_weight=6, left_weight=3, right_weight=10, up_weight=2, seed=42
                                             )
    all_paths =  [item for sublist in paths for item in sublist]
    valid_paths = [item for item in all_paths if item not in total_body]
    select_path = cg.select_mask(valid_paths, hex_rc_arr)
                                
    path_colors = cg.select_normal_color(select_path, cg.hex_to_rgb("#ff1700"), np.ones(3)*sigma_color*3)
    hex_colors[select_path] = path_colors 
    
    paths = cg.random_walks(neck[0], 5, hex_rc_arr, down_weight=3, left_weight=0, right_weight=10, up_weight=3, seed=42)
    select_paths =cg.select_mask([item for sublist in paths for item in sublist], hex_rc_arr)
    path_colors = cg.select_normal_color(select_paths, cg.hex_to_rgb("#601336"), np.ones(3)*sigma_color*3)
    hex_colors[select_paths] = path_colors 
            
            
    paths = cg.random_walks(neck[1],3, hex_rc_arr, down_weight=1, left_weight=0, right_weight=10, up_weight=1, seed=42)
    select_paths =cg.select_mask([item for sublist in paths for item in sublist], hex_rc_arr)
    path_colors = cg.select_normal_color(select_paths, cg.hex_to_rgb("#ff0063"), np.ones(3)*sigma_color*5)
    hex_colors[select_paths] = path_colors 
    


# ── FIGURE ────────────────────────────────────────────────────────────────────
pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)


plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')