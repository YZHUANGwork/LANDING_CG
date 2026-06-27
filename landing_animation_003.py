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


z_order_max = 5
DPI = 100
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc,_ = cg.make_hex_scene(
    IMG_W=1280, IMG_H=720, HEX_R=22, DPI=DPI, hex_index = False, z_order_max = z_order_max)

sigma_color = 0.03

# ── STREET COLORS ─────────────────────────────────────────────────────────────
n_initial = 10
n_final = 2

start_row = 5
main_road_color = "#e7e2ff"
sky_line_color = "#e7e2ff"
sky_color = "#e7e2ff"
      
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

char_butt_center = (16,25)

start = 'thigh'
cut_path_row = char_butt_center[0] + n_final
paths = cg.random_walks(char_butt_center, 10, hex_rc_arr, down_weight=3, left_weight=10, right_weight=0, up_weight=3, seed=42)
all_paths =  [item for sublist in paths for item in sublist]
valid_paths = [(row, col) for row, col in all_paths  if row >= cut_path_row]
select_paths =cg.select_mask(valid_paths, hex_rc_arr)

path_colors = cg.select_normal_color(select_paths, cg.hex_to_rgb("#57113d"), np.ones(3)*sigma_color*3)
hex_colors[select_paths] = path_colors 
background_colors = hex_colors.copy()


head,neck,body,left_arm,right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot, left_albow_start, right_albow_start = char.draw_wanderer(char_butt_center[0], char_butt_center[1], n = n_final, start = 'thigh')

head_RAW, neck_RAW, body_RAW, pelvis_RAW, thigh_RAW, detail_RAW = char.draw_body(char_butt_center[0], char_butt_center[1], 
                                                                                 n = n_final, start = 'thigh')
center_col, head_center_row, body_center_row, thigh_center_row =detail_RAW
thigh_bottom_row = thigh_center_row+n_final
thigh_top_row = thigh_center_row-n_final
head_top_row = head_center_row-n_final
print(thigh_bottom_row, head_top_row)
RAW_body = head_RAW+neck_RAW+body_RAW+pelvis_RAW+thigh_RAW

select_original = cg.select_mask([(r,c) for r,c in thigh_RAW if r==thigh_bottom_row], hex_rc_arr)

hex_colors[select_original] = [0,0,0]

bottoms = sorted(list(set(left_calf+right_calf+left_foot+right_foot)))     
#extra_body = head+neck+body+pelvis
NUM_BODY_snapshots = int(cg.get_number_of_terms(thigh_top_row, head_center_row-n_final, diff=1))
NUM_LEG_snapshots = int(cg.get_number_of_terms(max(r for r,c in bottoms), min(r for r,c in bottoms), diff=1))
NUM_HEAD_snapshots = int(cg.get_number_of_terms(max(r for r,c in head), min(r for r,c in head), diff=1))
NUM_SHRINK_snapshots = int(cg.get_number_of_terms(n_initial , n_final, diff=1))
print("NUM_SHRINK_snapshots", NUM_SHRINK_snapshots)

