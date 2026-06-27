import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap
import astropy.units as u
import os

import cg_plot_fn as cg
import cg_draw_fn as cgd 
import character_plot_fn as char

rng = np.random.default_rng(42)
FILE_NAME  = "end3_animation.webm"
OUTPUT_FOLDER = 'CG'
OUTPUT_FILE = os.path.join(OUTPUT_FOLDER, FILE_NAME)
#OUTPUT_FILE = 'end3_animation.webm'
print(f"Encoding {OUTPUT_FILE} ...")

DOC = 'png'
if DOC == 'png':
    HEX_INDEX = False
elif DOC == 'pdf':
    HEX_INDEX = True
    
z_order_max = 5
DPI = 100
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc,_ = cg.make_hex_scene(
    IMG_W=1280, IMG_H=720, HEX_R=22, DPI=DPI, hex_index = HEX_INDEX, z_order_max = z_order_max)

sigma_color = 0.03

BKGD_COLOR = "#fefefe"
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color)  



# ── CORE COLORS ─────────────────────────────────────────────────────────
HEX_center = [11, 17]
HEX_n = 9
HEX_FRAME = list(set(cg.hex_neighbours_n(HEX_center[0],HEX_center[1], n=HEX_n, keep_origin = False, return_frontier=True)[-1]+
                     cg.hex_neighbours_n(HEX_center[0],HEX_center[1], n=HEX_n-1, keep_origin = False, return_frontier=True)[-1]+
                     cg.horizontal_lines([(HEX_center[0], (HEX_center[1]-HEX_n, 0)), 
                                          (HEX_center[0]-1, (HEX_center[1]-HEX_n, 0)),
                                          
                                          
                                          (HEX_center[0], (HEX_center[1]+HEX_n, 34)),
                                          (HEX_center[0]+1, (HEX_center[1]+HEX_n, 34))])+
                     cg.draw_block((HEX_center[0]-HEX_n, (HEX_center[1], HEX_center[1]+1)), 0)+
                     cg.draw_block((HEX_center[0]+HEX_n, (HEX_center[1], HEX_center[1]+1)), 22)))

select_HEX = cg.select_mask(HEX_FRAME,hex_rc_arr)
HEX_colors = cg.select_normal_color(select_HEX,  [0,0,0], np.ones(3)*sigma_color)


# ── STAGE LEFT TOP─────────────────────────────────────────────────────────
LEFTTOP_FRAME_r2c ={r: min(c for _, c in HEX_FRAME if _ == r) for r in dict(HEX_FRAME)}
LEFTTOP_regions = [(row, col) for row, col in hex_rc_arr if row < HEX_center[0] and col < LEFTTOP_FRAME_r2c.get(row, -1)]

# ── STAGE RIGHT TOP─────────────────────────────────────────────────────────
RIGHTTOP_FRAME_r2c ={r: max(c for _, c in HEX_FRAME if _ == r) for r in dict(HEX_FRAME)}
RIGHTTOP_regions = [(row, col) for row, col in hex_rc_arr if row <HEX_center[0] and  col > RIGHTTOP_FRAME_r2c.get(row, -1)]

# ── STAGE LEFT BOTTOM─────────────────────────────────────────────────────────
LEFTBOT_FRAME_r2c ={r: min(c for _, c in HEX_FRAME if _ == r) for r in dict(HEX_FRAME)}
LEFTBOT_regions = [(row, col) for row, col in hex_rc_arr if row > HEX_center[0] and  col < LEFTBOT_FRAME_r2c.get(row, -1) ]

# ── STAGE RIGHT BOTTOM─────────────────────────────────────────────────────────
RIGHTBOT_FRAME_r2c ={r: max(c for _, c in HEX_FRAME if _ == r) for r in dict(HEX_FRAME)}
RIGHTBOT_regions = [(row, col) for row, col in hex_rc_arr if row > HEX_center[0] and  col > RIGHTBOT_FRAME_r2c.get(row, -1) ]


# ── LEFT TOP REGION SCENE─────────────────────────────────────────────────────────
start_row = HEX_center[0]//3 
split_col = 4
select_STAGE1_0 = [(row== HEX_center[0]-start_row*2 and col <=split_col and (row, col) in LEFTTOP_regions)
                  for row, col in hex_rc_arr]
STAGE1_0_colors = cg.select_normal_color(select_STAGE1_0, cg.hex_to_rgb("#bac1b8"), np.ones(3)*sigma_color)


