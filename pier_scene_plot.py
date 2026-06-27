import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap
import math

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
cg_time = '006'
cg_name = 'pier_scene_'+cg_time+'.'+DOC

if '007' in cg_time or '008' in cg_time: 
    HIGH_LIGHT_COLOR ='#895e3c' 
    NORMAL_COLOR='#e5ffc7'# #"#895e3c"
    SHADOW_COLOR='#7aad7d'#'#d6ffa8' #
    DARK_COLOR = '#9fb48b'
    BRIGHT_COLOR ='#fefefe'# 
    CHAR_COLOR = '#bdbc1c'


elif '006' in cg_time:
    HIGH_LIGHT_COLOR ='#d6ffa8'# '#444e50'
    BRIGHT_COLOR = '#fefefe'#
    NORMAL_COLOR='#e5ffc7'#'#9fb48b' #"#895e3c"
    SHADOW_COLOR='#e5ffc7'#'#d6ffa8' #
    DARK_COLOR ='#fefefe'# 
    CHAR_COLOR = '#9d9d79'
else:
    HIGH_LIGHT_COLOR = '#00fff7'
    BRIGHT_COLOR = '#ff0000'
    NORMAL_COLOR='#4a0093'
    SHADOW_COLOR="#230137"
    DARK_COLOR = '#444e50'
    CHAR_COLOR = "#b5b48b"

    
    
if '005' in cg_time:
    sigma_color*=5
    
