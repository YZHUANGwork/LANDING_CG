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
FILE_NAME  = "landing_FAILED_2ND.webm"
OUTPUT_FOLDER = 'CG'
OUTPUT_FILE = os.path.join(OUTPUT_FOLDER, FILE_NAME)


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
head_top_row = head_center_row-n_final
print(thigh_bottom_row, head_top_row)
RAW_body = head_RAW+neck_RAW+body_RAW+pelvis_RAW+thigh_RAW

select_original = cg.select_mask([(r,c) for r,c in thigh_RAW if r==thigh_bottom_row], hex_rc_arr)

hex_colors[select_original] = [0,0,0]

CORE = cg.hex_neighbours_n(cut_path_row-2, char_butt_center[1], n=3, keep_origin = True, return_frontier=False)
print(CORE)
CORE_colors = cg.select_normal_color(cg.select_mask(hex_rc_arr, hex_rc_arr), cg.hex_to_rgb("#1bbab5"), np.ones(3)*sigma_color*3)
#select_CORE = cg.select_mask(CORE, hex_rc_arr)
#CORE_colors = cg.select_normal_color(select_CORE, cg.hex_to_rgb("#1bbab5"), np.ones(3)*sigma_color*3)

#hex_colors[select_CORE] = CORE_colors
NUM_BODY_snapshots = int(cg.get_number_of_terms(thigh_bottom_row, head_center_row-n_final, diff=1))
NUM_SHRINK_snapshots = int(cg.get_number_of_terms(n_initial , n_final, diff=1))
print("NUM_SHRINK_snapshots", NUM_SHRINK_snapshots)

phase0_end_v1 = NUM_SHRINK_snapshots
phase0_end_v2 = phase0_end_v1+n_final
phase1_end = phase0_end_v2+NUM_BODY_snapshots #
phase2_end = phase1_end+5
phase3_end = phase2_end+2
phase4_end = phase3_end+6
SWORD = cg.draw_block((0, (char_butt_center[1], char_butt_center[1]+1)), cut_path_row)

SWORD_colors = cg.select_normal_color(cg.select_mask(hex_rc_arr, hex_rc_arr), cg.hex_to_rgb("#1d6b58"), np.ones(3)*sigma_color*3)

