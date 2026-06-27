import numpy as np
import matplotlib
matplotlib.use('Agg')
import math
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
import matplotlib.animation as animation
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap
import astropy.units as u
import os
import cg_plot_fn as cg
import cg_draw_fn as cgd 
import character_plot_fn as char
import TRAJECTRY_pcle_sim as pcle


rng = np.random.default_rng(42)

FILE_NAME  = "route2_animation_against.webm"
OUTPUT_FOLDER = 'CG'
OUTPUT_FILE = os.path.join(OUTPUT_FOLDER, FILE_NAME)


z_order_max = 5
DPI = 100
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc,_ = cg.make_hex_scene(
    IMG_W=1280, IMG_H=720, HEX_R=22, DPI=DPI, hex_index = False, z_order_max = z_order_max)

sigma_color = 0.03


row_boundary =  13
sigma_color = 0.02
color_set = ['#2e2c2b', '#5a4c48', '#a2758b', '#161514']##wall, desk, surface, owner
# ── DESK COLORS ─────────────────────────────────────────────────────────────
select_DESK = cg.select_mask(cg.draw_block((row_boundary, (0, 25)), 22), hex_rc_arr)#[row > row_boundary for row, col in hex_rc_arr]
DESK_colors = cg.select_normal_color(select_DESK, cg.hex_to_rgb(color_set[1]), np.ones(3)*sigma_color)

# ── SURFACE COLORS ─────────────────────────────────────────────────────────
select_SURFACE = cg.select_mask(cg.draw_block((row_boundary, (0, 25)), row_boundary), hex_rc_arr)
SURFACE_colors = cg.select_normal_color(select_SURFACE, cg.hex_to_rgb(color_set[2]), np.ones(3)*sigma_color)

# ── WALL COLORS ─────────────────────────────────────────────────────────
select_WALL = ~(np.array(select_SURFACE) + np.array(select_DESK))
WALL_colors = cg.select_normal_color(select_WALL, cg.hex_to_rgb(color_set[0]), np.ones(3)*sigma_color)
hex_colors[select_WALL] = WALL_colors

crack_paths = cg.random_walks((row_boundary, 22), 5, hex_rc_arr, down_weight=2, left_weight=10, right_weight=0, up_weight=0, seed=42)
all_crack_paths =  [item for sublist in crack_paths for item in sublist]
select_all_crack_paths = cg.select_mask(all_crack_paths, hex_rc_arr)
all_crack_paths_colors = cg.select_normal_color(select_all_crack_paths, cg.hex_to_rgb(color_set[1]), np.ones(3)*sigma_color*5)
    
# ── CHARACTER1 COLORS ─────────────────────────────────────────────────────────────
    
location, start, n = (4,7), 'head', 2
head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_hair, right_hair,  left_albow_start, right_albow_start= char.draw_manager(location[0], location[1], n = n, start = start)
total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm+left_hair+ right_hair


left_forearm = cg.draw_slope_0p5_diagonal(left_albow_start[0], left_albow_start[1], left_albow_start[0]+1, left_down= False, 
                                     right_down=True , left_up= False, right_up=False)
left_hand = cg.horizontal_lines([(max(left_forearm, key=lambda x: x[0])[0], 
                                          (max(left_forearm, key=lambda x: x[0])[1]+1, max(left_forearm, key=lambda x: x[0])[1])
                                         )])
select_character = cg.select_mask(total_body, hex_rc_arr)


char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#1bbab5"), np.ones(3)*sigma_color*3)
hex_colors[select_character] = char_colors

select_LIMB = cg.select_mask(left_forearm+left_hand, hex_rc_arr)
LIMB_colors = cg.select_normal_color(select_LIMB, cg.hex_to_rgb("#00fff7"), np.ones(3)*sigma_color*2)

hex_colors[select_DESK] = DESK_colors

hex_colors[select_all_crack_paths] = all_crack_paths_colors
hex_colors[select_SURFACE] = SURFACE_colors
hex_colors[select_LIMB] = LIMB_colors
        
bkgd_only_colors = hex_colors.copy()  # snapshot: pure BKGD_COLOR before white mask\



