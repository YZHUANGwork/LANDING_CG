import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap

import cg_plot_fn as cg
import cg_draw_fn as cgd 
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

sigma_color = 0.03
cg_time = '005'
cg_name = 'end2_scene_'+cg_time+'.'+DOC


if '005' in cg_time:
    ROTTEN_color_range = [[0.62, 0.38, 0.38], [0.72, 0.48, 0.48]]
    DUST_color_range= [[0.68, 0.58, 0.54], [0.78, 0.68, 0.64]]
    FRESH_color_range= [[0.88, 0.55, 0.65], [1, 0.82, 0.85]]
    FALLING_color_range=[[0.90, 0.72, 0.74], [0.98, 0.84, 0.86]]
    
if '001' in cg_time:
    start_row = 9
    start_col = [28,28]
    end_row = 22
    street_line_color ="#bac1b8" 
    main_road_color = '#a6867c'# "#bac1b8"
    sky_line_color = "#ade4ff"#"#fefefe"#"#bac1b8"
    sky_color = "#fefefe"
    sidewall_color = "#bac1b8"# "#dedbbb"
    frontwall_color = "#bac1b8"#"#dedbbb"
    slope = '1.5'
    trunk_color = '#545237'
    left_field_color = "#dedbbb"
    
if '002' in cg_time:
    ROTTEN_color_range = [[0.05 , 0.02 ,0.00], [0.45, 0.20, 0.10]]
    DUST_color_range= [[0.30, 0.20,0.15 ], [0.55, 0.38, 0.32]]
    FRESH_color_range= [[ 0.70, 0.2, 0.], [0.95, 0.55, 0.15]]
    FALLING_color_range= FRESH_color_range

    start_row = 9
    start_col = [28,28]
    end_row = 22
    street_line_color = "#88859a"
    main_road_color = "#abaa61"
    sky_line_color = "#a28e72"
    sky_color = "#0d0d2f"
    sidewall_color =  "#ffa15d"#"#793d17"
    frontwall_color = "#ffa15d"#  "#793d17"
    slope = '1.5'
    trunk_color = '#372f28'
    left_field_color = "#495a6b"
    
if '003' in cg_time:
    ROTTEN_color_range = [[0.45 , 0.45 ,0.45], [0.65, 0.65, 0.68]]
    DUST_color_range= [[0.55,  0.62 , 0.75], [0.75, 0.80, 0.92]]
    FRESH_color_range= [[ 0.85 ,0.88,  0.92 ], [ 1.00,  1.00,  1.00]]
    FALLING_color_range= FRESH_color_range

    start_row = 11
    start_col = [13, 20]
    end_row = 22
    street_line_color = "#88859a"
    main_road_color = "#abaa61"
    sky_line_color = "#ff7300"
    sky_color = "#184879"#'#433352'
    sidewall_color =  "#abaa61"#"#793d17"
    frontwall_color = "#abaa61"#  "#793d17"
    slope = '0.5'

if '004' in cg_time:
    ROTTEN_color_range = [[0.62, 0.38, 0.38], [0.72, 0.48, 0.48]]
    DUST_color_range= [[0.68, 0.58, 0.54], [0.78, 0.68, 0.64]]
    FRESH_color_range= [[0.88, 0.55, 0.65], [1, 0.82, 0.85]]
    FALLING_color_range=[[0.90, 0.72, 0.74], [0.98, 0.84, 0.86]]
   
    start_row = 11
    start_col = [13, 20]
    end_row = 22
    street_line_color = "#88859a"
    main_road_color = "#abaa61"
    sky_line_color = "#ff7300"
    sky_color = "#fefefe"#"#d6ebf7"
    sidewall_color =  "#abaa61"#"#793d17"
    frontwall_color = "#abaa61"#  "#793d17"
    slope = '0.5'
    
