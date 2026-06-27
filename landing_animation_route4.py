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
FILE_NAME  = "landing_route4.webm"
OUTPUT_FOLDER = '.'
OUTPUT_FILE = os.path.join(OUTPUT_FOLDER, FILE_NAME)

z_order_max = 5
DPI = 100
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc,_ = cg.make_hex_scene(
    IMG_W=1280, IMG_H=720, HEX_R=22, DPI=DPI, hex_index = False, z_order_max = z_order_max)

sigma_color = 0.03

# ── STREET COLORS ─────────────────────────────────────────────────────────────

start_row = 16
main_road_color = "#e7e2ff"

sky_color = "#ffffff"
      
# ── MAIN ROAD ─────────────────────────────────────────────────────────────    
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(main_road_color), np.ones(3)*sigma_color
                                                           ) 
bkgd_ground_only_colors = hex_colors.copy() 


# ── SKY ─────────────────────────────────────────────────────────────    
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(sky_color), np.ones(3)*sigma_color) 
bkgd_sky_only_colors = hex_colors.copy() 


BKGD_COLOR = '#000000' 
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color*5)  

base_hex_colors  = hex_colors.copy()  # snapshot: pure BKGD_COLOR before white mask\

phase0_end_v1 = 30
phase0_end_v2 = phase0_end_v1+10
phase1_end = phase0_end_v1+10
phase2_end = phase1_end+25
phase3_end = phase2_end+25
phase4_end = phase3_end+15
phase5_end = phase4_end+15
n_snapshots = phase5_end

row_step = 1
location = (8, 17)
n=2
start = 'body'
cut_length = 7
# ── UPDATE ────────────────────────────────────────────────────────────────────

def update(snapshot):
    if snapshot <phase0_end_v1:
        current_hex_colors = base_hex_colors.copy()

        select_unmasked = cg.select_mask(cg.hex_neighbours_n(15, 17, n=snapshot * row_step-1, keep_origin=True), hex_rc_arr)
        current_hex_colors[select_unmasked] = bkgd_sky_only_colors[select_unmasked]
        pc.set_facecolor(current_hex_colors)
    if snapshot >=phase0_end_v1 and snapshot <phase0_end_v2:
        current_hex_colors = bkgd_sky_only_colors.copy()
        
    if snapshot >=phase0_end_v2 and snapshot<=phase5_end:
        current_hex_colors = bkgd_ground_only_colors.copy()
        head,neck,body,left_arm,right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot, left_albow_start, right_albow_start = char.draw_wanderer(location[0], location[1], n = n, start = start)
        left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-n))])
        right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+n))])
        
        total_body = head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm
        pelvis_cols = [c for r,c in pelvis]
        neck_cols = [c for r,c in neck]
        
        total_body+=left_forearm
        total_body+=right_forearm
        
        pelvis_removed = False
        neck_removed = False
        if snapshot >=phase1_end:
            current_snapshot =snapshot - phase1_end
            current_cut_range =(34-current_snapshot*2, 34-current_snapshot*2+cut_length) 
            current_cut1 = cg.horizontal_lines([(location[0]+n+1,current_cut_range )])
            select_cut1 = cg.select_mask(current_cut1, hex_rc_arr)
            current_hex_colors[select_cut1] = cg.select_normal_color(select_cut1, cg.hex_to_rgb("#1d6b58"), np.ones(3)*sigma_color*3)

            if all(min(current_cut_range) <= c <= max(current_cut_range) 
                   for c in pelvis_cols) or all(c >= max(current_cut_range) for c in pelvis_cols):#
                print('cut through pelvis')
                pelvis_removed = True
    
            
        if snapshot >=phase2_end:
            current_snapshot =snapshot - phase2_end
            current_cut_range =(current_snapshot*2, current_snapshot*2+cut_length) 
            current_cut2 = cg.horizontal_lines([(location[0]-n-1,current_cut_range )])
            select_cut2 = cg.select_mask(current_cut2, hex_rc_arr)
            current_hex_colors[select_cut2] = cg.select_normal_color(select_cut2, cg.hex_to_rgb("#ff00ed"), np.ones(3)*sigma_color*3)
            
            if all(min(current_cut_range) <= c <= max(current_cut_range) 
                   for c in neck_cols) or all(c <= min(current_cut_range) for c in neck_cols):
                print('cut through neck')
                neck_removed = True
        
           
            
        if pelvis_removed:
            paths = cg.random_walks(pelvis[0], 5, hex_rc_arr, down_weight=3, left_weight=10, right_weight=0, up_weight=3, seed=42)
            select_paths =cg.select_mask([item for sublist in paths for item in sublist], hex_rc_arr)
            path_colors = cg.select_normal_color(select_paths, cg.hex_to_rgb("#ff0055"), np.ones(3)*sigma_color*5)
            current_hex_colors[select_paths] = path_colors 
            total_body = [item for item in total_body if item not in pelvis]
            
        if neck_removed:
            paths = cg.random_walks(neck[-1], 5, hex_rc_arr, down_weight=3, left_weight=0, right_weight=10, up_weight=3, seed=42)
            select_paths =cg.select_mask([item for sublist in paths for item in sublist], hex_rc_arr)
            path_colors = cg.select_normal_color(select_paths, cg.hex_to_rgb("#b00000"), np.ones(3)*sigma_color*5)
            current_hex_colors[select_paths] = path_colors 
            total_body = [item for item in total_body if item not in neck]
            
        select_core = cg.select_mask(cg.hex_neighbours_n(location[0], location[1], n=n-1, keep_origin=True), hex_rc_arr)
        select_character = cg.select_mask(total_body, hex_rc_arr)
        
        current_hex_colors[select_character] = [0,0,0]
        
        
        current_hex_colors[select_core] = cg.select_normal_color(select_core, cg.hex_to_rgb("#1bbab5"), np.ones(3)*sigma_color*3)
        
        if snapshot >phase3_end:
            paths = cg.random_walks(location, 5, hex_rc_arr, down_weight=10, left_weight=3, right_weight=6, up_weight=0, seed=42)
            select_paths =cg.select_mask([item for sublist in paths for item in sublist], hex_rc_arr)
            path_colors = cg.select_normal_color(select_paths, cg.hex_to_rgb("#00f0ff"), np.ones(3)*sigma_color*5)
            current_hex_colors[select_paths] = path_colors 
         
        
        if snapshot >phase4_end:
            
            left_vertex = (location[0]-2*(n+1), location[1]-n)
            right_vertex = (location[0]-2*(n+1), location[1]+n)
            paths = cg.random_walks(left_vertex, 3, hex_rc_arr, 
                                    down_weight=10, left_weight=6, 
                                    right_weight=0, up_weight=0, seed=42)+cg.random_walks(right_vertex, 3, hex_rc_arr, 
                                                                                          down_weight=10, left_weight=0, 
                                                                                          right_weight=6, up_weight=0, seed=42)
            select_paths =cg.select_mask([item for sublist in paths for item in sublist], hex_rc_arr)
            path_colors = cg.select_normal_color(select_paths, cg.hex_to_rgb("#ff0000"), np.ones(3)*sigma_color)
            current_hex_colors[select_paths] = path_colors 
        

           
        pc.set_facecolor(current_hex_colors)
        
    return pc,

#FPS [1/time] = total_frames / total_seconds, definition: Number of frames shown per second
#same thing: image = smapshot = frame
FPS = (n_snapshots / (25*time_UNIT))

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