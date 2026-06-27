import numpy as np
import matplotlib
import math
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
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc, _ = cg.make_hex_scene(
    IMG_W=1280, IMG_H=720, HEX_R=22, DPI=DPI, hex_index = HEX_INDEX, z_order_max = z_order_max)

sigma_color = 0.03

# ── STREET COLORS ─────────────────────────────────────────────────────────────

cg_time = "1st"
    
if cg_time == "1st":
    location, start, n = (2, 17), 'head', 1
    start_row = 9
    start_col = [15, 18]
    end_row = 22
    street_line_color = '#86814f'#"#2f2d2a"
    main_road_color = "#bac1b8"
    sky_line_color = "#bac1b8"#"#aaa573"
    sky_color = "#fefefe"#"#ade4ff"
    sidewall_color  = "#dedbbb"
    frontwall_color = "#dedbbb"
    slope = '0.5'
    char_color = "#0d0d2f"
    limb_Color = "#0d0d2f"
if cg_time == "2nd":
    location, start, n = (2, 17), 'head', 1
    start_row = 11
    start_col = [13, 20]
    end_row = 22
    street_line_color = "#88859a"
    main_road_color = "#0d0d2f"
    sky_line_color = "#0d0d2f"
    sky_color = "#05286d"
    sidewall_color = "#2f2d2a"
    frontwall_color = "#d13200"
    slope = '0.5'
    char_color = "#ffd647"
    limb_Color = "#ffd647"
if cg_time == "3rd":
    
    start_row = 18
    start_col = [15, 19]
    end_row = 22
    street_line_color = "#d6d4e1"
    main_road_color = "#88859a"
    sky_line_color = "#fefefe"
    sky_color = "#efedff"
    sidewall_color = "#bab4dc"
    frontwall_color = "#230137"
if cg_time == "4th":
    end_row = 22
    street_line_color = "#230137"
    main_road_color = "#230137"
    sky_line_color = "#230137"
    sky_color = "#230137"
    sidewall_color = "#230137"
    frontwall_color = "#230137"
    start_row = 20
    start_col = [9, 23]
    
cg_name ="field_scene_LONGSHOT_"+cg_time+"."+DOC
print(cg_name)

# ── CHARACTER LINE ─────────────────────────────────────────────────────────────    

head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(location[0], location[1], n = n, start = start)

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
ROAD_colors = cg.select_normal_color(select_ROAD, cg.hex_to_rgb(main_road_color), np.ones(3)*sigma_color)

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
side_row_start = -1 if cg_time == "2nd" or cg_time == "3rd" else start_row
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


# ── DETAILS ─────────────────────────────────────────────────────────────    