if cg_time in ['002', '003', '004', '005', '006']:
    print(DARK_COLOR)
    hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(DARK_COLOR), np.ones(3)*sigma_color)  

    BUILDING_TOP = (5,15)
    BUILDING_EDGE_BOT = cg.draw_slope_0p5_diagonal(BUILDING_TOP[0], BUILDING_TOP[1], 22, 
                                      left_down=True, right_down=False, left_up=False, right_up=False)
    BUILDING_EDGE_MID = cg.draw_slope_8p3_diagonal(BUILDING_TOP[0], BUILDING_TOP[1],0, 
                                          left_down= False , right_down=False, left_up=True , right_up= False)
    
    BUILDING_EDGE_TOP = cg.draw_slope_1p5_diagonal(BUILDING_TOP[0], BUILDING_TOP[1], 0, 
                                      left_down=False , right_down=False, left_up=True, right_up= False)
    
    BUILDING_EDGE_BOT_row2col = {r:  c for r, c in BUILDING_EDGE_BOT}
    BUILDING_EDGE_MID_row2col = {r:  c for r, c in BUILDING_EDGE_MID}
    BUILDING_EDGE_TOP_row2col = {r:  c for r, c in BUILDING_EDGE_TOP}
    
    #print(BUILDING_TOP_EDGE1_row2col, BUILDING_TOP_EDGE3_row2col)
    select_BUILDING_BACK = cg.select_mask(cg.horizontal_lines([(r, 
                                                  (BUILDING_EDGE_TOP_row2col.get(r), BUILDING_EDGE_MID_row2col.get(r))
                                           ) for r in range(0,23) if r <= BUILDING_TOP[0]]), hex_rc_arr)

    
    select_BUILDING_FRONT = cg.select_mask(cg.horizontal_lines([(r, (BUILDING_EDGE_MID_row2col.get(r),0))
                                                               for r in range(0,23) if r <= BUILDING_TOP[0]]
                                                             )+
                                          cg.horizontal_lines([(r, (BUILDING_EDGE_BOT_row2col.get(r),-1))
                                                               for r in range(0,23) if r >= BUILDING_TOP[0]]
                                                             ), hex_rc_arr)
    
    BUILDING_FRONT_colors = cg.select_normal_color(select_BUILDING_FRONT, cg.hex_to_rgb(SHADOW_COLOR ), np.ones(3)*sigma_color)
    
    BUILDING_BACK_colors = cg.select_normal_color(select_BUILDING_BACK, cg.hex_to_rgb(NORMAL_COLOR), np.ones(3)*sigma_color)
    
    
    select_BUILDING_EDGE_BOT =  cg.select_mask(BUILDING_EDGE_BOT, hex_rc_arr)
    select_BUILDING_EDGE_MID =  cg.select_mask(BUILDING_EDGE_MID, hex_rc_arr)
    select_BUILDING_EDGE_TOP =  cg.select_mask(BUILDING_EDGE_TOP, hex_rc_arr)
    
    
    SUN_CENTER = (5,15)
    select_SUN = cg.select_mask(cg.hex_neighbours_n(SUN_CENTER[0],SUN_CENTER[1], n=2, keep_origin = False, return_frontier=True)[-1]+
                                cg.hex_neighbours_n(SUN_CENTER[0],SUN_CENTER[1], n=4, keep_origin = False, return_frontier=True)[-1]+
                                cg.hex_neighbours_n(SUN_CENTER[0],SUN_CENTER[1], n=6, keep_origin = False, return_frontier=True)[-1]+
                                cg.hex_neighbours_n(SUN_CENTER[0],SUN_CENTER[1], n=8, keep_origin = False, return_frontier=True)[-1]+
                                cg.hex_neighbours_n(SUN_CENTER[0],SUN_CENTER[1], n=10, keep_origin = False, return_frontier=True)[-1], 
                                hex_rc_arr)
    SUN_colors = cg.select_normal_color(select_SUN, cg.hex_to_rgb(BRIGHT_COLOR), np.ones(3)*sigma_color*5)
    hex_colors[select_SUN] = SUN_colors
    
    hex_colors[select_BUILDING_FRONT] = BUILDING_FRONT_colors
    
    hex_colors[select_BUILDING_BACK] = BUILDING_BACK_colors
    
    select_HIGHLIGHT_region = cg.select_mask(BUILDING_EDGE_TOP[:3]+BUILDING_EDGE_MID[:3]+BUILDING_EDGE_BOT[:6], hex_rc_arr)
    HIGHLIGHT_colors = cg.select_normal_color(select_HIGHLIGHT_region, cg.hex_to_rgb(HIGH_LIGHT_COLOR ), np.ones(3)*sigma_color)
    hex_colors[select_HIGHLIGHT_region] = HIGHLIGHT_colors
    
    if '004' in cg_time or '005' in cg_time or '006' in cg_time:
        
        paths = cg.random_walks(SUN_CENTER,12, hex_rc_arr, down_weight=2, left_weight=4, right_weight=4, up_weight=2, seed=42)
        all_paths =  [item for sublist in paths for item in sublist]
        
        if '006' in cg_time:
            location, start, n = (SUN_CENTER[0]+5, SUN_CENTER[1]+2), 'head', 3
        else:
            location, start, n = (SUN_CENTER[0]+3, SUN_CENTER[1]), 'head', 3
    
        print(location)
        head,neck,body,_,_,pelvis,thigh,sk_region, left_albow_start, right_albow_start = char.draw_deliverer(
        location[0], location[1], n = n, start = start)
        
        neck_INV =[(r-2*n-2,c) for r, c in neck]
        body_INV = [(r-4*n-4,c) for r, c in body]
        body_top_r = max(r for r, c in body_INV)
        body_bottom_r =  min(r for r, c in body_INV)

        left_shoulder  = (body_top_r, min(c for r, c in body_INV if r ==body_top_r))                 
        right_shoulder = (body_top_r, max(c for r, c in body_INV if r ==body_top_r))
        shoulder_extensions = math.ceil(n/2)
        left_arm_tot = []
        right_arm_tot = []
        for shoulder_extension in range(shoulder_extensions):
            left_arm = cg.draw_slope_0p5_diagonal(left_shoulder[0], left_shoulder[1]-shoulder_extension-1, 
                                                 body_bottom_r-shoulder_extension, 
                                                left_down=False, right_down=False, left_up=True , right_up=False)
            right_arm = cg.draw_slope_0p5_diagonal(right_shoulder[0], right_shoulder[1]+shoulder_extension+1, 
                                                  body_bottom_r-shoulder_extension, 
                                                 left_down=False, right_down=False, left_up=False, right_up=True )

            left_arm_tot+=left_arm
            right_arm_tot+=right_arm
        total_body = head+neck_INV+body_INV+left_arm_tot+right_arm_tot
        select_character = cg.select_mask(total_body, hex_rc_arr)
        char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb(CHAR_COLOR), np.ones(3)*sigma_color)
        #hex_colors[select_character] = char_colors

    if '003' in cg_time:
        paths = cg.random_walks(SUN_CENTER,4, hex_rc_arr, down_weight=1, left_weight=1, right_weight=1, up_weight=1, seed=42)
        all_paths =  [item for sublist in paths for item in sublist]
        
    if '002' in cg_time:
        all_paths = cg.hex_neighbours_n(SUN_CENTER[0],SUN_CENTER[1], n=2, keep_origin = False, return_frontier=True)[-1]
        select_char = cg.select_mask(cg.hex_neighbours_n(SUN_CENTER[0],SUN_CENTER[1], n=2, keep_origin = True), hex_rc_arr)
        char_colors = cg.select_normal_color(select_char, [0,0,0], np.ones(3)*sigma_color*3)
        print(sum(select_char))
        hex_colors[select_char] = char_colors
    
    if '006' not in cg_time:
        select_path = cg.select_mask(all_paths, hex_rc_arr)
        path_colors = cg.select_normal_color(select_path, cg.hex_to_rgb(HIGH_LIGHT_COLOR ), np.ones(3)*sigma_color*5)
        hex_colors[select_path] = path_colors
    if '004' in cg_time or '005' in cg_time or '006' in cg_time:
        hex_colors[select_character] = char_colors
    if '005' in cg_time:
        hex_colors[select_SUN] = SUN_colors
        
        