if '001' in cg_time or '002' in cg_time:
    # ── STREET LINE ─────────────────────────────────────────────────────────────    
    left_STREET_LINE, right_STREET_LINE, start_LINE, end_LINE, STREET_LINE_bound_region, vertices = cgd.draw_trapezoid(start_row, 
                                                                                                  start_col[0], start_col[1], 
                                                                                                  end_row, slope = slope)

    right_STREET_LINE_row_to_col = {r: c for r, c in right_STREET_LINE}
    left_STREET_LINE_row_to_col = {r: c for r, c in left_STREET_LINE}

    select_STREET = cg.select_mask(left_STREET_LINE+right_STREET_LINE, hex_rc_arr)
    STREET_colors = cg.select_normal_color(select_STREET, cg.hex_to_rgb(street_line_color), np.ones(3)*sigma_color)

    # ── MAIN ROAD ─────────────────────────────────────────────────────────────    

    select_ROAD =     cg.select_mask(STREET_LINE_bound_region, hex_rc_arr)
    
    if '001' in cg_time:
        ROAD_colors = cg.select_normal_color(select_ROAD, cg.hex_to_rgb(main_road_color), np.ones(3)*sigma_color)
    else:
        ROAD_colors = cg.select_normal_color(select_ROAD, np.mean(ROTTEN_color_range,axis = 0), np.ones(3)*sigma_color)
    # ── SKYLINE ─────────────────────────────────────────────────────────────    
    select_SKYLINE = [row== start_row-1 for row, col in hex_rc_arr]
    SKYLINE_colors = cg.select_normal_color(select_SKYLINE, cg.hex_to_rgb(sky_line_color), np.ones(3)*sigma_color)

    # ── SKY ─────────────────────────────────────────────────────────────    
    select_SKY = [row< start_row-1 for row, col in hex_rc_arr]
    SKY_colors = cg.select_normal_color(select_SKY, cg.hex_to_rgb(sky_color), np.ones(3)*sigma_color)

    hex_colors[select_ROAD] = ROAD_colors 
    hex_colors[select_STREET] = STREET_colors 
    hex_colors[select_SKYLINE] = SKYLINE_colors 
    hex_colors[select_SKY] = SKY_colors 


    left_STREET_END = vertices[2]
    right_STREET_END = vertices[3]

    # ── SIDEWALL ─────────────────────────────────────────────────────────────    
    side_row_start = start_row
    select_SIDEWALL = [(col > right_STREET_LINE_row_to_col[max(min(row, right_STREET_END[0]),start_row)] or 
                       col < left_STREET_LINE_row_to_col[max(min(row, left_STREET_END[0]),start_row)]) and
                       row >= side_row_start and row <= end_row
                   for row, col in hex_rc_arr]
    SIDEWALL_colors = cg.select_normal_color(select_SIDEWALL, cg.hex_to_rgb(sidewall_color), np.ones(3)*sigma_color)
   
    # ── FRONTWALL ─────────────────────────────────────────────────────────────    
    select_FRONTWALL = [(col <left_STREET_END[1] or col > right_STREET_END[1]) and 
                        row >= side_row_start  and row <= end_row for row, col in hex_rc_arr]
    FRONTWALL_colors = cg.select_normal_color(select_FRONTWALL, cg.hex_to_rgb(frontwall_color), np.ones(3)*sigma_color)

    hex_colors[select_SIDEWALL] = SIDEWALL_colors 
    hex_colors[select_FRONTWALL] = FRONTWALL_colors 


    ROADLINE = cg.draw_slope_8p3_diagonal(start_row-1, start_col[0], end_row, 
                                          left_down=True, right_down=False, left_up=False, right_up=False)
    ROADLINE_row2col = {r:  c for r, c in ROADLINE}
    select_ROADLINE = cg.select_mask(cg.horizontal_lines([(r, (-1, ROADLINE_row2col.get(r))
                                           ) for r in ROADLINE_row2col.keys() if r >= start_row]), hex_rc_arr)
    ROADLINE_colors = cg.select_normal_color(select_ROADLINE, cg.hex_to_rgb(left_field_color), np.ones(3)*sigma_color)
    hex_colors[select_ROADLINE] = ROADLINE_colors 
    
    
    # ── LEFT_TREE COLORS ─────────────────────────────────────────────────────────
    TREE_CENTER_LOC = (3, 4)
    TREE_WIDTH = 2
    select_TREE_2 = cg.select_mask(cg.draw_block((TREE_CENTER_LOC[0]+1, (TREE_CENTER_LOC[1],TREE_CENTER_LOC[1]+1)), start_row+1), 
                                   hex_rc_arr)
    TREE_2_colors = cg.select_normal_color(select_TREE_2, cg.hex_to_rgb(trunk_color), np.ones(3)*sigma_color*2.5)
    hex_colors[select_TREE_2] = TREE_2_colors

    
    
    if '001' in cg_time:
        select_TREE_3 = cg.select_mask(cg.draw_slope_0p5_diagonal(TREE_CENTER_LOC[0],TREE_CENTER_LOC[1], TREE_CENTER_LOC[0]-TREE_WIDTH, 
                                                                  left_down=False, right_down=False, left_up=True, right_up=True)+
                                        cg.horizontal_lines([(TREE_CENTER_LOC[0],
                                                              (TREE_CENTER_LOC[1]-TREE_WIDTH, TREE_CENTER_LOC[1]+TREE_WIDTH))])+

                                       cg.draw_slope_0p5_diagonal(TREE_CENTER_LOC[0],TREE_CENTER_LOC[1]-TREE_WIDTH, 
                                                                  TREE_CENTER_LOC[0]+TREE_WIDTH, 
                                                                  left_down=True,right_down=False, left_up=False, right_up=False)+
                                       cg.draw_slope_0p5_diagonal(TREE_CENTER_LOC[0],TREE_CENTER_LOC[1]+TREE_WIDTH, 
                                                                  TREE_CENTER_LOC[0]+TREE_WIDTH, 
                                                                  left_down=False, right_down=True, left_up=False, right_up=False), 
                                       hex_rc_arr)
        TREE_3_colors = cg.select_normal_color(select_TREE_3, [0.21, 0.47, 0.20], np.ones(3)*sigma_color*3)
        hex_colors[select_TREE_3] = TREE_3_colors
    
    elif '002' in cg_time:
        
        LEAF_paths = cg.random_walks(TREE_CENTER_LOC, 8, hex_rc_arr, down_weight=1, left_weight=10, right_weight=10, up_weight=3, seed=42)
        all_LEAF_paths = [item for sublist in LEAF_paths for item in sublist]
        valid_all_LEAF_paths = [(r,c) for r,c in all_LEAF_paths if c <=min(start_col)]
        select_all_LEAF_paths = cg.select_mask(valid_all_LEAF_paths, hex_rc_arr)
        
        LEAF_paths_colors = cg.select_normal_color(select_all_LEAF_paths, np.mean(FRESH_color_range,axis = 0), np.ones(3)*sigma_color*4)
        hex_colors[select_all_LEAF_paths] = LEAF_paths_colors 
    

    