phase0_end = NUM_SHRINK_snapshots
phase1_end = phase0_end+NUM_BODY_snapshots #
phase2_end = phase1_end+len(left_arm)
phase3_end = phase2_end+len(right_arm)
phase4_end = phase3_end+NUM_HEAD_snapshots
phase5_end = phase4_end + n_final #+ 3
phase6_end = phase5_end+NUM_LEG_snapshots
# ── UPDATE ────────────────────────────────────────────────────────────────────
colored = set()

        
def update(snapshot):
    if snapshot < phase0_end:
        current_n = n_initial - snapshot
        current_loc = (char_butt_center[0]-current_n+2, char_butt_center[1])
        current_HEX = cg.hex_neighbours_n(current_loc[0], current_loc[1], n=current_n, keep_origin = True)
        select_HEX = cg.select_mask(current_HEX, hex_rc_arr)
        print('current_n = ', current_n, ', current_loc = ', current_loc, 'current colored HEX = ', sum(select_HEX) )
        hex_colors[:] = background_colors.copy()   # reset every frame
        hex_colors[select_HEX] = [0.0, 0.0, 0.0]
        pc.set_facecolor(hex_colors)
        if current_n == n_final:
            for (r, c) in current_HEX :
                colored.add((r, c) ) 
    if snapshot>= phase0_end and snapshot <= phase1_end:
        current_row = thigh_top_row - (snapshot-phase0_end)
        for i, (r, c) in enumerate(RAW_body):
            if r == current_row:
                idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                if idx is not None:
                    hex_colors[idx] = [0.0, 0.0, 0.0]
                    colored.add((r, c))  # track it
        pc.set_facecolor(hex_colors)
    
    #snapshot = NUM_BODY_snapshots, NUM_BODY_snapshots+1, NUM_BODY_snapshots+2,...NUM_BODY_snapshots+NUM_ARM_snapshots
    if snapshot >= phase1_end and snapshot <= phase2_end:
        current_row = min(r for r,c in left_arm) +snapshot-phase1_end 
         
        for i, (r, c) in enumerate(left_arm):
            if r == current_row:
                idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                if idx is not None:
                    hex_colors[idx] = [0.0, 0.0, 0.0]
                    colored.add((r, c))  # track it
        pc.set_facecolor(hex_colors)
        
    if snapshot >= phase2_end  and snapshot <= phase3_end:
        current_row = min(r for r,c in right_arm)+ (snapshot-phase2_end)
        print('arm phase') 
        for i, (r, c) in enumerate(right_arm):
            if r == current_row:
                idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                if idx is not None:
                    hex_colors[idx] = [0.0, 0.0, 0.0]
                    colored.add((r, c))  # track it
        pc.set_facecolor(hex_colors)
    
    if snapshot >= phase3_end and  snapshot <= phase4_end:
        current_row = head_top_row+(snapshot-phase3_end)
        
        RAW_head_current_row = {(r, c) for r, c in head_RAW if r == current_row}
        head_current_row = {(r, c) for r, c in head if r == current_row}
        
        for r, c in RAW_head_current_row - head_current_row:
            idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
            if idx is not None:
                print('HEAD difference ', idx, background_colors[idx])
                hex_colors[idx] = background_colors[idx]
                colored.discard((r, c))
        pc.set_facecolor(hex_colors)
        
    if snapshot >= phase4_end and snapshot <= phase5_end:
        current_row = thigh_center_row+(snapshot-phase4_end)
        
        RAW_current_row = {(r, c) for r, c in thigh_RAW if r == current_row}
        thigh_current_row = {(r, c) for r, c in thigh if r == current_row}
        
        for r, c in RAW_current_row - thigh_current_row:
            idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
            if idx is not None:
                print('THIGH difference ', idx, background_colors[idx])
                hex_colors[idx] = background_colors[idx]
                colored.discard((r, c))
        pc.set_facecolor(hex_colors)

    if snapshot > phase5_end and snapshot<phase6_end :#and snapshot <= phase5_end:
        sub_snapshot = (snapshot - phase5_end)
        hex_colors[:] = background_colors.copy()

        # add current bottom row to colored
        current_leg_row = min(r for r, c in bottoms) + sub_snapshot
        for r, c in bottoms:
            if r == current_leg_row:
                colored.add((r, c))

        # shift all colored up by sub_snapshot
        for r, c in colored:
            new_r = r - sub_snapshot
            idx = hex_rc_arr.index((new_r, c)) if (new_r, c) in hex_rc_arr else None
            if idx is not None:
                hex_colors[idx] = [0.0, 0.0, 0.0]

        pc.set_facecolor(hex_colors)
    
     
    return pc,
n_snapshots = phase6_end+8#+phase0_end#NUM_BODY_snapshots+len(left_arm) + len(right_arm)+n+3+NUM_LEG_snapshots
print('total frame = ', n_snapshots)
#FPS [1/time] = total_frames / total_seconds, definition: Number of frames shown per second
#same thing: image = smapshot = frame
FPS = (n_snapshots / (15*time_UNIT))

#interval definition [time]: time gap between to image
time_gap = ((1/FPS).to(u.ms)).value
ani = animation.FuncAnimation(fig, update, frames=int(n_snapshots),
                               interval=time_gap, blit=False)


#cg_name ="landing_char_"+cg_time+"_time."+DOC
#print(cg_name)

# ── SAVE ──────────────────────────────────────────────────────────────────────
FILE_NAME  = "landing_SUCCEED.webm"
OUTPUT_FOLDER = 'CG'
OUTPUT_FILE = os.path.join(OUTPUT_FOLDER, FILE_NAME)
print(f"Encoding {OUTPUT_FILE} ...")
writer = animation.FFMpegWriter(
    fps=FPS.value, codec='libvpx-vp9',
    extra_args=['-b:v','0','-crf','33','-deadline','good','-cpu-used','2'],
)
ani.save(OUTPUT_FILE, writer=writer, dpi=DPI)
print(f"Saved → {OUTPUT_FILE}")