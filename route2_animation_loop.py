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
cg_time = '001'
cg_name = 'loop_animation_'+cg_time+'.'+DOC
CHAR_COLOR = '#bdbc1c'

    
BKGD_COLOR = '#360202' 
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color*3)  
bkgd_only_colors = hex_colors.copy()  # snapshot: pure BKGD_COLOR before white mask\


BORDER_LINE = 17
select_RIGHT = [c> BORDER_LINE for (r,c) in hex_rc_arr]
RIGHT_colors = cg.select_normal_color(select_RIGHT, cg.hex_to_rgb('#ffffff' ) , np.ones(3)*sigma_color*3)
hex_colors[select_RIGHT] = RIGHT_colors

base_hex_colors = hex_colors.copy()

pc = PatchCollection(patches, facecolor=base_hex_colors,
                     edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max - 1)
ax.add_collection(pc)

def draw_characters(hex_colors, LEFT_CHAR_loc, RIGHT_CHAR_loc, ARM = True):
    """Paint both characters (body + arms + forearms) at the given column positions."""

    if ARM== True:
        select_LEFT_CHAR= cg.select_mask(cg.hex_neighbours_n(LEFT_CHAR_loc[0], LEFT_CHAR_loc[1], n=2, 
                                                 keep_origin = False, return_frontier=True)[-1]+
                                 cg.draw_block((LEFT_CHAR_loc[0]+2, 
                                            (LEFT_CHAR_loc[1]-1, LEFT_CHAR_loc[1]+1)
                                                ),22)
                                 , hex_rc_arr)
        LEFT_CHAR_colors = cg.select_normal_color(select_LEFT_CHAR, cg.hex_to_rgb("#ffdcf4") , np.ones(3)*sigma_color*3)
        hex_colors[select_LEFT_CHAR] = LEFT_CHAR_colors
            
        select_RIGHT_CHAR= cg.select_mask(cg.hex_neighbours_n(RIGHT_CHAR_loc[0], RIGHT_CHAR_loc[1], n=2, 
                                                         keep_origin = False, return_frontier=True)[-1]+
                                          cg.draw_block((RIGHT_CHAR_loc[0]+2, 
                                                    (RIGHT_CHAR_loc[1]-1, RIGHT_CHAR_loc[1]+1)
                                                        ),22) 
                                         , hex_rc_arr)
        RIGHT_CHAR_colors = cg.select_normal_color(select_RIGHT_CHAR, cg.hex_to_rgb("#05344d") , np.ones(3)*sigma_color*3)
        hex_colors[select_RIGHT_CHAR] = RIGHT_CHAR_colors
        
        LEFT_ARM = cg.draw_slope_1p5_diagonal(LEFT_CHAR_loc[0]+4, LEFT_CHAR_loc[1], LEFT_CHAR_loc[0]+6,
                                                                      left_down=False, right_down=True , left_up=False, right_up=False )+cg.draw_slope_1p5_diagonal(LEFT_CHAR_loc[0]+4, LEFT_CHAR_loc[1]-1, LEFT_CHAR_loc[0]+6,
                                                                          left_down=False, right_down=True , left_up=False, right_up=False )
            
        RIGHT_ARM = cg.draw_slope_1p5_diagonal(RIGHT_CHAR_loc[0]+4, RIGHT_CHAR_loc[1], RIGHT_CHAR_loc[0]+6,
                                                                          left_down=True , right_down= False, left_up=False, right_up=False )+cg.draw_slope_1p5_diagonal(RIGHT_CHAR_loc[0]+4, RIGHT_CHAR_loc[1]+1, RIGHT_CHAR_loc[0]+6,
                                                                          left_down=True , right_down= False, left_up=False, right_up=False )
            
        select_LEFT_ARM = cg.select_mask(LEFT_ARM, hex_rc_arr)
        select_RIGHT_ARM = cg.select_mask(RIGHT_ARM, hex_rc_arr)
        
        LEFT_ARM_colors = cg.select_normal_color(select_LEFT_ARM, cg.hex_to_rgb("#0981c4" ) , np.ones(3)*sigma_color*3)
        RIGHT_ARM_colors = cg.select_normal_color(select_RIGHT_ARM, cg.hex_to_rgb("#eb2a7a") , np.ones(3)*sigma_color*3)
        hex_colors[select_LEFT_ARM] = LEFT_ARM_colors
        hex_colors[select_RIGHT_ARM] = RIGHT_ARM_colors
        
        LEFT_ELBOW_row =max(r for r, c in LEFT_ARM)
        RIGHT_ELBOW_row =max(r for r, c in RIGHT_ARM)
        
        LEFT_ELBOW = (LEFT_ELBOW_row, max(c for r, c in LEFT_ARM if r ==LEFT_ELBOW_row))
        RIGHT_ELBOW = (RIGHT_ELBOW_row, min(c for r, c in RIGHT_ARM if r ==RIGHT_ELBOW_row))
        
        select_LEFT_FOREARM = cg.select_mask(cg.draw_slope_0p5_diagonal(LEFT_ELBOW[0], LEFT_ELBOW[1], LEFT_ELBOW[0]-2,
                                                                      left_down=False, right_down= False, left_up=False, right_up=True  )
                                      , hex_rc_arr)
        select_RIGHT_FOREARM = cg.select_mask(cg.draw_slope_0p5_diagonal(RIGHT_ELBOW[0], RIGHT_ELBOW[1], RIGHT_ELBOW[0]-2,
                                                                      left_down=False, right_down= False, left_up=True, right_up= False)
                                       , hex_rc_arr)
        LEFT_FOREARM_colors = cg.select_normal_color(select_LEFT_FOREARM, cg.hex_to_rgb( "#eb2a7a") , np.ones(3)*sigma_color*3)
        RIGHT_FOREARM_colors = cg.select_normal_color(select_RIGHT_FOREARM, cg.hex_to_rgb("#0981c4" ) , np.ones(3)*sigma_color*3)
        hex_colors[select_LEFT_FOREARM] = LEFT_FOREARM_colors
        hex_colors[select_RIGHT_FOREARM] = RIGHT_FOREARM_colors
    else:
        
        select_LEFT_CHAR= cg.select_mask(cg.hex_neighbours_n(LEFT_CHAR_loc[0], LEFT_CHAR_loc[1], n=2, 
                                                 keep_origin = False, return_frontier=True)[-1]+
                                 cg.draw_block((LEFT_CHAR_loc[0]+2, 
                                            (LEFT_CHAR_loc[1]-1, LEFT_CHAR_loc[1]+1)
                                                ),22)
                                 , hex_rc_arr)
        LEFT_CHAR_colors = cg.select_normal_color(select_LEFT_CHAR, cg.hex_to_rgb("#ffbf00") , np.ones(3)*sigma_color*3)
        hex_colors[select_LEFT_CHAR] = LEFT_CHAR_colors
            
        select_RIGHT_CHAR= cg.select_mask(cg.hex_neighbours_n(RIGHT_CHAR_loc[0], RIGHT_CHAR_loc[1], n=2, 
                                                         keep_origin = False, return_frontier=True)[-1]+
                                          cg.draw_block((RIGHT_CHAR_loc[0]+2, 
                                                    (RIGHT_CHAR_loc[1]-1, RIGHT_CHAR_loc[1]+1)
                                                        ),22) 
                                         , hex_rc_arr)
        RIGHT_CHAR_colors = cg.select_normal_color(select_RIGHT_CHAR, cg.hex_to_rgb("#ffbf00") , np.ones(3)*sigma_color*3)
        hex_colors[select_RIGHT_CHAR] = RIGHT_CHAR_colors
        
        LEFT_ARM = cg.draw_block((LEFT_CHAR_loc[0] + 4, (LEFT_CHAR_loc[1],LEFT_CHAR_loc[1]) ),LEFT_CHAR_loc[0] + 10)
        RIGHT_ARM = cg.draw_block((RIGHT_CHAR_loc[0] + 4, (RIGHT_CHAR_loc[1],RIGHT_CHAR_loc[1]) ),RIGHT_CHAR_loc[0] + 10)
        
        select_LEFT_ARM = cg.select_mask(LEFT_ARM, hex_rc_arr)
        select_RIGHT_ARM = cg.select_mask(RIGHT_ARM, hex_rc_arr)

        hex_colors[select_LEFT_ARM]  = cg.select_normal_color(select_LEFT_ARM,  cg.hex_to_rgb("#ff4500"), np.ones(3) * sigma_color * 3)
        hex_colors[select_RIGHT_ARM] = cg.select_normal_color(select_RIGHT_ARM, cg.hex_to_rgb("#ff4500"), np.ones(3) * sigma_color * 3)
        

    return hex_colors