def draw_characters(hex_colors, CHAR1_loc, CHAR2_loc, n_CHAR1, n_CHAR2):
    """Paint both characters (body + arms + forearms) at the given column positions."""
    head,neck,body,left_arm, right_arm,pelvis,thigh,sk_region, left_albow_start, right_albow_start= char.draw_deliverer(
        CHAR2_loc[0],CHAR2_loc[1], 
        n = n_CHAR2, 
        start = 'head')
    total_body = head+neck+body+pelvis+thigh+sk_region+left_arm+right_arm
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]+n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+n))])

    total_body+=left_forearm
    total_body+=right_forearm
    select_CHAR2 = cg.select_mask(total_body, hex_rc_arr)


    CHAR2_colors = cg.select_normal_color(select_CHAR2, cg.hex_to_rgb("#f1e975"), np.ones(3)*sigma_color)
    hex_colors[select_CHAR2] = CHAR2_colors
    
  
    select_CHAR1= cg.select_mask(cg.hex_neighbours_n(CHAR1_loc[0], CHAR1_loc[1], n=n_CHAR1, 
                                             keep_origin = False, return_frontier=True)[-1]+
                             cg.draw_block((CHAR1_loc[0]+2, 
                                        (CHAR1_loc[1]-1, CHAR1_loc[1]+1)
                                            ),22)
                             , hex_rc_arr)
    CHAR1_colors = cg.select_normal_color(select_CHAR1, cg.hex_to_rgb('#ff0000'  ) , np.ones(3)*sigma_color)
    hex_colors[select_CHAR1] = CHAR1_colors
    
    CHAR1_ARM = cg.draw_block((CHAR1_loc[0] + 4, (CHAR1_loc[1],CHAR1_loc[1]) ),CHAR1_loc[0] + 10)
     
    select_CHAR1_ARM = cg.select_mask(CHAR1_ARM, hex_rc_arr)
    
    hex_colors[select_CHAR1_ARM]  = cg.select_normal_color(select_CHAR1_ARM,  cg.hex_to_rgb('#8d2403'), np.ones(3) * sigma_color * 3)
    
    return hex_colors

BKGD_COLOR = '#360202' 
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color*3)  
base_hex_colors = hex_colors.copy()
CHAR1_loc_row = 9# = (9, 5)
#CHAR2_loc = (CHAR1_loc[0]-3,CHAR1_loc[1])
n_CHAR1 = 2
n_CHAR2= 2
#draw_characters(hex_colors, CHAR1_loc, CHAR2_loc, n_CHAR1, n_CHAR2)    
CHAR_col_step = 2
BORDER_LINE = -10
n_snapshots = int(cg.get_number_of_terms(40 , BORDER_LINE, diff=CHAR_col_step)) +2

def update(snapshot):
    current_hex_colors = base_hex_colors.copy()
        
    sweep_col = int(BORDER_LINE + snapshot * CHAR_col_step)
    CHAR1_loc = (CHAR1_loc_row, sweep_col)
    CHAR2_loc = (CHAR1_loc_row-3, sweep_col)
    
    print(CHAR1_loc, CHAR2_loc)
    
    # restore unmasked cols to pure BKGD_COLOR (pre-white snapshot)
    select_unmasked = [BORDER_LINE < c <= sweep_col for (r, c) in hex_rc_arr]
    current_hex_colors[select_unmasked] = bkgd_only_colors[select_unmasked]

    current_hex_colors = draw_characters(current_hex_colors, CHAR1_loc, CHAR2_loc, n_CHAR1, n_CHAR2)    

    pc.set_facecolor(current_hex_colors)
    
 
    return (pc,)
    

total_seconds = 10.0
 
# FPS [1/time] = total_frames / total_seconds
FPS = (n_snapshots / (total_seconds * u.s))
time_gap = ((1 / FPS).to(u.ms)).value
 
ani = animation.FuncAnimation(fig, update, frames=int(n_snapshots),
                               interval=time_gap, blit=False)
 

# ── SAVE ──────────────────────────────────────────────────────────────────────


print(f"Encoding {OUTPUT_FILE} ...")
writer = animation.FFMpegWriter(
    fps=float(FPS.value), codec='libvpx-vp9',
    extra_args=['-b:v', '0', '-crf', '33', '-deadline', 'good', '-cpu-used', '2'],
)
ani.save(OUTPUT_FILE, writer=writer, dpi=DPI)
print(f"Saved → {OUTPUT_FILE}")
