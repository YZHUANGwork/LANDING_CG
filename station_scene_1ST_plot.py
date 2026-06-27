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


cg_time = "1st_003"

cg_name ='station_scene_'+cg_time+'.'+DOC
print(cg_time, cg_name)


if cg_time == "1st_001":
    row_boundary =  13
    sigma_color = 0.02
    main_char_loc, main_char_start, main_char_n = (15, 25), 'head', 3
    color_set = ['#2e2c2b', '#5a4c48', '#a2758b', '#161514']##wall, desk, surface, owner
    # ── WALL COLORS ─────────────────────────────────────────────────────────────
    select_WALL = [row < row_boundary for row, col in hex_rc_arr]
    WALL_colors = cg.select_normal_color(select_WALL, cg.hex_to_rgb(color_set[0]), np.ones(3)*sigma_color)
    hex_colors[select_WALL] = WALL_colors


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
    
    
    # ── DESK COLORS ─────────────────────────────────────────────────────────────
    select_DESK = [row > row_boundary for row, col in hex_rc_arr]
    DESK_colors = cg.select_normal_color(select_DESK, cg.hex_to_rgb(color_set[1]), np.ones(3)*sigma_color)
    hex_colors[select_DESK] = DESK_colors

    # ── SURFACE COLORS ─────────────────────────────────────────────────────────
    select_SURFACE = [row == row_boundary for row, col in hex_rc_arr]
    SURFACE_colors = cg.select_normal_color(select_SURFACE, cg.hex_to_rgb(color_set[2]), np.ones(3)*sigma_color)
    hex_colors[select_SURFACE] = SURFACE_colors
    
    hex_colors[select_LIMB] = LIMB_colors
    
if cg_time == '1st_002':
    sigma_color = 0.03
    main_char_loc, main_char_start, main_char_n = (15, 25), 'head', 3
    line_1 =20
    line_2 = 8
    # ── WALL1 COLORS ─────────────────────────────────────────────────────────────
    WALL1_width = [0,20]
    WALL1 = cg.draw_block((0, (WALL1_width[0], WALL1_width[1])), line_1)
    select_WALL1= cg.select_mask(WALL1, hex_rc_arr)
    WALL1_colors = cg.select_normal_color(select_WALL1, cg.hex_to_rgb('#232623'), np.ones(3)*sigma_color)
    hex_colors[select_WALL1] = WALL1_colors

    # ── WALL2 COLORS ─────────────────────────────────────────────────────────────
    WALL2_width = [21,34]
    WALL2 = cg.draw_block((0, (WALL2_width[0], WALL2_width[1])), line_2)
    select_WALL2= cg.select_mask(WALL2, hex_rc_arr)
    WALL2_colors = cg.select_normal_color(select_WALL2, cg.hex_to_rgb('#360202'), np.ones(3)*sigma_color)
    hex_colors[select_WALL2] = WALL2_colors

    # ── WALL LINE COLORS ─────────────────────────────────────────────────────────────

    WALLline = cg.draw_block((-1, (20,20)), line_1-2)+cg.draw_block((0, (21,21)), line_1-6)
    select_WALLline= cg.select_mask(WALLline, hex_rc_arr)
    WALLline_colors = cg.select_normal_color(select_WALLline, cg.hex_to_rgb('#a2758b'), np.ones(3)*sigma_color)
    hex_colors[select_WALLline] = WALLline_colors

    # ── outside COLORS ─────────────────────────────────────────────────────────────
    door_height =  3
    door_width = [26,29]
    door = cg.draw_block((door_height, (door_width[0], door_width[1])), line_2)
    select_door = cg.select_mask(door, hex_rc_arr)
    door_colors = cg.select_normal_color(select_door, cg.hex_to_rgb("#fefefe"), np.ones(3)*sigma_color*3)
    #door_colors = [0.99, 0.99, 0.99]

    hex_colors[select_door] = door_colors


    # ── GROUND COLORS ─────────────────────────────────────────────────────────────
    select_GROUND= ~(np.array(select_WALL1)+np.array(select_WALL2)+np.array(select_door)+np.array(select_WALLline))
    GROUND_colors = cg.select_normal_color(select_GROUND, cg.hex_to_rgb('#765850'), np.ones(3)*sigma_color)
    hex_colors[select_GROUND] = GROUND_colors

    # ── CHARACTER COLORS ─────────────────────────────────────────────────────────
    location, start, n = (3,8), 'head', 2
    head,neck,body,left_arm,right_arm,pelvis,thigh,sk_region, left_albow_start, right_albow_start = char.draw_deliverer(
        location[0], location[1], n = n, start = start)
    total_body = head+neck+body+pelvis+thigh+sk_region+left_arm+right_arm
    select_character = cg.select_mask(total_body, hex_rc_arr)
    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#969539"), np.ones(3)*sigma_color*2)
    hex_colors[select_character] = char_colors

    left_forearm = cg.horizontal_lines([(left_albow_start[0], 
                                         (left_albow_start[1]-n, left_albow_start[1])
                                        )])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], 
                                         (right_albow_start[1]-n, right_albow_start[1])
                                        )])
    select_limb = cg.select_mask(left_forearm+right_forearm, hex_rc_arr)
    limb_colors = cg.select_normal_color(select_limb, cg.hex_to_rgb("#dddb48"), np.ones(3)*sigma_color*2)
    hex_colors[select_limb] = limb_colors

    
