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
cg_name = 'end3_scene_'+cg_time+'.'+DOC
CHAR_COLOR = '#bdbc1c'




if cg_time in ['001', '002']:
    # ── CORE COLORS ─────────────────────────────────────────────────────────
    core_center = [8,16]
    CORE = cg.hex_neighbours_n(core_center[0],core_center[1], n=4, keep_origin = True)
    select_CORE = cg.select_mask(CORE,hex_rc_arr)
    CORE_colors = cg.select_normal_color(select_CORE, cg.hex_to_rgb( "#e7e2ff"), np.ones(3)*sigma_color)

    

    # ── BACKGROUND COLORS ─────────────────────────────────────────────────────────────
    select_BKGD =  ~select_CORE
    BKGD_colors = cg.select_normal_color(select_BKGD, [0,0,0], np.ones(3)*sigma_color)

    hex_colors[select_BKGD] = BKGD_colors 
    hex_colors[select_CORE] = CORE_colors
    
    if cg_time == '002':

        # ── CHAR COLORS ─────────────────────────────────────────────────────────
        location, start, n = core_center, 'head', 2
        head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_hair, right_hair,  left_albow_start, right_albow_start= char.draw_manager(location[0], location[1], n = n, start = start)
        total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm+left_hair+ right_hair

        valid_total_body = [(r,c) for r, c in total_body if (r,c) in CORE]
        select_character = cg.select_mask(valid_total_body, hex_rc_arr)


        char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#1bbab5"), np.ones(3)*sigma_color*3)
        hex_colors[select_character] = char_colors

    
if  cg_time == '003':
    core_center = [6,16]
    select_CORE = cg.select_mask(cg.hex_neighbours_n(core_center[0],core_center[1], n=3, keep_origin = True)
                                ,hex_rc_arr)
    CORE_colors = cg.select_normal_color(select_CORE,  [0.03,0.08,0.16], np.ones(3)*sigma_color)

    hex_colors[select_CORE] = CORE_colors


    # ── TENTACLE COLORS ─────────────────────────────────────────────────────────
    select_TENTACLE = cg.select_mask([(3,18), (4,19), (5,18), (6,17), (7,15), (8,14), (8,13),
                                      (2,14),(2,15),(3,13),(4,13),(5,13),(8,19),(9,19),
                                      (10,14),(11,14),(12,14)], hex_rc_arr)
    TENTACLE_colors = cg.select_normal_color(select_TENTACLE,  [0.93,0.98,0.92], np.ones(3)*sigma_color)
    
    
    HIGH_LIGHT_COLOR ='#895e3c' 
    NORMAL_COLOR='#435e3d'# #"#895e3c"
    SHADOW_COLOR='#7aad7d'#'#d6ffa8' #
    DARK_COLOR = '#9fb48b'
    BRIGHT_COLOR ='#fefefe'# 
    CHAR_COLOR = '#bdbc1c'

    SKYLINE= 15
    select_GROUND =[r >=SKYLINE for r, c in hex_rc_arr]
    select_SKY = ~np.array(select_GROUND)

    GROUND_colors = cg.select_normal_color(select_GROUND, cg.hex_to_rgb(SHADOW_COLOR), np.ones(3)*sigma_color)
    SKY_colors = cg.select_normal_color(select_SKY, cg.hex_to_rgb(BRIGHT_COLOR), np.ones(3)*sigma_color)

    BUILDING_height =  0
    BUILDING_width = [0,16]

    BUILDING = cg.draw_block((BUILDING_height, (BUILDING_width[0], BUILDING_width[1])), 22)

    select_BUILDING = cg.select_mask(BUILDING, hex_rc_arr)
    BUILDING_colors = cg.select_normal_color(select_BUILDING, cg.hex_to_rgb(NORMAL_COLOR), np.ones(3)*sigma_color)


    hex_colors[select_SKY] = SKY_colors

    hex_colors[select_GROUND] = GROUND_colors 

    hex_colors[select_BUILDING] = BUILDING_colors 

    select_HIGHLIGHT = cg.select_mask(cg.horizontal_lines([(SKYLINE,  (34, 24))]), hex_rc_arr)
    HIGHLIGHT_colors = cg.select_normal_color(select_HIGHLIGHT, cg.hex_to_rgb(HIGH_LIGHT_COLOR), np.ones(3)*sigma_color)
    hex_colors[select_HIGHLIGHT] = HIGHLIGHT_colors


    paths = cg.random_walks((SKYLINE, BUILDING_width[-1]),5, hex_rc_arr, 
                            down_weight=2, left_weight=0, right_weight=10, up_weight=0, 
                            seed=42)+cg.random_walks((BUILDING_width[0], BUILDING_width[-1]//2),10, hex_rc_arr, 
                                                     down_weight=10, left_weight=2, right_weight=2, up_weight=0, seed=42)
    all_paths =  [item for sublist in paths for item in sublist]

    select_path = cg.select_mask(all_paths, hex_rc_arr)
    path_colors = cg.select_normal_color(select_path,  [0,0,0], np.ones(3)*sigma_color*5)
    hex_colors[select_path] = path_colors

    location, start, n = (6,16), 'head', 2

    head,neck,body,left_arm,right_arm,pelvis,thigh,sk_region, left_albow_start, right_albow_start = char.draw_deliverer(
        location[0], location[1], n = n, start = start)
    total_body = head+neck+body+pelvis+thigh+sk_region+left_arm+right_arm
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+n))])

    total_body+=left_forearm
    total_body+=right_forearm


    select_character = cg.select_mask(total_body, hex_rc_arr)
    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb(CHAR_COLOR), np.ones(3)*sigma_color)
    hex_colors[select_character] = char_colors
    
    tentacle_paths = cg.random_walks(location,5, hex_rc_arr, 
                            down_weight=5, left_weight=10, right_weight=10, up_weight=5, 
                            seed=42)
    all_tentacle_paths =  [item for sublist in tentacle_paths for item in sublist]

    select_tentacle_paths = cg.select_mask(all_tentacle_paths, hex_rc_arr)
    tentacle_path_colors = cg.select_normal_color(select_tentacle_paths, [0.93,0.98,0.92], np.ones(3)*sigma_color*5)
    hex_colors[select_tentacle_paths] = tentacle_path_colors

        
    hex_colors[select_CORE] = CORE_colors
    hex_colors[select_TENTACLE] = TENTACLE_colors


