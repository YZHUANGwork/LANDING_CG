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
cg_time = '004'
cg_name = 'death_scene_'+cg_time+'.'+DOC
main_char_color = '#000000'if cg_time in ['001', '002'] else '#b20000'

CHAR_COLOR = '#bdbc1c'
if cg_time in ['001', '002', '003']:
    BKGD_COLOR = "#e7e2ff"
    hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), 
                                                                cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color)  

    # ── MAIN CHAR COLORS ─────────────────────────────────────────────────────────────
    main_char_location, main_char_start, main_char_n = (3, 16), 'head', 2
    
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(main_char_location[0], main_char_location[1], n = main_char_n, start = main_char_start)
    main_chartotal_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-main_char_n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+main_char_n))])
    
    main_chartotal_body+=left_forearm
    main_chartotal_body+=right_forearm
    
    select_main_char = cg.select_mask(main_chartotal_body, hex_rc_arr)
    main_char_colors = cg.select_normal_color(select_main_char, [0,0,0], np.ones(3)*sigma_color*3)
    


    paths = cg.random_walks(main_char_location,10, hex_rc_arr, 
                            down_weight=5, left_weight=5, right_weight=5, up_weight=5, 
                            seed=42)
    all_paths =  [item for sublist in paths for item in sublist]

    select_path = cg.select_mask(all_paths, hex_rc_arr)
    path_colors = cg.select_normal_color(select_path,  cg.hex_to_rgb("#57113d"), np.ones(3)*sigma_color*3)
    
    hex_colors[select_path] = path_colors
    hex_colors[select_main_char] = main_char_colors 

    
    if cg_time == '001':
        SWORD_COLOR ="#ff22c1"
        select_SWORD = cg.select_mask(cg.draw_block((0, 
                                                (main_char_location[1], main_char_location[1]+1)
                                                    ), main_char_location[0]+main_char_n)+
                                      cg.draw_block((main_char_location[0]+main_char_n, 
                                                (main_char_location[1], main_char_location[1])
                                                    ), main_char_location[0]+2*main_char_n+2)
                                      
                                      , hex_rc_arr)

        SWORD_colors = cg.select_normal_color(select_SWORD, cg.hex_to_rgb(SWORD_COLOR), np.ones(3)*sigma_color*5)
        hex_colors[select_SWORD] = SWORD_colors


        paths2 = cg.random_walks((main_char_location[0]+2*main_char_n+2, main_char_location[1]),1, hex_rc_arr, 
                            down_weight=5, left_weight=5, right_weight=5, up_weight=5, 
                                seed=42)
        all_paths2 =  [item for sublist in paths2 for item in sublist]

        select_path2 = cg.select_mask(all_paths2, hex_rc_arr)
        path2_colors = cg.select_normal_color(select_path2,  cg.hex_to_rgb(SWORD_COLOR), np.ones(3)*sigma_color*5)

        hex_colors[select_path2] = path2_colors
        
    if cg_time == '002':
        SWORD_COLOR ="#1bbab5"
        select_SWORD = cg.select_mask(cg.hex_neighbours_n(main_char_location[0]+2*main_char_n+2, 
                                                          main_char_location[1], n=1, keep_origin = True)
                                      , hex_rc_arr)

        SWORD_colors = cg.select_normal_color(select_SWORD, cg.hex_to_rgb(SWORD_COLOR), np.ones(3)*sigma_color*5)
        hex_colors[select_SWORD] = SWORD_colors


        paths2 = cg.random_walks((main_char_location[0]+2*main_char_n+2, main_char_location[1]),2, hex_rc_arr, 
                            down_weight=10, left_weight=15, right_weight=0, up_weight=0, 
                                seed=42)
        all_paths2 =  [item for sublist in paths2 for item in sublist]

        select_path2 = cg.select_mask(all_paths2, hex_rc_arr)
        path2_colors = cg.select_normal_color(select_path2,  cg.hex_to_rgb(SWORD_COLOR), np.ones(3)*sigma_color*5)

        hex_colors[select_path2] = path2_colors
        
    if cg_time == '003':
        paths2 = cg.random_walks((main_char_location[0]+2*main_char_n+2, main_char_location[1]),10, hex_rc_arr, 
                            down_weight=5, left_weight=5, right_weight=5, up_weight=5, 
                                seed=42)
        all_paths2 =  [item for sublist in paths2 for item in sublist]

        select_path2 = cg.select_mask(all_paths2, hex_rc_arr)
        path2_colors = cg.select_normal_color(select_path2,  [0,0,0], np.ones(3)*sigma_color*5)

        hex_colors[select_path2] = path2_colors
    
    

if cg_time =='004':
    BKGD_COLOR = '#7aad7d'
    hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), 
                                                                cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color*3)  

    # ── MAIN CHAR COLORS ─────────────────────────────────────────────────────────────
    main_char_location, main_char_start, main_char_n = (3, 16), 'head', 2
    
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(main_char_location[0], main_char_location[1], n = main_char_n, start = main_char_start)
    main_chartotal_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-main_char_n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+main_char_n))])
    
    main_chartotal_body+=left_forearm
    main_chartotal_body+=right_forearm
    
    select_main_char = cg.select_mask(main_chartotal_body, hex_rc_arr)
    main_char_colors = cg.select_normal_color(select_main_char, [0,0,0], np.ones(3)*sigma_color*3)
    hex_colors[select_main_char] = main_char_colors
    
    
    CORE_COLOR ="#1bbab5"
    select_CORE = cg.select_mask(cg.hex_neighbours_n(main_char_location[0]+2*main_char_n+2, 
                                                          main_char_location[1], n=1, keep_origin = True) , hex_rc_arr)
    CORE_colors = cg.select_normal_color(select_CORE, cg.hex_to_rgb(CORE_COLOR), np.ones(3)*sigma_color)
        
    paths2 = cg.random_walks((main_char_location[0], main_char_location[1]+2*main_char_n+2),1, hex_rc_arr, 
                            down_weight=5, left_weight=5, right_weight=0, up_weight=5, 
                            seed=42)+cg.random_walks((main_char_location[0]+10, main_char_location[1]+2*main_char_n+2),1, hex_rc_arr, 
                            down_weight=5, left_weight=5, right_weight=0, up_weight=5, 
                            seed=42)
    all_paths2 =  [item for sublist in paths2 for item in sublist]

    select_path2 = cg.select_mask(all_paths2, hex_rc_arr)
    path2_colors = cg.select_normal_color(select_path2,  cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color)

    hex_colors[select_path2] = path2_colors
    hex_colors[select_CORE] = CORE_colors    

    
main_char_loc, main_char_start, main_char_n = (17, 22), 'head', 2
#    main_char_color =  '#841818'

head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(main_char_loc[0], main_char_loc[1], n = main_char_n, start = main_char_start)
total_body_main_char =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm


select_main_char = cg.select_mask(total_body_main_char, hex_rc_arr)
main_char_colors = cg.select_normal_color(select_main_char, cg.hex_to_rgb(main_char_color), np.ones(3)*sigma_color*3)

hex_colors[select_main_char] = main_char_colors


    
    
# ── FIGURE ────────────────────────────────────────────────────────────────────
pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)


plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')