if cg_time == '1st_003':
    sigma_color = 0.03
    main_char_loc, main_char_start, main_char_n = (15, 25), 'head', 3
    start_row = 5
    end_row = 8
    start_col = (2, 32)
    slope = '1.5'
    left_LINE, right_LINE, start_LINE, end_LINE, entire_region, vertices = cgd.draw_trapezoid(start_row, 
                                                                                              start_col[0], start_col[1], 
                                                                                              end_row, slope = slope)
    
    select_SURFACE =     cg.select_mask(entire_region, hex_rc_arr)
    SURFACE_colors = cg.select_normal_color(select_SURFACE, cg.hex_to_rgb("#f0eafa"), np.ones(3)*sigma_color)
    
    #SWORD = cg.draw_block((0, (0,1)), end_row-1)
    #select_SWORD =     cg.select_mask(SWORD, hex_rc_arr)
    #SWORD_colors = cg.select_normal_color(select_SWORD, cg.hex_to_rgb("#ff00ed"), np.ones(3)*sigma_color*3)
    
    VERTICLE = cg.draw_block((end_row, (vertices[-2][1], vertices[-1][1])), end_row+6)
    select_VERTICLE =     cg.select_mask(VERTICLE, hex_rc_arr)
    VERTICLE_colors = cg.select_normal_color(select_VERTICLE, cg.hex_to_rgb("#cbc7df"), np.ones(3)*sigma_color)
    
    #hex_colors[select_SWORD] = SWORD_colors 
    hex_colors[select_VERTICLE] = VERTICLE_colors 
    hex_colors[select_SURFACE] = SURFACE_colors 
    
    
     
    paths = cg.random_walks(vertices[1], 5, hex_rc_arr, down_weight=2, left_weight=10, right_weight=1, up_weight=1, seed=42)
    all_paths =  [item for sublist in paths for item in sublist]
    #select_path = cg.select_mask(all_paths, hex_rc_arr)
    #path_colors = cg.select_normal_color(select_path, cg.hex_to_rgb("#000000"), np.ones(3)*sigma_color)
    #hex_colors[select_path] = path_colors 
    
    
    _, _, _, _, bound_surface_region, bound_vertices = cgd.draw_trapezoid(start_row-1, start_col[0]+1, start_col[1]+1, 
                                                                                              end_row)
    bound_side_region = cg.draw_block((end_row, (bound_vertices[-2][1], bound_vertices[-1][1])), end_row+6)
    valid_coords_region = list(set(bound_surface_region+bound_side_region))
    valid_paths = [p for p in all_paths if p in valid_coords_region]
    select_valid_path = cg.select_mask(valid_paths, hex_rc_arr)
    valid_path_colors = cg.select_normal_color(select_valid_path, cg.hex_to_rgb("#000000"), np.ones(3)*sigma_color)
    hex_colors[select_valid_path] = valid_path_colors 
    
 
    