def draw_loop(n):
    """Return (select_LEFT_LOOP, select_RIGHT_LOOP) boolean masks for a given n."""
    LOOP = (
        cg.hex_neighbours_n(LOOP_loc[0], LOOP_loc[1], n=n,
                            keep_origin=False, return_frontier=True)[-1] +
        cg.draw_slope_0p5_diagonal(LOOP_loc[0] - n, LOOP_loc[1], LOOP_loc[0] - n - 2,
                                   left_down=False, right_down=False, left_up=False, right_up=True) +
        cg.draw_slope_0p5_diagonal(LOOP_loc[0] - n, LOOP_loc[1], LOOP_loc[0] - n + 2,
                                   left_down=False, right_down=True, left_up=False, right_up=False) +
        cg.draw_slope_0p5_diagonal(LOOP_loc[0] + n, LOOP_loc[1] + 1, LOOP_loc[0] + n - 2,
                                   left_down=False, right_down=False, left_up=True, right_up=False) +
        cg.draw_slope_0p5_diagonal(LOOP_loc[0] + n, LOOP_loc[1] + 1, LOOP_loc[0] + n + 2,
                                   left_down=True, right_down=False, left_up=False, right_up=False)
    )
    LEFT_LOOP = [(r, c) for (r, c) in LOOP if c <= BORDER_LINE]
    RIGHT_LOOP = [(r, c) for (r, c) in LOOP if c > BORDER_LINE]
    return (cg.select_mask(LEFT_LOOP, hex_rc_arr),
            cg.select_mask(RIGHT_LOOP, hex_rc_arr))