select_STAGE1_2 = [(row> HEX_center[0]-start_row*2 and col <=split_col and (row, col) in LEFTTOP_regions)
                 for row, col in hex_rc_arr]

STAGE1_2_colors = cg.select_normal_color(select_STAGE1_2, cg.hex_to_rgb("#dedbbb"), np.ones(3)*sigma_color)

select_STAGE1_3 = [(row== HEX_center[0]-start_row*2-1 and col <=split_col and (row, col) in LEFTTOP_regions)
                  for row, col in hex_rc_arr]
STAGE1_3_colors = cg.select_normal_color(select_STAGE1_3, cg.hex_to_rgb("#ade4ff"), np.ones(3)*sigma_color)


hex_colors[select_STAGE1_0] = STAGE1_0_colors 
hex_colors[select_STAGE1_2] = STAGE1_2_colors 
hex_colors[select_STAGE1_3] = STAGE1_3_colors 

STAGE2_0 =  cg.draw_block((0, (split_col+1, split_col+3)),HEX_center[0])+ cg.draw_block((0, (split_col*2+2, split_col*2+2)),HEX_center[0])
    
select_STAGE2_0 = [(row, col) in STAGE2_0 and (row, col) in LEFTTOP_regions  for row, col in hex_rc_arr]
STAGE2_0_colors = cg.select_normal_color(select_STAGE2_0, cg.hex_to_rgb("#892100"), np.ones(3)*sigma_color)

select_STAGE2_1 = [(row< int(HEX_center[0]-start_row*2.5) and col >=split_col+2 and col <split_col*2+2 
                    and (row, col) in LEFTTOP_regions) or
                   (row> int(HEX_center[0]+start_row*2.5) and col >=34-split_col*2 and col <34-split_col 
                    and (row, col) in RIGHTBOT_regions) 
              for row, col in hex_rc_arr]
STAGE2_1_colors = cg.select_normal_color(select_STAGE2_1, cg.hex_to_rgb("#05286d"), np.ones(3)*sigma_color)

select_STAGE2_2 = [(row>= int(HEX_center[0]-start_row*2.5) and col >=split_col+2 and col <split_col*2+2 
                    and (row, col) in LEFTTOP_regions) or
                   (row<= int(HEX_center[0]+start_row*2.5) and col >=34-split_col*2 and col <34-split_col  
                    and (row, col) in RIGHTBOT_regions)
                 for row, col in hex_rc_arr]

STAGE2_2_colors = cg.select_normal_color(select_STAGE2_2, cg.hex_to_rgb("#0d0d2f"), np.ones(3)*sigma_color)

select_STAGE2_3 = [(row == int(HEX_center[0]-start_row*2.5)-2 and col == split_col*2+2-1
                    and (row, col) in LEFTTOP_regions)
                 for row, col in hex_rc_arr]
STAGE2_3_colors = cg.select_normal_color(select_STAGE2_3, cg.hex_to_rgb("#ffd647"), np.ones(3)*sigma_color)

hex_colors[select_STAGE2_1] = STAGE2_1_colors 
hex_colors[select_STAGE2_2] = STAGE2_2_colors 
hex_colors[select_STAGE2_3] = STAGE2_3_colors 
hex_colors[select_STAGE2_0] = STAGE2_0_colors 


select_STAGE3_1 = [(row>= HEX_center[0]-HEX_n and col >split_col * 2  + (2 - row % 2) and (row, col) in LEFTTOP_regions)
                 for row, col in hex_rc_arr]
STAGE3_1_colors = cg.select_normal_color(select_STAGE3_1, cg.hex_to_rgb( "#bab4dc"), np.ones(3)*sigma_color)

select_STAGE3_2 = [(row == HEX_center[0]-HEX_n-1 and col >split_col * 2  + (3 - row % 2) and (row, col) in LEFTTOP_regions)
                 for row, col in hex_rc_arr]
STAGE3_2_colors = cg.select_normal_color(select_STAGE3_2, cg.hex_to_rgb("#88859a"), np.ones(3)*sigma_color)

hex_colors[select_STAGE3_1] = STAGE3_1_colors 
hex_colors[select_STAGE3_2] = STAGE3_2_colors 


# ── RIGHT TOP REGION SCENE─────────────────────────────────────────────────────────
start_row = HEX_center[0]//4 
split_col = 4

select_STAGE1_1 = [(row>= HEX_center[0]-start_row  and (row, col) in RIGHTTOP_regions) 
              for row, col in hex_rc_arr]