if cg_time == '1st_004':
    sigma_color = 0.03
    line_1 =20
    main_char_loc, main_char_start, main_char_n = (15, 17), 'head', 3
    ROTTEN_SAKURA_color_range = [[0.62, 0.38, 0.38], [0.72, 0.48, 0.48]]
    DUST_SAKURA_color_range= [[0.68, 0.58, 0.54], [0.78, 0.68, 0.64]]
    FRESH_SAKURA_color_range= [[0.88, 0.55, 0.65], [1, 0.82, 0.85]]
    FALLING_SAKURA_color_range=[[0.90, 0.72, 0.74], [0.98, 0.84, 0.86]]
    
    select_ROTTEN_SAKURA = [row == line_1 or row == line_1-1 for row, col in hex_rc_arr]
    select_DUST_SAKURA = [row ==line_1-2 for row, col in hex_rc_arr]
    select_FRESH_SAKURA = [row == line_1-3 for row, col in hex_rc_arr]
    
    ROTTEN_SAKURA_colors = cg.select_uniform_color(select_ROTTEN_SAKURA, ROTTEN_SAKURA_color_range[0], ROTTEN_SAKURA_color_range[1])
    DUST_SAKURA_colors = cg.select_uniform_color(select_DUST_SAKURA, DUST_SAKURA_color_range[0], DUST_SAKURA_color_range[1])
    FRESH_SAKURA_colors = cg.select_uniform_color(select_FRESH_SAKURA, FRESH_SAKURA_color_range[0], FRESH_SAKURA_color_range[1])

    select_FALLING_SAKURA = np.zeros(len(hex_rc_arr), dtype=bool)
    select_FALLING_SAKURA[rng.choice(len(hex_rc_arr), size=100, replace=False)] = True
    
    
    # ── OUTSIDE COLORS ─────────────────────────────────────────────────────────────
    door_height =  0
    door_width = [10,24]
    sky_color = "#fefefe"
    door = cg.draw_block((door_height, (door_width[0], door_width[1])), line_1)
    select_outside = cg.select_mask(door, hex_rc_arr)
    outside_colors = cg.select_normal_color(select_outside, cg.hex_to_rgb(sky_color), np.ones(3)*sigma_color)
    
    valid_FALLING_SAKURA = [(r,c) for r, c in np.array(hex_rc_arr)[select_FALLING_SAKURA] if (r,c) in np.array(hex_rc_arr)[select_outside]]
    select_valid_FALLING_SAKURA = cg.select_mask(valid_FALLING_SAKURA, hex_rc_arr)
    FALLING_SAKURA_colors = cg.select_uniform_color(select_valid_FALLING_SAKURA,
                                                    FALLING_SAKURA_color_range[0], FALLING_SAKURA_color_range[1])
    
    
    hex_colors[select_outside] = outside_colors
    hex_colors[select_valid_FALLING_SAKURA] = FALLING_SAKURA_colors
    hex_colors[select_ROTTEN_SAKURA] = ROTTEN_SAKURA_colors 
    hex_colors[select_DUST_SAKURA] = DUST_SAKURA_colors 
    #hex_colors[select_FRESH_SAKURA] = FRESH_SAKURA_colors 
    
    # ── WALL1 COLORS ─────────────────────────────────────────────────────────────
    select_INSIDE= ~np.array(select_outside)
    INSIDE_colors = cg.select_normal_color(select_INSIDE, cg.hex_to_rgb('#360202'), np.ones(3)*sigma_color)
    hex_colors[select_INSIDE] = INSIDE_colors
    
    # ── GROUND COLORS ─────────────────────────────────────────────────────────────
    select_GROUND= [row > line_1  for row, col in hex_rc_arr]
    GROUND_colors = cg.select_normal_color(select_GROUND, cg.hex_to_rgb('#765850'), np.ones(3)*sigma_color)
    hex_colors[select_GROUND] = GROUND_colors
    
    # ── CHARACTER COLORS ─────────────────────────────────────────────────────────────
    n=2
    head,neck,body,left_arm, right_arm,pelvis,thigh,sk_region, left_albow_start, right_albow_start= char.draw_deliverer(16, 3, 
                                                                                                                        n = n, 
                                                                                                                        start = 'thigh')
    total_body = head+neck+body+pelvis+thigh+sk_region+left_arm+right_arm
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+n))])

    total_body+=left_forearm
    total_body+= right_forearm
    select_character = cg.select_mask(total_body, hex_rc_arr)
    


    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#9d9d79"), np.ones(3)*sigma_color)
    hex_colors[select_character] = char_colors
    
    
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_hair, right_hair,  left_albow_start, right_albow_start= char.draw_manager(16, 30, 
                                                                                                                        n = n, 
                                                                                                                        start = 'thigh')
    total_body = head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm+left_hair+ right_hair
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+n))])

    total_body+=left_forearm
    total_body+=right_forearm
    select_character = cg.select_mask(total_body, hex_rc_arr)


    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb( "#698b8a"), np.ones(3)*sigma_color)
    hex_colors[select_character] = char_colors

