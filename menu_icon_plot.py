import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap
import cg_plot_fn as cg
import character_plot_fn as char
rng = np.random.default_rng(42)

z_order_max = 5
DPI = 100
DOC = 'png'
if DOC == 'png':
    HEX_INDEX = False
elif DOC == 'pdf':
    HEX_INDEX = True
    
    

sigma_color = 0.03
icon_name = 'main_menu'

if icon_name == 'window_icon':
    IMG_W=512
    IMG_H=512
    HEX_R=21
    center = (8,7)
    
else:
    IMG_W=1280
    IMG_H=720
    HEX_R=22
    
    
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc,_ = cg.make_hex_scene(
    IMG_W=IMG_W, IMG_H=IMG_H, HEX_R=HEX_R, DPI=DPI, hex_index = HEX_INDEX, z_order_max = z_order_max)

cg_name = icon_name+'.'+DOC

BKGD_COLOR = "#ffffff"
hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color)  

    
if icon_name == 'window_icon':
    select_HEX = cg.select_mask(cg.hex_neighbours_n(center[0], center[1], n=1,   keep_origin = True, return_frontier=False)+
                                cg.hex_neighbours_n(center[0], center[1], n=3,   keep_origin = False, return_frontier=True)[-1]+
                                cg.hex_neighbours_n(center[0], center[1], n=5,   keep_origin = False, return_frontier=True)[-1]+
                                cg.hex_neighbours_n(center[0], center[1], n=6,   keep_origin = False, return_frontier=True)[-1]
                                 , hex_rc_arr)

    HEX_colors = cg.select_normal_color(select_HEX, cg.hex_to_rgb('#b6055a'  ) , np.ones(3)*sigma_color*4)

    hex_colors[select_HEX]= HEX_colors
if icon_name == 'game_menu':
    BKGD_COLOR = "#ffe4ed"
    hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color)  


if icon_name == 'main_menu':
    col_boundary = 7

    row_boundary =  13
    # ── SURFACE COLORS ─────────────────────────────────────────────────────────
    select_SURFACE = cg.select_mask(cg.horizontal_lines([( row_boundary, (col_boundary,34)) ]), hex_rc_arr)
    SURFACE_colors = cg.select_normal_color(select_SURFACE, cg.hex_to_rgb('#b6055a' ), np.ones(3)*sigma_color*5)
    
    
    # ── CHARACTER1 COLORS ─────────────────────────────────────────────────────────────

    location, start, n = (4,17), 'head', 2
    head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_hair, right_hair,  left_albow_start, right_albow_start= char.draw_manager(location[0], location[1], n = n, start = start)
    total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm+left_hair+ right_hair


    left_forearm = cg.draw_slope_0p5_diagonal(left_albow_start[0], left_albow_start[1], left_albow_start[0]+1, left_down= False, 
                                         right_down=True , left_up= False, right_up=False)
    left_hand = cg.horizontal_lines([(max(left_forearm, key=lambda x: x[0])[0], 
                                              (max(left_forearm, key=lambda x: x[0])[1]+1, max(left_forearm, key=lambda x: x[0])[1])
                                             )])
    
    valid_total_body = [(r,c) for r,c in total_body if r <row_boundary]
    select_character = cg.select_mask(valid_total_body, hex_rc_arr)
    


    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#1bbab5"), np.ones(3)*sigma_color)
    
    select_LIMB = cg.select_mask(left_forearm+left_hand, hex_rc_arr)
    LIMB_colors = cg.select_normal_color(select_LIMB, cg.hex_to_rgb("#1bbab5"), np.ones(3)*sigma_color)
    
    hex_colors[select_character] =  char_colors
    hex_colors[select_SURFACE] = SURFACE_colors
    hex_colors[select_LIMB] =  LIMB_colors
    
    
    # ── CHARACTER COLORS ─────────────────────────────────────────────────────────────
    location, start, n = (3,28), 'head', 2
    head,neck,body,left_arm, right_arm,pelvis,thigh,sk_region, left_albow_start, right_albow_start= char.draw_deliverer(location[0], 
                                                                                                                        location[1], 
                                                                                                                        n = n, 
                                                                                                                        start = 'head')
    total_body = head+neck+body+pelvis+thigh+sk_region+left_arm+right_arm
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]+n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]-n))])

    total_body+=left_forearm
    total_body+=right_forearm
    select_character = cg.select_mask(total_body, hex_rc_arr)


    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb("#d8d352"), np.ones(3)*sigma_color)
    hex_colors[select_character] = char_colors
    hex_colors[select_LIMB] = LIMB_colors
    
    
    location = (7, 22)
    n=2
    start = 'body'
    head,neck,body,left_arm,right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot, left_albow_start, right_albow_start = char.draw_wanderer(location[0], location[1], n = n, start = start)
    total_body = head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm

    
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]+n))])

    total_body+=left_forearm
    total_body+=right_forearm

    select_character = cg.select_mask(total_body, hex_rc_arr)
    hex_colors[select_character] = [0,0,0]

# ── FIGURE ────────────────────────────────────────────────────────────────────
pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)


plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')