STAGE1_1_colors = cg.select_normal_color(select_STAGE1_1, cg.hex_to_rgb('#7aad7d'), np.ones(3)*sigma_color)

select_STAGE1_2 = [(col <= int(HEX_center[1]+split_col*2.5) and (row, col) in RIGHTTOP_regions) 
              for row, col in hex_rc_arr]
STAGE1_2_colors = cg.select_normal_color(select_STAGE1_2, cg.hex_to_rgb('#e5ffc7' ), np.ones(3)*sigma_color)

STAGE1_3 = cg.hex_neighbours_n(0,34, n=1, keep_origin = False, return_frontier=True)[-1]+cg.hex_neighbours_n(0,34, n=3, keep_origin = False, return_frontier=True)[-1]+cg.hex_neighbours_n(0,34, n=5, keep_origin = False, return_frontier=True)[-1]+cg.hex_neighbours_n(0,34, n=7, keep_origin = False, return_frontier=True)[-1]
    
select_STAGE1_3 = [(row, col) in STAGE1_3 and (row, col) in RIGHTTOP_regions for row, col in hex_rc_arr]
STAGE1_3_colors = cg.select_normal_color(select_STAGE1_3, cg.hex_to_rgb('#ff0000'), np.ones(3)*sigma_color)



hex_colors[select_STAGE1_2] = STAGE1_2_colors 
hex_colors[select_STAGE1_1] = STAGE1_1_colors 
hex_colors[select_STAGE1_3] = STAGE1_3_colors 


# ── RIGHT BOTTOM REGION SCENE─────────────────────────────────────────────────────────
start_row = HEX_center[0]//3 
split_col = 4

select_STAGE1_1 = [ (row< HEX_center[0]+start_row*2 and col >=34-split_col and (row, col) in RIGHTBOT_regions) 
              for row, col in hex_rc_arr]
STAGE1_1_colors = cg.select_normal_color(select_STAGE1_1, cg.hex_to_rgb('#a6867c'), np.ones(3)*sigma_color)


select_STAGE1_2 = [(row== HEX_center[0]+start_row*2 and col >=34-split_col and (row, col) in RIGHTBOT_regions) 
                  for row, col in hex_rc_arr]
STAGE1_2_colors = cg.select_normal_color(select_STAGE1_2, cg.hex_to_rgb("#ade4ff"), np.ones(3)*sigma_color)

select_STAGE1_3 = cg.select_mask(cg.draw_block((HEX_center[0], (32, 34) ),HEX_center[0]+HEX_n), hex_rc_arr)
STAGE1_3_colors = cg.select_normal_color(select_STAGE1_3, cg.hex_to_rgb('#545237'), np.ones(3)*sigma_color)

hex_colors[select_STAGE1_2] = STAGE1_2_colors 
hex_colors[select_STAGE1_1] = STAGE1_1_colors 
hex_colors[select_STAGE1_3] = STAGE1_3_colors 

select_STAGE1_4 = cg.select_mask(cg.horizontal_lines([(22, (34-split_col, 34)), (21, (34-split_col+1, 34))]), hex_rc_arr)
STAGE1_4_colors = cg.select_normal_color(select_STAGE1_4, [0.21, 0.47, 0.20], np.ones(3)*sigma_color)

hex_colors[select_STAGE1_4] = STAGE1_4_colors 


select_STAGE2_1 = [(row> int(HEX_center[0]+start_row*2.5) and col >=34-split_col*2 and col <34-split_col 
                    and (row, col) in RIGHTBOT_regions) 
              for row, col in hex_rc_arr]
STAGE2_1_colors = cg.select_normal_color(select_STAGE2_1, cg.hex_to_rgb("#0d0d2f"), np.ones(3)*sigma_color)

select_STAGE2_2 = [(row<= int(HEX_center[0]+start_row*2.5) and col >=34-split_col*2 and col <34-split_col  
                    and (row, col) in RIGHTBOT_regions)
                 for row, col in hex_rc_arr]
STAGE2_2_colors = cg.select_normal_color(select_STAGE2_2, cg.hex_to_rgb("#495a6b" ), np.ones(3)*sigma_color)

select_STAGE2_3 = cg.select_mask(cg.draw_block((HEX_center[0], (34-split_col-2 ,34-split_col-1) ),HEX_center[0]+start_row*2+1), hex_rc_arr)
STAGE2_3_colors = cg.select_normal_color(select_STAGE2_3, cg.hex_to_rgb( "#ffa15d"), np.ones(3)*sigma_color)

