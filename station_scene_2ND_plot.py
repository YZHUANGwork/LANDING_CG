import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap
import cg_plot_fn as cg
import character_plot_fn as char
import cg_draw_fn as cgd 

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


cg_time = "2nd_007"

cg_name ='station_scene_'+cg_time+'.'+DOC
print(cg_time, cg_name)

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
    
    
    
if cg_time == "2nd_005" or cg_time == "2nd_006" or cg_time == "2nd_007":
    
    hex_colors[select_character] = char_colors
    hex_colors[select_DESK] = DESK_colors
    hex_colors[select_all_crack_paths] = all_crack_paths_colors
    hex_colors[select_SURFACE] = SURFACE_colors
    
    
    hex_colors[select_LIMB] = LIMB_colors
    
    if cg_time == "2nd_006":
        char2_loc = (11,20)
        n=2
        head,neck,body,left_arm, right_arm,pelvis,thigh,sk_region, left_albow_start, right_albow_start= char.draw_deliverer(char2_loc[0],
                                                                                                                            char2_loc[1], 
                                                                                                                            n = n, 
                                                                                                                            start = 'head')
        total_body = head+neck+body+pelvis+thigh+sk_region+left_arm+right_arm
        left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]+n))])
        right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]-n))])

        total_body+=left_forearm
        total_body+=right_forearm
        select_character = cg.select_mask(total_body, hex_rc_arr)


        char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#f1e975"), np.ones(3)*sigma_color)
        hex_colors[select_character] = char_colors
        hex_colors[select_LIMB] = LIMB_colors
    
    if cg_time == "2nd_007":
        select_HIVE = cg.select_mask(cg.hex_neighbours_n(location[0]+3,location[1], n=4, keep_origin = True), hex_rc_arr)
        select_TUNNEL = ~select_HIVE
        TUNNEL_colors = cg.select_normal_color(select_TUNNEL, [0,0,0], np.ones(3)*sigma_color)

        hex_colors[select_TUNNEL] = TUNNEL_colors 
    
else:    
    if cg_time == "2nd_001":
        main_char_loc, main_char_start, main_char_n = (15, 18), 'head', 3
        main_char_color = '#000000'
        char2_loc = (9,18)
    
    if cg_time == "2nd_002":
        main_char_loc, main_char_start, main_char_n = (9, 18), 'head', 6
        main_char_color = '#b20000'
        char2_loc = (9,18)
    
    if cg_time == "2nd_003":
        main_char_loc, main_char_start, main_char_n = (15, 18), 'head', 3
        main_char_color = '#841818'
        char2_loc = (9,30)
        
    if cg_time == "2nd_004":

        main_char_loc, main_char_start, main_char_n = (3, 27), 'head', 2
        main_char_color = '#841818'
        char2_loc = (9,30)
        
        
    hex_colors[select_character] = char_colors
    hex_colors[select_DESK] = DESK_colors
    hex_colors[select_all_crack_paths] = all_crack_paths_colors
    hex_colors[select_SURFACE] = SURFACE_colors
    
    # ── CHARACTER COLORS ─────────────────────────────────────────────────────────────
    
    n=2
    head,neck,body,left_arm, right_arm,pelvis,thigh,sk_region, left_albow_start, right_albow_start= char.draw_deliverer(char2_loc[0],
                                                                                                                        char2_loc[1], 
                                                                                                                        n = n, 
                                                                                                                        start = 'head')
    total_body = head+neck+body+pelvis+thigh+sk_region+left_arm+right_arm
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+n))])

    total_body+=left_forearm
    total_body+=right_forearm
    select_character = cg.select_mask(total_body, hex_rc_arr)


    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#f1e975"), np.ones(3)*sigma_color)
    hex_colors[select_character] = char_colors
    hex_colors[select_LIMB] = LIMB_colors

    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(main_char_loc[0], main_char_loc[1], n = main_char_n, start = main_char_start)
    total_body_main_char =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm


    left_forearm = cg.draw_slope_0p5_diagonal(left_albow_start[0], left_albow_start[1], left_albow_start[0]+n, left_down= False, 
                                             right_down=True , left_up= False , right_up=False)


    right_forearm = cg.draw_slope_0p5_diagonal(right_albow_start[0], right_albow_start[1], right_albow_start[0]+n, left_down=True , 
                                         right_down=False, left_up= False , right_up=False)
    total_body_main_char+=left_forearm
    total_body_main_char+=right_forearm
    select_main_char = cg.select_mask(total_body_main_char, hex_rc_arr)
    main_char_colors = cg.select_normal_color(select_main_char, cg.hex_to_rgb(main_char_color), np.ones(3)*sigma_color*3)

    hex_colors[select_main_char] = main_char_colors

    if cg_time == "2nd_004":
        
        hex_colors[select_DESK] = DESK_colors
        hex_colors[select_all_crack_paths] = all_crack_paths_colors
        hex_colors[select_SURFACE] = SURFACE_colors
    
        hex_colors[select_character] = char_colors
        hex_colors[select_LIMB] = LIMB_colors


# ── FIGURE ────────────────────────────────────────────────────────────────────
pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)


plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')