if cg_time == '1st_005':
    sigma_color = 0.03
    line_1 =7
    main_char_loc, main_char_start, main_char_n = (10, 17), 'head', 2
    
    # ── OUTSIDE COLORS ─────────────────────────────────────────────────────────────
    door_height =  3
    door_width = [14,17]
    sky_color = "#fefefe"
    door = cg.draw_block((door_height, (door_width[0], door_width[1])), line_1)
    select_outside = cg.select_mask(door, hex_rc_arr)
    outside_colors = cg.select_normal_color(select_outside, cg.hex_to_rgb(sky_color), np.ones(3)*sigma_color)
    
    
    hex_colors[select_outside] = outside_colors
    
    # ── WALL1 COLORS ─────────────────────────────────────────────────────────────
    select_INSIDE= ~np.array(select_outside)
    INSIDE_colors = cg.select_normal_color(select_INSIDE, cg.hex_to_rgb('#360202'), np.ones(3)*sigma_color)
    hex_colors[select_INSIDE] = INSIDE_colors
    
    # ── GROUND COLORS ─────────────────────────────────────────────────────────────
    select_GROUND= [row > line_1  for row, col in hex_rc_arr]
    GROUND_colors = cg.select_normal_color(select_GROUND, cg.hex_to_rgb('#765850'), np.ones(3)*sigma_color)
    hex_colors[select_GROUND] = GROUND_colors
    
    # ── CHARACTER COLORS ─────────────────────────────────────────────────────────────
    n=3
    head,neck,body,left_arm, right_arm,pelvis,thigh,sk_region, left_albow_start, right_albow_start= char.draw_deliverer(17, 3, 
                                                                                                                        n = n, 
                                                                                                                        start = 'head')
    total_body = head+neck+body+pelvis+thigh+sk_region+left_arm+right_arm
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+n))])

    total_body+=left_forearm
    total_body+=right_forearm
    select_character = cg.select_mask(total_body, hex_rc_arr)
    


    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#9d9d79"), np.ones(3)*sigma_color)
    hex_colors[select_character] = char_colors
    
    
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_hair, right_hair,  left_albow_start, right_albow_start= char.draw_manager(17, 30, 
                                                                                                                        n = n, 
                                                                                                                        start = 'head')
    total_body = head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm+left_hair+ right_hair
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+n))])

    total_body+=left_forearm
    total_body+=right_forearm
    select_character = cg.select_mask(total_body, hex_rc_arr)


    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb( "#698b8a"), np.ones(3)*sigma_color)
    hex_colors[select_character] = char_colors



    
    
#main_char_loc, main_char_start, main_char_n = (15, 25), 'head', 3
head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(main_char_loc[0], main_char_loc[1], n = main_char_n, start = main_char_start)
total_body_main_char =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm

select_main_char = cg.select_mask(total_body_main_char, hex_rc_arr)
main_char_colors = cg.select_normal_color(select_main_char, [0,0,0], np.ones(3)*sigma_color*3)



hex_colors[select_main_char] = main_char_colors

# ── FIGURE ────────────────────────────────────────────────────────────────────
pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)


plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')