select_STAGE2_4 = cg.select_mask(cg.horizontal_lines([(22,(34-split_col-1, 34-split_col*2)),
                                                     (21, (34-split_col-1, min(34-split_col-1,34-split_col*2+2))),
                                                     (20, (34-split_col-1, min(34-split_col-1,34-split_col*2+3))),
                                                     (19, (34-split_col-1, min(34-split_col-1,34-split_col*2+3)))]), hex_rc_arr)
STAGE2_4_colors = cg.select_normal_color(select_STAGE2_4, cg.hex_to_rgb( "#ff5d18"), np.ones(3)*sigma_color)

hex_colors[select_STAGE2_1] = STAGE2_1_colors 
hex_colors[select_STAGE2_2] = STAGE2_2_colors 
hex_colors[select_STAGE2_3] = STAGE2_3_colors 
hex_colors[select_STAGE2_4] = STAGE2_4_colors 


ROTTEN_color_range = [[0.45 , 0.45 ,0.45], [0.65, 0.65, 0.68]]
DUST_color_range= [[0.55,  0.62 , 0.75], [0.75, 0.80, 0.92]]
FRESH_color_range= [[ 0.85 ,0.88,  0.92 ], [ 1.00,  1.00,  1.00]]
    
select_STAGE3_1 = [(row< int(HEX_center[0]+start_row) and col >=34-split_col*3 and col <34-split_col*2 and (row, col) in RIGHTBOT_regions) 
              for row, col in hex_rc_arr]
STAGE3_1_colors = cg.select_uniform_color(select_STAGE3_1, ROTTEN_color_range[0], ROTTEN_color_range[1])

select_STAGE3_2 = [(row >= int(HEX_center[0]+start_row) and row <= int(HEX_center[0]+start_row*2) and 
                    col >=34-split_col*3 and col <34-split_col*2 and (row, col) in RIGHTBOT_regions) 
              for row, col in hex_rc_arr]
STAGE3_2_colors = cg.select_uniform_color(select_STAGE3_2, DUST_color_range[0], DUST_color_range[1])

select_STAGE3_3 = [(row > int(HEX_center[0]+start_row*2) and 
                    col >=34-split_col*3 and col <34-split_col*2 and (row, col) in RIGHTBOT_regions) 
              for row, col in hex_rc_arr]
STAGE3_3_colors = cg.select_uniform_color(select_STAGE3_3, FRESH_color_range[0], FRESH_color_range[1])

hex_colors[select_STAGE3_1] = STAGE3_1_colors 
hex_colors[select_STAGE3_2] = STAGE3_2_colors 
hex_colors[select_STAGE3_3] = STAGE3_3_colors 
    
select_STAGE4_0 = [(row >HEX_center[0] and col <34-split_col*3 and (row, col) in RIGHTBOT_regions)  for row, col in hex_rc_arr]
FRESH_color_range= [[0.88, 0.55, 0.65], [1, 0.82, 0.85]]
STAGE4_0_colors = cg.select_uniform_color(select_STAGE4_0, FRESH_color_range[0], FRESH_color_range[1])
hex_colors[select_STAGE4_0] = STAGE4_0_colors 


# ── LEFT BOTTOM REGION SCENE─────────────────────────────────────────────────────────
start_row = HEX_center[0]//3 
select_STAGE1_0= [row <=start_row*2+ HEX_center[0] and (row, col) in LEFTBOT_regions for row, col in hex_rc_arr]
STAGE1_0_colors = cg.select_normal_color(select_STAGE1_0, cg.hex_to_rgb( "#e7e2ff"), np.ones(3)*sigma_color)
hex_colors[select_STAGE1_0] = STAGE1_0_colors 
STAGE1_2= cg.horizontal_lines([(start_row*2+ HEX_center[0],(0, HEX_center[1])),
                               (start_row*2+ HEX_center[0]+1, (0, 8)),
                               (start_row*2+ HEX_center[0]+2, (0, 5))])

select_STAGE1_2 = [(row,col) in STAGE1_2 and (row, col) in LEFTBOT_regions for row, col in hex_rc_arr]


STAGE1_2_colors = cg.select_normal_color(select_STAGE1_2, cg.hex_to_rgb("#57113d"), np.ones(3)*sigma_color)
hex_colors[select_STAGE1_2] = STAGE1_2_colors 