if cg_time == '004':
    BKGD_COLOR = "#e7e2ff"
    hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color)  
    
    
    paths = cg.random_walks((17,25), 15, hex_rc_arr, down_weight=1, left_weight=10, right_weight=1, up_weight=0, seed=42)
    all_paths =  [item for sublist in paths for item in sublist]
    select_path = cg.select_mask(all_paths, hex_rc_arr)
    
    path_colors = cg.select_normal_color(select_path, [0,0,0], np.ones(3)*sigma_color*5)
    hex_colors[select_path] = path_colors 
    
    location, start, n = (6, 10), 'thigh', 4
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(location[0], location[1], n = n, start = start)
    total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm
    select_character = cg.select_mask(total_body, hex_rc_arr)
    char_colors = cg.select_normal_color(select_character, [0,0,0], np.ones(3)*sigma_color)
    hex_colors[select_character] = char_colors
    
    
    select_CORE = cg.select_mask(cg.hex_neighbours_n(19,10, n=3, keep_origin = True)+
                                 cg.hex_neighbours_n(3,27, n=1, keep_origin = True), hex_rc_arr)
    CORE_colors = cg.select_normal_color(select_CORE, cg.hex_to_rgb("#1bbab5"), np.ones(3)*sigma_color*3)
    hex_colors[select_CORE] = CORE_colors 
    
    paths = cg.random_walks((19,25), 5, hex_rc_arr, 
                            down_weight=1, left_weight=10, right_weight=1, up_weight=0, seed=42)+cg.random_walks((4,25), 3, hex_rc_arr, 
                            down_weight=1, left_weight=0, right_weight=10, up_weight=0, seed=42)
    all_paths =  [item for sublist in paths for item in sublist]
    select_path = cg.select_mask(all_paths, hex_rc_arr)
    
    path_colors = cg.select_normal_color(select_path, cg.hex_to_rgb("#57113d"), np.ones(3)*sigma_color*3)
    hex_colors[select_path] = path_colors 
    
    
    
    SWORD = cg.draw_slope_8p3_diagonal(left_albow_start[0]+n+1, 1,left_albow_start[0]+n+1+7, 
                                       left_down= False, right_down=True , left_up= False, right_up=False
                                      )+cg.draw_slope_8p3_diagonal(left_albow_start[0]+n, 1, left_albow_start[0]+n+1+7, 
                                                     left_down= False, right_down=True , left_up= False, right_up=False
                                                                  )+cg.draw_slope_8p3_diagonal(left_albow_start[0]+n+1, 2, 
                                                                                               left_albow_start[0]+n+1+7, 
                                                     left_down= False, right_down=True , left_up= False, right_up=False)+cg.draw_slope_8p3_diagonal(left_albow_start[0]+n, 2, left_albow_start[0]+n+1+7, 
                                                     left_down= False, right_down=True , left_up= False, right_up=False)
    
    select_SWORD = cg.select_mask(SWORD, hex_rc_arr)
    SWORD_colors = cg.select_normal_color(select_SWORD, cg.hex_to_rgb("#1d6b58"), np.ones(3)*sigma_color*3)
    hex_colors[select_SWORD] = SWORD_colors
    
    left_forearm = cg.draw_block((left_albow_start[0], (left_albow_start[1], left_albow_start[1]+1)), left_albow_start[0]+n+1)
    select_LIMB = cg.select_mask(left_forearm, hex_rc_arr)
    LIMB_colors = cg.select_normal_color(select_LIMB, [0,0,0], np.ones(3)*sigma_color*2)
    hex_colors[select_LIMB] = LIMB_colors
    
    