sword_shrink_start = [None]
sword_min_row = min(r for r, c in SWORD)
sword_max_row = max(r for r, c in SWORD)      
print(SWORD)
# ── UPDATE ────────────────────────────────────────────────────────────────────
colored = set()
colored_temp = set()
colored_CORE = set()
def update(snapshot):
    
    if snapshot < phase0_end_v1:
        current_n = n_initial - snapshot
        current_loc = (char_butt_center[0]+2, char_butt_center[1])
        current_HEX = cg.hex_neighbours_n(current_loc[0], current_loc[1], n=current_n, keep_origin = True)
        valid_HEX = [(r,c) for r,c in current_HEX if r <=thigh_bottom_row]
        select_HEX = cg.select_mask(valid_HEX, hex_rc_arr)
        print('current_n = ', current_n, ', current_loc = ', current_loc, 'current colored HEX = ', sum(select_HEX) )
        hex_colors[:] = background_colors.copy()   # reset every frame
        hex_colors[select_HEX] = [0.0, 0.0, 0.0]
        pc.set_facecolor(hex_colors)
        if current_n == n_final:
            for (r, c) in current_HEX :
                colored_temp.add((r, c) ) 
                
    if snapshot >= phase0_end_v1 and snapshot <= phase0_end_v2:    
        current_snapshot = snapshot-phase0_end_v1
        print(colored)
        color_BOTTOM =[(r+current_snapshot, c)  for r, c in colored_temp if r+current_snapshot<= cut_path_row] 
        print(current_snapshot, color_BOTTOM)
        hex_colors[:] = background_colors.copy() 
        
        select_HEX = cg.select_mask(color_BOTTOM, hex_rc_arr)
        hex_colors[select_HEX] = [0.0, 0.0, 0.0]
        pc.set_facecolor(hex_colors)
    
    
    
    if snapshot>=phase0_end_v2:
        current_snapshot = snapshot-phase0_end_v2
        current_row1_SWORD = current_snapshot*2
        current_row2_SWORD = (current_snapshot*2+1)

        if current_row2_SWORD >= cut_path_row + 1 and sword_shrink_start[0] is None:
            sword_shrink_start[0] = current_snapshot

        shrink_rows = 0
        if sword_shrink_start[0] is not None:
            shrink_rows = min((current_snapshot - sword_shrink_start[0]) * 2, 4)

        if sword_shrink_start[0] is not None:
            shrink_rows = min((current_snapshot - sword_shrink_start[0]) * 2, 4)
            for r, c in SWORD:
                if r < sword_min_row + shrink_rows:
                    idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                    if idx is not None:
                        hex_colors[idx] = background_colors[idx]

        for i, (r, c) in enumerate(SWORD):
            if r == current_row1_SWORD or r ==current_row2_SWORD :
                if r >= sword_min_row + shrink_rows:  # only draw if not shrunk
                    print('current_row_SWORD' ,current_row1_SWORD , current_row2_SWORD)
                    idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None

                    if idx is not None:
                        if (r, c) in colored:
                            hex_colors[idx] = [0.0, 0.0, 0.0]  # hidden behind body
                        else:
                            print(idx)
                            #
                            hex_colors[idx] =SWORD_colors[idx]#[0.0, 1.0, 0.0]  # visibleSWORD_colors 

        pc.set_facecolor(hex_colors)
    
    #snapshot = 0,1,2,....NUM_BODY_snapshots
    if snapshot >= phase0_end_v2 and snapshot <= phase1_end:
        current_row = thigh_bottom_row - (snapshot-phase0_end_v2)
        if current_row1_SWORD >= current_row:
            print('body stabbed')
            
            NUM =sum([r == current_row for r,c in RAW_body])
            if NUM ==0:
                print('end')
            else:

                print('spreaded number ', NUM)
                already_colored_cols = sorted(c for r, c in colored if r == thigh_bottom_row or r == thigh_bottom_row-1)
                
                if already_colored_cols:
                    print('color bottom two rows')
                    left_expand  = [(thigh_bottom_row, already_colored_cols[0]  - i) 
                                    for i in range(1, math.floor(NUM/4) + 1)]+[(thigh_bottom_row-1, already_colored_cols[0]  - i) 
                                                                              for i in range(1, math.floor(NUM/4) + 1)]
                    right_expand = [(thigh_bottom_row, already_colored_cols[-1] + i) 
                                    for i in range(1, math.ceil(NUM/4) + 1)]+[(thigh_bottom_row-1, already_colored_cols[-1] + i) 
                                                                               for i in range(1, math.ceil(NUM/4) + 1)]
                    
     
 
                    for r, c in left_expand + right_expand:
                        idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                        if idx is not None:
                            hex_colors[idx] = [0.0, 0.0, 0.0]
                            colored.add((r, c))
                            
 
        else:
            for i, (r, c) in enumerate(RAW_body):
                if r == current_row:
                    idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                    if idx is not None:
                        hex_colors[idx] = [0.0, 0.0, 0.0]
                        colored.add((r, c))  # track it
            pc.set_facecolor(hex_colors)
    
    if snapshot >= phase1_end and snapshot <= phase2_end:
        top_row = min(r for r, c in colored if (r, c) in set(RAW_body))
        current_row = top_row+snapshot-phase1_end
        top_row = min(r for r, c in colored)
        if top_row == thigh_bottom_row-2:
            print('finish stabbing ')
        else:
            NUM = sum(r == current_row for r, c in RAW_body)
            print(NUM)
            if NUM > 0:
                for r, c in list(colored):
                    if r == top_row:
                        idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                        if idx is not None:
                            if (r, c) in set(SWORD):
                                hex_colors[idx] =SWORD_colors[idx]# [0.0, 1.0, 0.0]  # reveal sword
                            else:
                                hex_colors[idx] = background_colors[idx]
                        colored.discard((r, c))
        
                # spread  left and right
                already_colored = sorted(c for r, c in colored if r == thigh_bottom_row - (snapshot-phase1_end+1))
                if already_colored:
                    expand = [(thigh_bottom_row-(snapshot-phase1_end+1), already_colored[0]  - i) 
                              for i in range(1, math.ceil(NUM/2)  + 1)] + \
                             [(thigh_bottom_row-(snapshot-phase1_end+1), already_colored[-1] + i) 
                              for i in range(1, math.ceil(NUM/2) + 1)]
                    for r, c in expand:
                        idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                        if idx is not None:
                            hex_colors[idx] = [0.0, 0.0, 0.0]
                            colored.add((r, c))

                pc.set_facecolor(hex_colors)
    
    if snapshot >= phase2_end:# and snapshot <= phase3_end:
        shrink_rows = max(4 - (snapshot - phase2_end) * 2, 0)
        print('reverse', shrink_rows)
        print('color the sword for rows less than ', sword_min_row + shrink_rows)
        for r, c in SWORD:
            if r < 4 and r >=sword_min_row + shrink_rows-2:
                idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                if idx is not None:
                    hex_colors[idx] = SWORD_colors[idx]      
        pc.set_facecolor(hex_colors) 
        
    if snapshot >= phase3_end and snapshot <= phase4_end:
        for r, c in SWORD:
            print('uncolor rows from', sword_max_row, 'to', sword_max_row - (snapshot-phase3_end)*2)
            if r <=sword_max_row and r >=sword_max_row - (snapshot-phase3_end)*2:
                idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                if idx is not None:
                    if (r, c) in colored:
                        hex_colors[idx] =[0.0, 0.0, 0.0]#cg.hex_to_rgb("#126663")# 
                    else:
                        hex_colors[idx] = background_colors[idx]

                    #hex_colors[idx] = background_colors[idx]      
        pc.set_facecolor(hex_colors)
        
    if snapshot >= phase4_end:
        

        sub_snapshot = snapshot - phase4_end
        current_CORE_row = max(r for r, c in CORE) - sub_snapshot
        for r, c in CORE:
            if r == current_CORE_row and r <= thigh_bottom_row-3:
                idx = hex_rc_arr.index((r, c)) if (r, c) in hex_rc_arr else None
                if idx is not None:
                    hex_colors[idx] = CORE_colors[idx]
        
    
      
        pc.set_facecolor(hex_colors)
    # ── SAVE ──────────────────────────────────────────────────────────────────────    
    if snapshot == n_snapshots - 1:
        LAST_FRAME_FILE = OUTPUT_FILE.replace('.webm', '.png')

        fig.savefig(LAST_FRAME_FILE, dpi=DPI, bbox_inches='tight')
        print(f"Saved last frame → {LAST_FRAME_FILE}")


    
    return pc,
n_snapshots = phase4_end+15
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
    fps=FPS.value, codec='libvpx-vp9',
    extra_args=['-b:v','0','-crf','33','-deadline','good','-cpu-used','2'],
)
ani.save(OUTPUT_FILE, writer=writer, dpi=DPI)
print(f"Saved → {OUTPUT_FILE}")