# ── STAGE CENTER ─────────────────────────────────────────────────────────

CENTER_regions =  cg.hex_neighbours_n(HEX_center[0],HEX_center[1], n=HEX_n, keep_origin = False, return_frontier=True)[0]


LEFT_CHAR_loc = (HEX_center[0]-4,13)
RIGHT_CHAR_loc = (HEX_center[0]+4,21)

LEFT_CHAR_HEAD  = cg.hex_neighbours_n(LEFT_CHAR_loc[0], LEFT_CHAR_loc[1], n=2, keep_origin = False, return_frontier=True)[-1]
RIGHT_CHAR_HEAD = cg.hex_neighbours_n(RIGHT_CHAR_loc[0], RIGHT_CHAR_loc[1], n=2, keep_origin = False, return_frontier=True)[-1]

LEFT_CHAR_BODY  = cg.draw_block((LEFT_CHAR_loc[0]+2, (LEFT_CHAR_loc[1]-1, LEFT_CHAR_loc[1]+1)),HEX_center[0]+HEX_n)
RIGHT_CHAR_BODY = cg.draw_block((RIGHT_CHAR_loc[0]-2, (RIGHT_CHAR_loc[1]-1, RIGHT_CHAR_loc[1]+1)),HEX_center[0]-HEX_n)


LEFT_ARM = cg.draw_slope_1p5_diagonal(LEFT_CHAR_loc[0]+4, LEFT_CHAR_loc[1], LEFT_CHAR_loc[0]+6,
                                                              left_down=False, right_down=True , left_up=False, right_up=False )+cg.draw_slope_1p5_diagonal(LEFT_CHAR_loc[0]+4, LEFT_CHAR_loc[1]-1, LEFT_CHAR_loc[0]+6,
                                                                  left_down=False, right_down=True , left_up=False, right_up=False )
LEFT_ARM_BACK = cg.draw_slope_0p5_diagonal(LEFT_CHAR_loc[0]+4, LEFT_CHAR_loc[1], HEX_center[0]+HEX_n,
                                                              left_down=True , right_down= False, left_up=False, right_up=False )
RIGHT_ARM = cg.draw_slope_1p5_diagonal(RIGHT_CHAR_loc[0]-4, RIGHT_CHAR_loc[1], RIGHT_CHAR_loc[0]-6,
                                                                  left_down= False, right_down= False, left_up=True , right_up=False )+cg.draw_slope_1p5_diagonal(RIGHT_CHAR_loc[0]-4, RIGHT_CHAR_loc[1]+1, RIGHT_CHAR_loc[0]-6,
                                                                  left_down= False, right_down= False, left_up=True , right_up=False )
RIGHT_ARM_BACK = cg.draw_slope_0p5_diagonal(RIGHT_CHAR_loc[0]-4, RIGHT_CHAR_loc[1], HEX_center[0]-HEX_n,
                                                                  left_down= False, right_down= False, left_up= False, right_up=True  )
LEFT_ARM_BACK_VALID = [(r,c) for r, c in LEFT_ARM_BACK if (r,c) not in LEFT_CHAR_BODY and (r,c) in CENTER_regions]
RIGHT_ARM_BACK_VALID = [(r,c) for r, c in RIGHT_ARM_BACK if (r,c) not in RIGHT_CHAR_BODY and (r,c) in CENTER_regions]

print(LEFT_ARM_BACK, LEFT_ARM_BACK_VALID)
LEFT_ELBOW_row =max(r for r, c in LEFT_ARM)
RIGHT_ELBOW_row =min(r for r, c in RIGHT_ARM)

LEFT_ELBOW = (LEFT_ELBOW_row, max(c for r, c in LEFT_ARM if r ==LEFT_ELBOW_row))
RIGHT_ELBOW = (RIGHT_ELBOW_row, min(c for r, c in RIGHT_ARM if r ==RIGHT_ELBOW_row))

LEFT_FOREARM = cg.draw_slope_0p5_diagonal(LEFT_ELBOW[0], LEFT_ELBOW[1], LEFT_ELBOW[0]-2,
                                                              left_down=False, right_down= False, left_up=False, right_up=True  )

RIGHT_FOREARM = cg.draw_slope_0p5_diagonal(RIGHT_ELBOW[0], RIGHT_ELBOW[1], RIGHT_ELBOW[0]+2,
                                                              left_down=True , right_down= False, left_up=False, right_up= False)

