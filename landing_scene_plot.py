import numpy as np
import matplotlib
import math
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap
import cg_plot_fn as cg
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

cg_time= "000"

sigma_color = 0.03

BKGD_COLOR = "#e7e2ff"
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color)  


if cg_time == "000":
    print(cg_time)

    
elif cg_time == "004":
    location, start, n = (5, 28), 'thigh', 3
    select_SKYLINE = cg.select_mask(cg.draw_slope_8p3_diagonal(1, 34, 22, 
                                                left_down=True, right_down=False, left_up=False, right_up=False)+
                                    cg.draw_slope_1p5_diagonal(4, 33, 22, 
                                                left_down=True, right_down=False, left_up=False, right_up=False)+
                                    cg.draw_slope_0p5_diagonal(7, 34, 22, 
                                                left_down=True, right_down=False, left_up=False, right_up=False)+
                                    cg.draw_block((10, (33, 34)), 22), hex_rc_arr)
    SKYLINE_colors = cg.select_normal_color(select_SKYLINE, cg.hex_to_rgb('#d6d4e1'), np.ones(3)*sigma_color)
    hex_colors[select_SKYLINE] = SKYLINE_colors 
    
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(location[0], location[1], n = n, start = start)
    total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm

    select_character = cg.select_mask(total_body, hex_rc_arr)
    char_colors = cg.select_normal_color(select_character, [0,0,0], np.ones(3)*sigma_color*3)
    
    select_limb = cg.select_mask(cg.draw_block((left_albow_start[0], 
                                                (left_albow_start[1], left_albow_start[1]+1)), left_albow_start[0]+n+2)+
                                 cg.draw_block((right_albow_start[0], 
                                                (right_albow_start[1]-1, right_albow_start[1])), right_albow_start[0]+n+2),
                                 hex_rc_arr)
    limb_colors = cg.select_normal_color(select_limb, [0,0,0], np.ones(3)*sigma_color)
    
    paths = cg.random_walks((16,31), 8, hex_rc_arr, down_weight=2, left_weight=10, right_weight=0, up_weight=0, seed=42)
    all_paths =  [item for sublist in paths for item in sublist]
    select_path = cg.select_mask(all_paths+cg.draw_block((left_albow_start[0]+n+2, 
                                                (left_albow_start[1], left_albow_start[1])), 12)
                                 , hex_rc_arr)
                                
    path_colors = cg.select_normal_color(select_path, cg.hex_to_rgb("#57113d"), np.ones(3)*sigma_color*3)
    hex_colors[select_path] = path_colors 

    hex_colors[select_character] = char_colors 
    hex_colors[select_limb] = limb_colors 

elif cg_time == "005":
    location, start, n = (4, 28), 'thigh', 3
    SKYLINE = 4
    select_SKY = [r<=SKYLINE for r,c in hex_rc_arr]
    
    SKY_colors = cg.select_normal_color(select_SKY, cg.hex_to_rgb("#fefefe"), np.ones(3)*sigma_color*3)
    
    select_BUILDINGS = cg.select_mask(cg.horizontal_lines([( SKYLINE, (0,9)) ])+ cg.horizontal_lines([( SKYLINE, (13,18)) ])+
                                      cg.horizontal_lines([( SKYLINE-1, (0,7)) ])+cg.horizontal_lines([( SKYLINE-1, (14,16)) ])+
                                      cg.horizontal_lines([( SKYLINE-2, (0,4)) ]), hex_rc_arr)
    BUILDINGS_colors = cg.select_normal_color(select_BUILDINGS, cg.hex_to_rgb("#57113d"), np.ones(3)*sigma_color)
    
     
    
    
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(location[0], location[1], n = n, start = start)
    total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm

    select_character = cg.select_mask(total_body, hex_rc_arr)
    char_colors = cg.select_normal_color(select_character, [0,0,0], np.ones(3)*sigma_color*3)
    
    print(left_albow_start)
    select_limb = cg.select_mask(cg.draw_block((left_albow_start[0], 
                                                (left_albow_start[1], left_albow_start[1]+1)), left_albow_start[0]+n+2)+
                                 cg.draw_block((right_albow_start[0], 
                                                (right_albow_start[1]-1, right_albow_start[1])), right_albow_start[0]+n+2),
                                 hex_rc_arr)
    limb_colors = cg.select_normal_color(select_limb, [0,0,0], np.ones(3)*sigma_color)
    
    
    hex_colors[select_SKY] = SKY_colors 
    hex_colors[select_BUILDINGS] = BUILDINGS_colors 
    hex_colors[select_character] = char_colors
    hex_colors[select_limb] = limb_colors 

elif cg_time in ["001", "002", "003"]:
    # ── DETAILS ─────────────────────────────────────────────────────────────    
    if cg_time == "001":
        char_pos = (15,19)
        select_char = cg.select_mask([char_pos], hex_rc_arr)
        select_path = cg.select_mask(cg.draw_slope_0p5_diagonal(char_pos[0], char_pos[1], char_pos[0]-1, left_down=False, 
                                     right_down=False, left_up=True , right_up=False), hex_rc_arr)
    if cg_time == "002":
        char_pos = (19,30)
        paths = cg.random_walks(char_pos, 5, hex_rc_arr, down_weight=1, left_weight=10, right_weight=1, up_weight=5, seed=42)
        all_paths =  [item for sublist in paths for item in sublist]
        select_path = cg.select_mask(all_paths, hex_rc_arr)
        select_char = cg.select_mask(cg.hex_neighbours_n(char_pos[0], char_pos[1], n=1, keep_origin = True), hex_rc_arr)


    if cg_time == "003":
        paths_idc = rng.integers(0, len(hex_rc_arr), 7) 
        paths = np.array(hex_rc_arr)[paths_idc]
        select_path = cg.select_mask(paths, hex_rc_arr)

        chars = [tuple(rng.choice(cg.hex_neighbours(path[0], path[1]) )) for path in paths]
        select_char = cg.select_mask(chars, hex_rc_arr)

    path_colors = cg.select_normal_color(select_path, cg.hex_to_rgb("#57113d"), np.ones(3)*sigma_color*3)
    hex_colors[select_path] = path_colors 

    char_colors = cg.select_normal_color(select_char, cg.hex_to_rgb("#000000"), np.ones(3)*sigma_color)
    hex_colors[select_char] = char_colors 
    
            
cg_name ="landing_SUCCEED_"+cg_time+"."+DOC
print(cg_name)

pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)



plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')