elif '001' in cg_time: 
    SKYLINE= 15
    select_GROUND =[r >=SKYLINE for r, c in hex_rc_arr]
    select_SKY = ~np.array(select_GROUND)
    
    GROUND_colors = cg.select_normal_color(select_GROUND, cg.hex_to_rgb(NORMAL_COLOR), np.ones(3)*sigma_color)
    SKY_colors = cg.select_normal_color(select_SKY, cg.hex_to_rgb(DARK_COLOR), np.ones(3)*sigma_color)
    
    door_height =  0
    door_width = [0,18]
    
    door = cg.draw_block((door_height, (door_width[0], door_width[1])), 22)
    
    select_inside = cg.select_mask(door, hex_rc_arr)
    inside_colors = cg.select_normal_color(select_inside, cg.hex_to_rgb(SHADOW_COLOR), np.ones(3)*sigma_color)
    
    select_SUN = cg.select_mask(cg.horizontal_lines([(door_height,  (door_width[1],door_width[1]+5))])+
                                cg.horizontal_lines([(SKYLINE,  (34, 24))])+
                                cg.draw_block((1, (door_width[1],door_width[1])),6), hex_rc_arr)
    SUN_colors = cg.select_normal_color(select_SUN, cg.hex_to_rgb(BRIGHT_COLOR), np.ones(3)*sigma_color*3)
    

        
    hex_colors[select_SKY] = SKY_colors
    
    hex_colors[select_GROUND] = GROUND_colors 

    hex_colors[select_inside] = inside_colors 
    hex_colors[select_SUN] = SUN_colors
    
    location, start, n = (8,18), 'head', 2
    
    print(location)
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(location[0], location[1], n = n, start = start)
    total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm
    
    left_forearm = cg.draw_slope_0p5_diagonal(left_albow_start[0], left_albow_start[1], left_albow_start[0]+n, left_down= False, 
                                         right_down=True , left_up= False , right_up=False)
    

    right_forearm = cg.draw_slope_0p5_diagonal(right_albow_start[0], right_albow_start[1], right_albow_start[0]+n, left_down=True , 
                                         right_down=False, left_up= False , right_up=False)
    select_limb = cg.select_mask(left_forearm+right_forearm, hex_rc_arr)
    limb_colors = cg.select_normal_color(select_limb, cg.hex_to_rgb(HIGH_LIGHT_COLOR), np.ones(3)*sigma_color*5)
    #
    
    select_character = cg.select_mask(total_body, hex_rc_arr)
    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb(HIGH_LIGHT_COLOR), np.ones(3)*sigma_color*5)
    
    hex_colors[select_character] = char_colors
    hex_colors[select_limb] = limb_colors

elif '007' in cg_time or '008' in cg_time: 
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
    
    
    if '008' in cg_time:
        select_SUN = cg.select_mask(cg.hex_neighbours_n(location[0],location[1], n=1, keep_origin = False, return_frontier=True)[-1]+
                                cg.hex_neighbours_n(location[0],location[1], n=3, keep_origin = False, return_frontier=True)[-1]+
                                cg.hex_neighbours_n(location[0],location[1], n=5, keep_origin = False, return_frontier=True)[-1]
                                ,hex_rc_arr)
        SUN_colors = cg.select_normal_color(select_SUN,  [0,0,0], np.ones(3)*sigma_color*5)
        hex_colors[select_SUN] = SUN_colors
    hex_colors[select_character] = char_colors
# ── FIGURE ────────────────────────────────────────────────────────────────────
pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)


plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')