if '003'in cg_time:
    select_SKY = [row< 19 for row, col in hex_rc_arr]
    SKY_colors = cg.select_normal_color(select_SKY, cg.hex_to_rgb(sky_color), np.ones(3)*sigma_color)
    hex_colors[select_SKY] = SKY_colors 

    
    select_FRESH= [row == 22 or row == 21 for row, col in hex_rc_arr]
    FRESH_colors = cg.select_uniform_color(select_FRESH, FRESH_color_range[0], FRESH_color_range[1])

    BRIGHT_color = np.mean(FRESH_color_range,axis = 0)
        
    MOUNT_TIP_LOC = (1,2)
    left_MOUNT_LINE, right_MOUNT_LINE, start_LINE, end_LINE, MOUNT_LINE_bound_region, vertices = cgd.draw_trapezoid(MOUNT_TIP_LOC[0], 
                                                                                                  MOUNT_TIP_LOC[1], MOUNT_TIP_LOC[1], 
                                                                                                  22, slope = '0.5')
    
    select_MOUNT_FRONT =     cg.select_mask(MOUNT_LINE_bound_region, hex_rc_arr)
    MOUNT_FRONT_colors = cg.select_normal_color(select_MOUNT_FRONT, BRIGHT_color, np.ones(3)*sigma_color)
    
    MOUNT_BACK = cg.draw_slope_1p5_diagonal(MOUNT_TIP_LOC[0], MOUNT_TIP_LOC[1], 22, 
                                          left_down=False , right_down=True , left_up=False, right_up=False)
    MOUNT_BACK_row2col = {r:  c for r, c in MOUNT_BACK}
    MOUNT_BACK_region = cg.horizontal_lines([(r, (MOUNT_TIP_LOC[1], MOUNT_BACK_row2col.get(r))
                                           ) for r in MOUNT_BACK_row2col.keys() ])
    select_MOUNT_BACK = cg.select_mask(MOUNT_BACK_region, hex_rc_arr)

    MOUNT_BACK_colors = cg.select_normal_color(select_MOUNT_BACK, np.mean(ROTTEN_color_range,axis = 0), np.ones(3)*sigma_color)
    hex_colors[select_MOUNT_BACK] = MOUNT_BACK_colors 
    hex_colors[select_MOUNT_FRONT] = MOUNT_FRONT_colors 
    
     
        
        
    MOUNT_TIP_LOC = (12,23)
    left_MOUNT_LINE, right_MOUNT_LINE, start_LINE, end_LINE, MOUNT_LINE_bound_region, vertices = cgd.draw_trapezoid(MOUNT_TIP_LOC[0], 
                                                                                                  MOUNT_TIP_LOC[1], MOUNT_TIP_LOC[1], 
                                                                                                  22, slope = '1.5')
    select_MOUNT_FRONT =     cg.select_mask(MOUNT_LINE_bound_region, hex_rc_arr)
    MOUNT_FRONT_colors = cg.select_normal_color(select_MOUNT_FRONT, BRIGHT_color, np.ones(3)*sigma_color)
    
    MOUNT_BACK = cg.draw_slope_8p3_diagonal(MOUNT_TIP_LOC[0], MOUNT_TIP_LOC[1], 22, 
                                          left_down=False , right_down=True , left_up=False, right_up=False)
    MOUNT_BACK_row2col = {r:  c for r, c in MOUNT_BACK}
    select_MOUNT_BACK = cg.select_mask(cg.horizontal_lines([(r, (MOUNT_TIP_LOC[1], MOUNT_BACK_row2col.get(r))
                                           ) for r in MOUNT_BACK_row2col.keys() ]), hex_rc_arr)

    MOUNT_BACK_colors = cg.select_normal_color(select_MOUNT_BACK, np.mean(DUST_color_range,axis = 0), np.ones(3)*sigma_color)
    
    select_left_MOUNT_LINE = cg.select_mask(left_MOUNT_LINE, hex_rc_arr)
    left_MOUNT_LINE_colors = cg.select_normal_color(select_left_MOUNT_LINE, np.mean(DUST_color_range,axis = 0), np.ones(3)*sigma_color)
    
    
    hex_colors[select_MOUNT_BACK] = MOUNT_BACK_colors 
    hex_colors[select_MOUNT_FRONT] = MOUNT_FRONT_colors 
    hex_colors[select_left_MOUNT_LINE] = left_MOUNT_LINE_colors 
    

        
    MOUNT_TIP_LOC = (13,12)
    left_MOUNT_LINE, right_MOUNT_LINE, start_LINE, end_LINE, MOUNT_LINE_bound_region, vertices = cgd.draw_trapezoid(MOUNT_TIP_LOC[0], 
                                                                                                  MOUNT_TIP_LOC[1], MOUNT_TIP_LOC[1], 
                                                                                                  22, slope = '0.5')
    select_MOUNT_FRONT =     cg.select_mask(MOUNT_LINE_bound_region, hex_rc_arr)
    MOUNT_FRONT_colors = cg.select_normal_color(select_MOUNT_FRONT, BRIGHT_color, np.ones(3)*sigma_color)

        
    MOUNT_BACK = cg.draw_slope_1p5_diagonal(MOUNT_TIP_LOC[0], MOUNT_TIP_LOC[1], 22, 
                                          left_down=False , right_down=True , left_up=False, right_up=False)
    MOUNT_BACK_row2col = {r:  c for r, c in MOUNT_BACK}
    select_MOUNT_BACK = cg.select_mask(cg.horizontal_lines([(r, (MOUNT_TIP_LOC[1], MOUNT_BACK_row2col.get(r))
                                           ) for r in MOUNT_BACK_row2col.keys() ]), hex_rc_arr)

    MOUNT_BACK_colors = cg.select_normal_color(select_MOUNT_BACK, np.mean(DUST_color_range,axis = 0), np.ones(3)*sigma_color)
    
    select_left_MOUNT_LINE = cg.select_mask(left_MOUNT_LINE, hex_rc_arr)
    
    
    hex_colors[select_MOUNT_BACK] = MOUNT_BACK_colors 
    hex_colors[select_MOUNT_FRONT] = MOUNT_FRONT_colors 
    
    hex_colors[select_FRESH] = FRESH_colors 
    #hex_colors[select_DUST_SNOW] = DUST_SNOW_colors 
    #hex_colors[select_ROTTEN_SNOW] = ROTTEN_SNOW_colors 
    
    select_FALLING = np.zeros(len(hex_rc_arr), dtype=bool)
    select_FALLING[rng.choice(len(hex_rc_arr), size=100, replace=False)] = True
    FALLING_colors = cg.select_uniform_color(select_FALLING,FALLING_color_range[0], FALLING_color_range[1])
    hex_colors[select_FALLING] = FALLING_colors
    