if cg_time == "1st":
    select_RIVER = [row <start_row-1 and row >=start_row-3 for row, col in hex_rc_arr]
    RIVER_colors = cg.select_normal_color(select_RIVER, cg.hex_to_rgb("#ade4ff"), np.ones(3)*sigma_color)
    hex_colors[select_RIVER] = RIVER_colors 
    
    select_TREE = [(row <=end_row and row >=end_row-6) and (row, col) not in STREET_LINE_bound_region for row, col in hex_rc_arr]
    TREE_colors = cg.select_normal_color(select_TREE, [0.21, 0.47, 0.20], np.ones(3)*sigma_color*3)
    hex_colors[select_TREE] = TREE_colors 
    
    
    select_ROPE = cg.select_mask(cg.draw_block((9,(15,15)), 5)+cg.draw_block((9,(18,18)),5)+
                                 cg.draw_block((11,(14,14)), 5)+cg.draw_block((11,(19,19)), 5)+
                                 cg.draw_block((14,(13,13)),4)+cg.draw_block((14,(21,21)), 4)+
                                 cg.draw_block((18,(11,11)), 2)+cg.draw_block((18,(23,23)), 2)+
                                 cg.draw_block((22,(9,9)), 1)+cg.draw_block((22,(25,25)), 1)+
                                 cg.draw_block((22,(6,6)), 0)+cg.draw_block((22,(28,28)), 0)+
                                 cg.draw_block((22,(1,1)), 0)+cg.draw_block((22,(33,33)), 0)+
                                 cg.draw_slope_1p5_diagonal(6, 17, 0, 
                                                            left_down=False, right_down=False, left_up=True, right_up=True),
                                   hex_rc_arr)
    
    ROPE_colors = cg.select_normal_color(select_ROPE
                                         , cg.hex_to_rgb(street_line_color), np.ones(3)*sigma_color*3)
    hex_colors[select_ROPE] = ROPE_colors 
    
    total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm#+right_arm
    select_character = cg.select_mask(total_body, hex_rc_arr)
    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb(char_color), np.ones(3)*sigma_color*3)
    hex_colors[select_character] = char_colors
    


    left_limb = [left_albow_start]+[(left_albow_start[0], left_albow_start[1]-1)]+cg.draw_slope_0p5_diagonal(left_albow_start[0],
                                                                                               left_albow_start[1]-1, 
                                                                                               left_albow_start[0]-1, 
                                                            left_down=False, right_down=False, left_up=True, right_up=False)
    right_shoulder_row = min(r for r,c in right_arm)
    right_shoulder_col = min(c for r,c in right_arm if r == right_shoulder_row)
    right_limb = [(right_shoulder_row, right_shoulder_col)] + cg.horizontal_lines([(right_shoulder_row, 
                                                                                    (right_shoulder_col, right_shoulder_col+n+1))])+cg.draw_slope_0p5_diagonal(right_shoulder_row, right_shoulder_col+n+1, right_shoulder_row-n-1, 
                                                            left_down=False, right_down=False, left_up=False, right_up=True)
    select_limb = cg.select_mask(left_limb+right_limb, hex_rc_arr)
    limb_colors = cg.select_normal_color(select_limb, cg.hex_to_rgb(limb_Color), np.ones(3)*sigma_color*3)
    hex_colors[select_limb] = limb_colors
if cg_time == "2nd":
    select_WINDOW = cg.select_mask(cg.draw_block((0,(4,6)), 4)+cg.draw_block((0,(0,2)), 4)+
                                   cg.draw_block((7,(3,6)), 13)+cg.draw_block((7,(-1,0)), 13)+
                                   cg.draw_block((0,(29,31)), 4)+cg.draw_block((7,(28,31)), 13)+
                                   cg.draw_block((0,(33,34)), 4)+cg.draw_block((7,(28,31)), 13)+
                                   cg.draw_block((17,(-1,3)), 22)+cg.draw_block((17,(28,29)), 22)+cg.draw_block((17,(32,34)), 22),
                                   hex_rc_arr)
    WINDOW_colors = cg.select_normal_color(select_WINDOW, cg.hex_to_rgb("#2f2d2a"), np.ones(3)*sigma_color*3)
    hex_colors[select_WINDOW] = WINDOW_colors 
    
    select_LIGHT = cg.select_mask(cg.draw_block((0,(12,12)), 4)+cg.draw_block((0,(9,9)), 6)+
                                  cg.draw_block((0,(21,21)), 6)+cg.draw_block((0,(24,24)), 8)+
                                  cg.draw_block((8,(4,4)), 12)+cg.draw_block((8,(6,6)), 10)+
                                  cg.draw_block((0,(6,6)), 2)+cg.draw_block((8,(29,30)), 9), hex_rc_arr)
    LIGHT_colors = cg.select_normal_color(select_LIGHT, cg.hex_to_rgb("#ffd647"), np.ones(3)*sigma_color*3)
    hex_colors[select_LIGHT] = LIGHT_colors 
    
    total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm
    select_character = cg.select_mask(total_body, hex_rc_arr)
    char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb(char_color), np.ones(3)*sigma_color*3)
    
    left_limb = cg.horizontal_lines([(left_albow_start[0],(left_albow_start[1],left_albow_start[1]-n))])
    right_limb = cg.horizontal_lines([(right_albow_start[0],(right_albow_start[1],right_albow_start[1]+n))])
    select_limb = cg.select_mask(right_limb+left_limb, hex_rc_arr)
    limb_colors = cg.select_normal_color(select_limb, cg.hex_to_rgb(char_color), np.ones(3)*sigma_color*3)
    
    
    hex_colors[select_character] = char_colors
    hex_colors[select_limb] = limb_colors

pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)



plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')