select_BLACK_REGION = cg.select_mask(LEFT_CHAR_HEAD+RIGHT_CHAR_HEAD+
                                     LEFT_ARM+RIGHT_ARM+
                                     LEFT_ARM_BACK_VALID+RIGHT_ARM_BACK_VALID+
                                     LEFT_FOREARM+RIGHT_FOREARM, hex_rc_arr)

select_GREY_REGION = cg.select_mask(LEFT_CHAR_BODY+RIGHT_CHAR_BODY, hex_rc_arr)

GREY_REGION_colors = cg.select_normal_color(select_GREY_REGION, [0.6,0.6,0.6], np.ones(3)*sigma_color)
BLACK_REGION_colors = cg.select_normal_color(select_BLACK_REGION, [0,0,0], np.ones(3)*sigma_color)

hex_colors[select_GREY_REGION] = GREY_REGION_colors
hex_colors[select_BLACK_REGION] = BLACK_REGION_colors

hex_colors[select_HEX] = HEX_colors


paths = cg.random_walks((0, 34), 15, hex_rc_arr, down_weight=10, left_weight=15, right_weight=0, up_weight=3, seed=42)
all_paths =  list(set([item for sublist in paths for item in sublist]))
select_paths =cg.select_mask(all_paths, hex_rc_arr)
path_colors = cg.select_normal_color(select_paths, cg.hex_to_rgb("#ff0000"), np.ones(3)*sigma_color*3)


original_hex_colors = hex_colors.copy()
select_LEFTTOP_region  = cg.select_mask(LEFTTOP_regions,  hex_rc_arr)
select_RIGHTTOP_region = cg.select_mask(RIGHTTOP_regions, hex_rc_arr)
select_RIGHTBOT_region = cg.select_mask(RIGHTBOT_regions, hex_rc_arr)
select_LEFTBOT_region  = cg.select_mask(LEFTBOT_regions,  hex_rc_arr)
select_CENTER_region   = cg.select_mask(CENTER_regions,   hex_rc_arr)


reveal_order = [select_LEFTTOP_region, select_RIGHTTOP_region,
                select_RIGHTBOT_region, select_LEFTBOT_region, select_CENTER_region,
                select_paths]
reveal_colors = [None, None, None, None, None, path_colors]

PHASE_LEN = 10
reveal_end = (len(reveal_order) + 1) * PHASE_LEN
# precompute full diagonal hex list: upper-right (row=0, col=34) to bottom-left
n_snapshots = reveal_end


time_UNIT = 1 * u.s
FPS = (n_snapshots / (15 * time_UNIT))
time_gap = ((1 / FPS).to(u.ms)).value
 
def update(snapshot):
    current_hex = np.zeros_like(hex_colors)  # all black
    
    phase = snapshot // PHASE_LEN
    for i, mask in enumerate(reveal_order[:phase]):# for mask in reveal_order[:phase]:
        current_hex[mask] = original_hex_colors[mask]
                
    pc.set_facecolor(current_hex)
    
    for i, mask in enumerate(reveal_order[:phase]):
        c = reveal_colors[i]
        current_hex[mask] = original_hex_colors[mask] if c is None else c
        
        if snapshot == 5 * PHASE_LEN+2:
            # ── SAVE ──────────────────────────────────────────────────────────────────────    
    
            LAST_FRAME_FILE = OUTPUT_FILE.replace('.webm', '.png').replace('animation', 'scene_006')
            fig.savefig(LAST_FRAME_FILE, dpi=DPI, bbox_inches='tight')
            print(f"Saved last frame → {LAST_FRAME_FILE}")
            
    pc.set_facecolor(current_hex)
    return (pc,)
   
ani = animation.FuncAnimation(fig, update, frames=int(n_snapshots),
                               interval=time_gap, blit=False)
 

writer = animation.FFMpegWriter(
    fps=FPS.value, codec='libvpx-vp9',
    extra_args=['-b:v', '0', '-crf', '33', '-deadline', 'good', '-cpu-used', '2'],
)
ani.save(OUTPUT_FILE, writer=writer, dpi=DPI)
print(f"Saved → {OUTPUT_FILE}")
# ── FIGURE ────────────────────────────────────────────────────────────────────
#pc = PatchCollection(patches, facecolor=hex_colors,
#                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)


#plt.savefig('cg/'+cg_name, dpi=DPI, bbox_inches='tight')
#print('saved')