if '004' in cg_time:
    hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb('#e7e6e4'), 
                                                                np.ones(3)*sigma_color)  

    
    MOUNT_TIP_LOC = (1,2)
    RIVER_paths = cg.random_walks(MOUNT_TIP_LOC, 10, hex_rc_arr, 
                                  down_weight=5, left_weight=0, right_weight=15, up_weight=0, 
                                  seed=42)
    valid_all_RIVER_paths = [item for sublist in RIVER_paths for item in sublist]
    select_all_RIVER_paths = cg.select_mask(valid_all_RIVER_paths, hex_rc_arr)
    
    RIVER_paths_colors = cg.select_normal_color(select_all_RIVER_paths, cg.hex_to_rgb("#d6ebf7")  , np.ones(3)*sigma_color)
    hex_colors[select_all_RIVER_paths] = RIVER_paths_colors 
    
    TREE_paths =  cg.random_walks((MOUNT_TIP_LOC[0], MOUNT_TIP_LOC[1]+10), 10, hex_rc_arr, 
                                  down_weight=3, left_weight=0, right_weight=15, up_weight=0, 
                                  seed=42)+cg.random_walks((MOUNT_TIP_LOC[0]+5, MOUNT_TIP_LOC[1]), 5, hex_rc_arr, 
                                  down_weight=4, left_weight=0, right_weight=15, up_weight=0, 
                                  seed=42)
    valid_all_TREE_paths = [item for sublist in TREE_paths for item in sublist]
    select_all_TREE_paths = cg.select_mask(valid_all_TREE_paths, hex_rc_arr)
    
    TREE_paths_colors = cg.select_uniform_color(select_all_TREE_paths, 
                                                 FRESH_color_range[0], FRESH_color_range[1])
    hex_colors[select_all_TREE_paths] = TREE_paths_colors 
    
    
    # ── RIGHT_TREE COLORS ─────────────────────────────────────────────────────────
    select_FLOWERS = cg.select_mask(cg.hex_neighbours_n(1,15, n=1, keep_origin = True)+
                                   cg.hex_neighbours_n(10,9, n=1, keep_origin = True)+
                                    cg.hex_neighbours_n(4,2, n=1, keep_origin = True)+
                                    cg.hex_neighbours_n(3,20, n=1, keep_origin = True)+
                                    cg.hex_neighbours_n(13,5, n=1, keep_origin = True)+
                                    cg.hex_neighbours_n(18,12, n=1, keep_origin = True)+
                                    cg.hex_neighbours_n(2,0, n=1, keep_origin = True)+
                                    cg.hex_neighbours_n(7,5, n=1, keep_origin = True)+
                                   cg.hex_neighbours_n(11, 30, n=1, keep_origin = True)+[(4,7)],hex_rc_arr)
    FLOWERS_colors = cg.select_normal_color(select_FLOWERS, cg.hex_to_rgb('#ffe1ed'), np.ones(3)*sigma_color)
    hex_colors[select_FLOWERS] = FLOWERS_colors
    
    
    select_BRIDGE= np.array([row == 22 or row == 21 or row == 17 for row, col in hex_rc_arr])
    select_BRIDGE+= cg.select_mask(cg.draw_block((17, (1,2)), 22)+
                                   cg.draw_block((17, (4,5)), 22)+
                                   cg.draw_block((17, (7,8)), 22)+
                                   cg.draw_block((17, (10,11)), 22)+
                                   cg.draw_block((17, (13,14)), 22)+
                                   cg.draw_block((17, (16,17)), 22)+
                                   cg.draw_block((17, (19,20)), 22)+
                                   cg.draw_block((17, (22,23)), 22)+
                                   cg.draw_block((17, (25,26)), 22)+
                                   cg.draw_block((17, (28,29)), 22)+
                                   cg.draw_block((17, (31,32)), 22)+
                                   cg.draw_block((17, (34,35)), 22)
                                   , hex_rc_arr)
    
    BRIDGE_colors = cg.select_normal_color(select_BRIDGE, cg.hex_to_rgb('#55112b'), np.ones(3)*sigma_color)
    
    GRASS_LINE_RIGHT = cg.draw_slope_8p3_diagonal(0, 20, 22,  left_down=False, right_down=True , left_up=False, right_up=False)
    GRASS_LINE_LEFT = cg.draw_slope_0p5_diagonal(12, 0, 22,  left_down=False, right_down=True , left_up=False, right_up=False)
    
    GRASS_LINE_RIGHT_row2col = {r:  c for r, c in GRASS_LINE_RIGHT}
    GRASS_LINE_LEFT_row2col = {r:  c for r, c in GRASS_LINE_LEFT}
    select_GRASS= cg.select_mask(cg.horizontal_lines([(r, (GRASS_LINE_RIGHT_row2col.get(r), 34)
                                           ) for r in GRASS_LINE_RIGHT_row2col.keys() ])+
                                        
                                 cg.horizontal_lines([(r, (0, GRASS_LINE_LEFT_row2col.get(r))
                                           ) for r in GRASS_LINE_LEFT_row2col.keys() ]), 
                                        hex_rc_arr)
    GRASS_colors = cg.select_normal_color(select_GRASS, cg.hex_to_rgb('#8dd577'), np.ones(3)*sigma_color)
    hex_colors[select_GRASS] = GRASS_colors
    
    hex_colors[select_BRIDGE] = BRIDGE_colors 
    