if cg_time == '005':
    FALLING_SAKURA_color_range=[[0.90, 0.72, 0.74], [0.98, 0.84, 0.86]]
    select_FALLING_SAKURA = np.zeros(len(hex_rc_arr), dtype=bool)
    select_FALLING_SAKURA[rng.choice(len(hex_rc_arr), size=100, replace=False)] = True
    FALLING_SAKURA_colors = cg.select_uniform_color(select_FALLING_SAKURA,
                                                    FALLING_SAKURA_color_range[0], FALLING_SAKURA_color_range[1])
   
    DUST_SAKURA_color_range= [[0.68, 0.58, 0.54], [0.78, 0.68, 0.64]]
    
    SKYLINE = 10
    select_SKY = [row <SKYLINE for row, col in hex_rc_arr]
    select_GROUND = ~np.array(select_SKY)
    select_BUILDING = [col <10 for row, col in hex_rc_arr]
    
    BUILDING_colors = cg.select_normal_color(select_BUILDING, cg.hex_to_rgb("#57113d") , np.ones(3)*sigma_color)
    SKY_colors = cg.select_normal_color(select_SKY, cg.hex_to_rgb('#fefefe') , np.ones(3)*sigma_color)
    GROUND_colors = cg.select_normal_color(select_GROUND, cg.hex_to_rgb("#e7e2ff") , np.ones(3)*sigma_color)
    
    CHAR_loc = (6, 13)
    paths = cg.random_walks((SKYLINE, CHAR_loc[1]),1, hex_rc_arr, 
                            down_weight=5, left_weight=15, right_weight=0, up_weight=0, 
                            seed=42)+cg.random_walks((SKYLINE, CHAR_loc[1]+5),1, hex_rc_arr, 
                            down_weight=5, left_weight=0, right_weight=15 , up_weight=0, 
                            seed=42)
    all_paths =  [item for sublist in paths for item in sublist]
    select_path = cg.select_mask(all_paths, hex_rc_arr)
    path_colors = cg.select_normal_color(select_path,  np.mean(DUST_SAKURA_color_range, axis = 0), np.ones(3)*sigma_color)
    
    hex_colors[select_SKY] = SKY_colors
    hex_colors[select_BUILDING] = BUILDING_colors
    hex_colors[select_GROUND] = GROUND_colors
    hex_colors[select_path] = path_colors
    
    #select_CHAR= cg.select_mask(cg.draw_block((SKYLINE-3, (CHAR_loc[1], CHAR_loc[1]+1)),SKYLINE)+
    #                            cg.draw_block((SKYLINE-3, (CHAR_loc[1]+5, CHAR_loc[1]+6)),SKYLINE)
    #                            , hex_rc_arr)
    #CHAR_colors = cg.select_normal_color(select_CHAR, [0,0,0] , np.ones(3)*sigma_color*3)
    #hex_colors[select_CHAR] = CHAR_colors
    
    main_char_loc, main_char_start, main_char_n = (15, 28), 'head', 3
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(main_char_loc[0], main_char_loc[1], n = main_char_n, start = main_char_start)
    total_body_main_char =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm

    select_main_char = cg.select_mask(total_body_main_char, hex_rc_arr)
    main_char_colors = cg.select_normal_color(select_main_char, [0,0,0], np.ones(3)*sigma_color*3)



    hex_colors[select_main_char] = main_char_colors
    hex_colors[select_FALLING_SAKURA] = FALLING_SAKURA_colors

# ── FIGURE ────────────────────────────────────────────────────────────────────
pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)


plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')