def get_midpoints(r, c, n):
    LOOP = cg.hex_neighbours_n(r, c, n=n, keep_origin=False, return_frontier=True)[-1]
    top_row = r - n
    bot_row = r + n
    return [
        (top_row, (min(c2 for r2,c2 in LOOP if r2==top_row) + max(c2 for r2,c2 in LOOP if r2==top_row))//2),
        ((top_row+r)//2, min(c2 for r2,c2 in LOOP if r2==(top_row+r)//2)),
        ((top_row+r)//2, max(c2 for r2,c2 in LOOP if r2==(top_row+r)//2)),
        ((bot_row+r)//2, min(c2 for r2,c2 in LOOP if r2==(bot_row+r)//2)),
        ((bot_row+r)//2, max(c2 for r2,c2 in LOOP if r2==(bot_row+r)//2)),
        (bot_row, (min(c2 for r2,c2 in LOOP if r2==bot_row) + max(c2 for r2,c2 in LOOP if r2==bot_row))//2),
    ]



# ── ANIMATION PARAMETERS ──────────────────────────────────────────────────────
LOOP_loc = (11, 17)
LOOP_n_start = 7   # starting size
LOOP_n_step = 2    # shrink by this each frame
N_treelevel= 12

# build all frames upfront
# each frame is a list of (r, c, n) hexes to draw
def build_frames():
    frames = []
    frame_depths = []

    def recurse(hexes, n, depth):
        for current_n in range(n, -1, -1):
            frames.append([(r, c, current_n) for (r, c) in hexes])
            frame_depths.append(depth)

        min_c = min(c for (r, c) in hexes)
        for d in range(1, 34 - min_c + 1):
            frames.append([(r, c + d, 0) for (r, c) in hexes])
            frame_depths.append(-1)  # marker: no repeat

        if n // 2 >= 1:
            next_hexes = [mp for (r, c) in hexes for mp in get_midpoints(r, c, n)] + \
                         [(r, c) for (r, c) in hexes]
            recurse(next_hexes, n // 2, depth + 1)

    recurse([LOOP_loc], N_treelevel, 0)

    expanded_frames = []
    for i, f in enumerate(frames):
        if frame_depths[i] == -1:
            expanded_frames.append(f)
        else:
            repeats = 2 ** frame_depths[i]
            expanded_frames += [f] * repeats

    return expanded_frames



frames = build_frames()

LEFT_CHAR_loc_col_start = 5 
RIGHT_CHAR_loc_col_start = 29 

CHAR_loc_row = 9
CHAR_col_step = 2  # characters move 2 cols toward border each frame

# Frame 0 = n=7, frame 1 = n=5, ..., last frame = n=1, then one "gone" frame
loop_sizes = list(range(LOOP_n_start, -1, -LOOP_n_step))  # [7, 5, 3, 1]
loop_snapshots = cg.get_number_of_terms(loop_sizes[0] , loop_sizes[-1], diff=LOOP_n_step) # +1 for the "loop gone" frame
char_snapshots = cg.get_number_of_terms(BORDER_LINE, LEFT_CHAR_loc_col_start, diff=CHAR_col_step) 
forward_snapshots = math.ceil(cg.get_number_of_terms(36, BORDER_LINE, diff=CHAR_col_step) )
print('loop_snapshots', loop_snapshots)
print('char_snapshots', char_snapshots)
print('forward_snapshotsforward_snapshots', forward_snapshots)



PHASE1_REPEAT = 3  # each phase1 frame stays this many ticks longer
TRAJ_SPEED = 15
PHSAE1_END = char_snapshots*PHASE1_REPEAT
PHSAE2_END = PHSAE1_END + 5
PHSAE3_END = PHSAE2_END+forward_snapshots
PHSAE4_END = PHSAE3_END+len(frames)

PHSAE5_END = PHSAE4_END+5

n_snapshots = PHSAE5_END

def update(snapshot):
    current_hex_colors = base_hex_colors.copy()
    if snapshot < PHSAE1_END:
        phase1_snapshot = snapshot // PHASE1_REPEAT
        
        # ── Characters move toward border by CHAR_col_step each frame ─────────────
        left_col  = min(LEFT_CHAR_loc_col_start  + phase1_snapshot * CHAR_col_step, BORDER_LINE)
        right_col = max(RIGHT_CHAR_loc_col_start - phase1_snapshot * CHAR_col_step, BORDER_LINE)
        
        LEFT_CHAR_loc = (CHAR_loc_row, left_col)
        RIGHT_CHAR_loc = (CHAR_loc_row, right_col)

        colors = draw_characters(current_hex_colors, LEFT_CHAR_loc, RIGHT_CHAR_loc, ARM = True)


        if phase1_snapshot  < loop_snapshots:
            n = max(0, loop_sizes[phase1_snapshot])
            select_LEFT_LOOP, select_RIGHT_LOOP = draw_loop(n)

            LEFT_LOOP_colors = cg.select_normal_color(select_LEFT_LOOP, cg.hex_to_rgb('#ffe500' ) , np.ones(3)*sigma_color*3)
            RIGHT_LOOP_colors = cg.select_normal_color(select_RIGHT_LOOP, cg.hex_to_rgb('#6900d1' ) , np.ones(3)*sigma_color*3)

            current_hex_colors[select_LEFT_LOOP] = LEFT_LOOP_colors
            current_hex_colors[select_RIGHT_LOOP] = RIGHT_LOOP_colors

       
        pc.set_facecolor(current_hex_colors)
    
    if snapshot >= PHSAE1_END and snapshot < PHSAE2_END:
        LEFT_CHAR_loc = (CHAR_loc_row, BORDER_LINE)
        RIGHT_CHAR_loc = (CHAR_loc_row, BORDER_LINE)

        current_hex_colors = draw_characters(current_hex_colors, LEFT_CHAR_loc, RIGHT_CHAR_loc, ARM = False)
        pc.set_facecolor(current_hex_colors)

        
        
    if snapshot >= PHSAE2_END and snapshot< PHSAE3_END:
        current_snapshot = snapshot - PHSAE2_END
        sweep_col = int(BORDER_LINE + current_snapshot * CHAR_col_step)
        LEFT_CHAR_loc = (CHAR_loc_row, sweep_col)
        RIGHT_CHAR_loc = (CHAR_loc_row, sweep_col)
        
        print(LEFT_CHAR_loc, RIGHT_CHAR_loc)
        
        # restore unmasked cols to pure BKGD_COLOR (pre-white snapshot)
        select_unmasked = [BORDER_LINE < c <= sweep_col for (r, c) in hex_rc_arr]
        current_hex_colors[select_unmasked] = bkgd_only_colors[select_unmasked]

        current_hex_colors = draw_characters(current_hex_colors, LEFT_CHAR_loc, RIGHT_CHAR_loc, ARM = False)
        pc.set_facecolor(current_hex_colors)
    
    if snapshot >= PHSAE3_END and snapshot < PHSAE4_END:
        current_hex_colors = bkgd_only_colors.copy()
        current_snapshot =int(snapshot-PHSAE3_END)

        for (r, c, n) in frames[current_snapshot]:
            if n != 0:
                LOOP = cg.hex_neighbours_n(r, c, n=n, keep_origin=False, return_frontier=True)[-1]
                select_LOOP = cg.select_mask(LOOP, hex_rc_arr)
                current_hex_colors[select_LOOP] = cg.select_normal_color(
                    select_LOOP, cg.hex_to_rgb("#ffbf00"), np.ones(3) * sigma_color * 3
                )
            else:
                select_DOT = cg.select_mask([(r, c)], hex_rc_arr)
                current_hex_colors[select_DOT] = cg.select_normal_color(
                    select_DOT, cg.hex_to_rgb("#ffbf00"), np.ones(3) * sigma_color * 3
                )

        pc.set_facecolor(current_hex_colors)
    
    
    '''
    if snapshot >= PHSAE3_END and snapshot< PHSAE4_END:# recursion
        current_hex_colors =bkgd_only_colors.copy()
        current_snapshot = int(snapshot-PHSAE3_END)
        #print(current_snapshot)
        for (r, c, n) in frames[current_snapshot]:
            LOOP = cg.hex_neighbours_n(r, c, n=n, keep_origin=False, return_frontier=True)[-1]
            select_LOOP = cg.select_mask(LOOP, hex_rc_arr)
            current_hex_colors[select_LOOP] = cg.select_normal_color(select_LOOP, cg.hex_to_rgb("#ffbf00") , np.ones(3)*sigma_color*3)
        pc.set_facecolor(current_hex_colors)
    '''
    if snapshot >= PHSAE4_END and snapshot < PHSAE5_END:
        current_hex_colors = bkgd_only_colors.copy()
        pc.set_facecolor(current_hex_colors)

        
    return (pc,)
 
#output_file="last_scene.webm"
total_seconds = 40.0
 
# FPS [1/time] = total_frames / total_seconds
FPS = (n_snapshots / (total_seconds * u.s))
time_gap = ((1 / FPS).to(u.ms)).value
 
ani = animation.FuncAnimation(fig, update, frames=int(n_snapshots),
                               interval=time_gap, blit=False)
 
# ── SAVE ──────────────────────────────────────────────────────────────────────
OUTPUT_FOLDER = 'CG'
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
OUTPUT_FILE   = os.path.join(OUTPUT_FOLDER, 'route2_animation_loop.webm')

print(f"Encoding {OUTPUT_FILE} ...")
writer = animation.FFMpegWriter(
    fps=float(FPS.value), codec='libvpx-vp9',
    extra_args=['-b:v', '0', '-crf', '33', '-deadline', 'good', '-cpu-used', '2'],
)
ani.save(OUTPUT_FILE, writer=writer, dpi=DPI)
print(f"Saved → {OUTPUT_FILE}")