if '005' in cg_time:
    
    select_ROTTEN_SAKURA = [row == 22 or row == 21 for row, col in hex_rc_arr]
    select_DUST_SAKURA = [row == 20 for row, col in hex_rc_arr]
    select_FRESH_SAKURA = [row == 19 for row, col in hex_rc_arr]
    
    ROTTEN_SAKURA_colors = cg.select_uniform_color(select_ROTTEN_SAKURA, ROTTEN_color_range[0], ROTTEN_color_range[1])
    DUST_SAKURA_colors = cg.select_uniform_color(select_DUST_SAKURA, DUST_color_range[0], DUST_color_range[1])
    FRESH_SAKURA_colors = cg.select_uniform_color(select_FRESH_SAKURA, FRESH_color_range[0], FRESH_color_range[1])

    select_FALLING_SAKURA = np.zeros(len(hex_rc_arr), dtype=bool)
    select_FALLING_SAKURA[rng.choice(len(hex_rc_arr), size=100, replace=False)] = True
    
    line_1 =20
    # ── OUTSIDE COLORS ─────────────────────────────────────────────────────────────
    door_height =  0
    door_width = [7,27]
    sky_color = "#fefefe"
    door = cg.draw_block((door_height, (door_width[0], door_width[1])), line_1)
    select_outside = ~cg.select_mask(door, hex_rc_arr)
    outside_colors = cg.select_normal_color(select_outside, cg.hex_to_rgb(sky_color), np.ones(3)*sigma_color)
    
    valid_FALLING_SAKURA = [(r,c) for r, c in np.array(hex_rc_arr)[select_FALLING_SAKURA] if (r,c) in np.array(hex_rc_arr)[select_outside]]
    select_valid_FALLING_SAKURA = cg.select_mask(valid_FALLING_SAKURA, hex_rc_arr)
    FALLING_SAKURA_colors = cg.select_uniform_color(select_valid_FALLING_SAKURA,
                                                    FALLING_color_range[0], FALLING_color_range[1])
    
    
    hex_colors[select_outside] = outside_colors
    hex_colors[select_valid_FALLING_SAKURA] = FALLING_SAKURA_colors
    
    # ── WALL1 COLORS ─────────────────────────────────────────────────────────────
    WALL1_width = door_width#[door_width[0], door_width[1]]
    WALL1 = cg.draw_block((door_height, (WALL1_width[0], WALL1_width[1])), line_1)
    select_WALL1= cg.select_mask(WALL1, hex_rc_arr)
    WALL1_colors = cg.select_normal_color(select_WALL1, cg.hex_to_rgb('#360202'), np.ones(3)*sigma_color)
    
    
    # ── TABLE COLORS ─────────────────────────────────────────────────────────────
    TABLE_width = [door_width[0], door_width[0]+8]
    TABLE_height = door_height+5
    TABLE = cg.draw_block((TABLE_height, (TABLE_width[0], TABLE_width[1])), TABLE_height+6)
    select_TABLE= cg.select_mask(TABLE, hex_rc_arr)
    TABLE_colors = cg.select_normal_color(select_TABLE, cg.hex_to_rgb('#5a4c48'), np.ones(3)*sigma_color)
    
    # ── SURFACE COLORS ─────────────────────────────────────────────────────────
    SURFACE = [(row, col)  for row, col in TABLE if row == TABLE_height ]
    select_SURFACE = cg.select_mask(SURFACE, hex_rc_arr)
    SURFACE_colors = cg.select_normal_color(select_SURFACE, cg.hex_to_rgb('#a2758b'), np.ones(3)*sigma_color)
    
    # ── WALL2 COLORS ─────────────────────────────────────────────────────────────
    WALL2_width = [door_width[0], door_width[1]-3]
    WALL2 = cg.draw_block((door_height, (WALL2_width[0], WALL2_width[1])), TABLE_height+3)
    select_WALL2= cg.select_mask(WALL2, hex_rc_arr)
    WALL2_colors = cg.select_normal_color(select_WALL2, cg.hex_to_rgb('#232623'), np.ones(3)*sigma_color)
    
    # ── CHAR COLORS ─────────────────────────────────────────────────────────────
    location, start, n = (TABLE_height+2, TABLE_width[1]+1), 'thigh', 1
    head,neck,body,left_arm, right_arm,pelvis,thigh,sk_region, left_albow_start, right_albow_start= char.draw_deliverer(location[0], location[1], n = n, start = start)
    total_body = head+neck+body+pelvis+thigh+sk_region+left_arm+right_arm
    select_character = cg.select_mask(total_body, hex_rc_arr)

    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#969539"), np.ones(3)*sigma_color)
    

    hex_colors[select_WALL1] = WALL1_colors
    hex_colors[select_WALL2] = WALL2_colors
    
    hex_colors[select_character] = char_colors
    hex_colors[select_TABLE] = TABLE_colors
    hex_colors[select_SURFACE] = SURFACE_colors
    
    #hex_colors[select_FALLING_SAKURA] = FALLING_SAKURA_colors
    
    
    # ── MAIN CHAR COLORS ─────────────────────────────────────────────────────────────
    main_char_location, main_char_start, main_char_n = (3, 26), 'head', 2
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(main_char_location[0], main_char_location[1], n = main_char_n, start = main_char_start)
    
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]+n+1))])
    main_chartotal_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm+left_forearm
    
    
    valid_main_chartotal_body = [(r,c) for r,c in main_chartotal_body if (r,c) in door]
    
    select_main_char = cg.select_mask(valid_main_chartotal_body, hex_rc_arr)
    main_char_colors = cg.select_normal_color(select_main_char, cg.hex_to_rgb("#ffdcf4"), np.ones(3)*sigma_color)
    hex_colors[select_main_char] = main_char_colors 

    hex_colors[select_ROTTEN_SAKURA] = ROTTEN_SAKURA_colors 
    hex_colors[select_DUST_SAKURA] = DUST_SAKURA_colors 
    hex_colors[select_FRESH_SAKURA] = FRESH_SAKURA_colors 
    
    
# ── FIGURE ────────────────────────────────────────────────────────────────────
pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)


plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')