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

cg_time = "3rd_002"
if cg_time == "000":
    location, start, n = (3, 15), 'head', 2
    start_row = 13
    start_col = [3, 30]
    end_row = 18
    street_line_color = "#e7e2ff"
    main_road_color = "#e7e2ff"
    sky_line_color = "#ffdcf4"
    sky_color = "#fefefe"
    sidewall_color  = "#e7e2ff"
    frontwall_color = "#e7e2ff"
    char_color = "#0d0d2f"
    limb_color = "#0d0d2f"
    slope = '0.5'
    ROTTEN_SAKURA_color_range = [[0.62, 0.38, 0.38], [0.72, 0.48, 0.48]]
    DUST_SAKURA_color_range= [[0.68, 0.58, 0.54], [0.78, 0.68, 0.64]]
    FRESH_SAKURA_color_range= [[0.88, 0.55, 0.65], [1, 0.82, 0.85]]
    FALLING_SAKURA_color_range=[[0.90, 0.72, 0.74], [0.98, 0.84, 0.86]]
    
if "1st" in cg_time:
    location, start, n = (7, 15), 'head', 2
    start_row = 13
    start_col = [15, 18]
    end_row = 22
    
    street_line_color = "#dedbbb"
    main_road_color = "#dedbbb"
    sky_line_color = "#bac1b8" if '001' in cg_time else '#ff0000'
    if '002' in cg_time:
        sigma_color*=3
    
    sky_color = "#fefefe"#"#ade4ff"
    sidewall_color  = "#dedbbb"
    frontwall_color = "#dedbbb"
    char_color = "#0d0d2f"
    limb_Color = "#0d0d2f"
    slope = '0.5'
elif "2nd" in cg_time:
    location, start, n = (10, 16), 'head', 2
    start_row = 11
    start_col = [4, 12]
    end_row = 22
    street_line_color = "#88859a"
    main_road_color = "#0d0d2f"
    sky_line_color = "#ffd647"
    sky_color = "#05286d" if '001' in cg_time else '#ff0000'
    sidewall_color = "#2f2d2a" if '001' in cg_time else '#ff0000'
    frontwall_color = "#892100"
    char_color = "#0d0d2f"# "#49bdff"
    limb_Color ="#ffd647"# "#0d0d2f"# "#49bdff"
    slope = '0.5'
    sigma_color_details = sigma_color*3
    if '002' in cg_time:
        sigma_color*=5
    
elif "3rd" in cg_time:
    location, start, n = (3, 19), 'head', 2
    start_row = 6
    start_col = [30, 34]
    end_row = 22
    street_line_color = "#d6d4e1" if '001' in cg_time else '#444e50'
    main_road_color = "#88859a" if '001' in cg_time else '#ff0000'
    sky_line_color = "#fefefe"if '001' in cg_time else '#444e50'
    sky_color ="#fefefe"  if '001' in cg_time else '#ff0000'
    sidewall_color = "#bab4dc" if '001' in cg_time else '#4a0093'
    frontwall_color = "#bab4dc" if '001' in cg_time else '#4a0093'
    char_color = "#0d0d2f" if '001' in cg_time else '#00fff7'
    limb_Color = "#0d0d2f" if '001' in cg_time else '#00fff7'
    slope = '1.5'
    if '002' in cg_time:
        sigma_color*=5
        
if cg_time == "4th":
    location, start, n = (3, 19), 'head', 2
    start_row = 6
    start_col = [30, 34]
    end_row = 22
    street_line_color ='#444e50'
    main_road_color = '#ff0000'
    sky_line_color = '#444e50'
    sky_color ='#ff0000'
    sidewall_color = '#4a0093'
    frontwall_color = '#4a0093'
    char_color = '#00fff7'
    limb_Color ='#00fff7' 
    slope = '1.5'
    sigma_color*=5
    
cg_name ="field_scene_CLOSESHOT_"+cg_time+"."+DOC
print(cg_name, sigma_color)

# ── CHARACTER LINE ─────────────────────────────────────────────────────────────    

head,neck,body,left_arm, right_arm,pelvis,thigh,left_calf,right_calf,left_foot,right_foot,left_albow_start, right_albow_start= char.draw_wanderer(location[0], location[1], n = n, start = start)
total_body =  head+neck+body+pelvis+thigh+left_calf+right_calf+left_foot+right_foot+left_arm+right_arm

select_character = cg.select_mask(total_body, hex_rc_arr)
char_colors = cg.select_normal_color(select_character, cg.hex_to_rgb(char_color), np.ones(3)*sigma_color*3)



# ── STREET LINE ─────────────────────────────────────────────────────────────    


left_STREET_LINE, right_STREET_LINE, start_LINE, end_LINE, STREET_LINE_bound_region, vertices = cgd.draw_trapezoid(start_row, 
                                                                                              start_col[0], start_col[1], 
                                                                                              end_row, slope =slope)
right_STREET_LINE_row_to_col = {r: c for r, c in right_STREET_LINE}
left_STREET_LINE_row_to_col = {r: c for r, c in left_STREET_LINE}

right_STREET_LINE_col_to_row = {c: r for r, c in right_STREET_LINE}
left_STREET_LINE_col_to_row = {c:  r for r, c in left_STREET_LINE}

select_STREET = cg.select_mask(left_STREET_LINE+right_STREET_LINE, hex_rc_arr)
if cg_time == '000':
    STREET_colors = cg.select_uniform_color(select_STREET, DUST_SAKURA_color_range[0], DUST_SAKURA_color_range[1])
else:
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

if cg_time == '000':
    select_ROTTEN_SAKURA = [row == 22 or row == 21 for row, col in hex_rc_arr]
    select_DUST_SAKURA = [row == 20 for row, col in hex_rc_arr]
    select_FRESH_SAKURA = [row == 19 for row, col in hex_rc_arr]
    
    ROTTEN_SAKURA_colors = cg.select_uniform_color(select_ROTTEN_SAKURA, ROTTEN_SAKURA_color_range[0], ROTTEN_SAKURA_color_range[1])
    DUST_SAKURA_colors = cg.select_uniform_color(select_DUST_SAKURA, DUST_SAKURA_color_range[0], DUST_SAKURA_color_range[1])
    FRESH_SAKURA_colors = cg.select_uniform_color(select_FRESH_SAKURA, FRESH_SAKURA_color_range[0], FRESH_SAKURA_color_range[1])

    hex_colors[select_ROTTEN_SAKURA] = ROTTEN_SAKURA_colors 
    hex_colors[select_DUST_SAKURA] = DUST_SAKURA_colors 
    hex_colors[select_FRESH_SAKURA] = FRESH_SAKURA_colors 

    
left_STREET_END = vertices[2]
right_STREET_END = vertices[3]

# ── SIDEWALL ─────────────────────────────────────────────────────────────    
side_row_start = -1 if "2nd" in cg_time else start_row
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
if cg_time == "000":
    select_FALLING_SAKURA = np.zeros(len(hex_rc_arr), dtype=bool)
    select_FALLING_SAKURA[rng.choice(len(hex_rc_arr), size=100, replace=False)] = True
    FALLING_SAKURA_colors = cg.select_uniform_color(select_FALLING_SAKURA,FALLING_SAKURA_color_range[0], FALLING_SAKURA_color_range[1])
    hex_colors[select_FALLING_SAKURA] = FALLING_SAKURA_colors
    
    
    
    left_forearm = cg.draw_slope_0p5_diagonal(left_albow_start[0], left_albow_start[1], left_albow_start[0]+n, left_down= False, 
                                         right_down=True , left_up= False , right_up=False)
    

    right_forearm = cg.draw_slope_0p5_diagonal(right_albow_start[0], right_albow_start[1], right_albow_start[0]+n, left_down=True , 
                                         right_down=False, left_up= False , right_up=False)
    select_limb = cg.select_mask(left_forearm+right_forearm, hex_rc_arr)
    limb_colors = cg.select_normal_color(select_limb, cg.hex_to_rgb(limb_color), np.ones(3)*sigma_color*3)
    #print(left_forearm, right_forearm)
    
    
if "1st" in cg_time:
    select_RIVER = [row <start_row-1 and row >=start_row-4 for row, col in hex_rc_arr]
    RIVER_colors = cg.select_normal_color(select_RIVER, cg.hex_to_rgb("#ade4ff"), np.ones(3)*sigma_color)
    hex_colors[select_RIVER] = RIVER_colors 

    left_forearm = cg.draw_slope_0p5_diagonal(left_albow_start[0], left_albow_start[1], left_albow_start[0]-n, left_down= False, 
                                         right_down=False , left_up= True  , right_up=False)
    right_forearm = cg.draw_slope_0p5_diagonal(right_albow_start[0], right_albow_start[1], right_albow_start[0]-n, left_down= False, 
                                         right_down=False, left_up= False , right_up= True )
    select_limb = cg.select_mask(left_forearm+right_forearm, hex_rc_arr)
    limb_colors = cg.select_normal_color(select_limb, cg.hex_to_rgb(limb_Color), np.ones(3)*sigma_color*3)
    
    HEAD_TOP_ROW = min(r for r,c in head)
    HEAD_LEFT_TOP = min(c for r,c in head if r ==HEAD_TOP_ROW )
    HEAD_RIGHT_TOP = max(c for r,c in head if r ==HEAD_TOP_ROW )
    left_HAT_LINE, right_HAT_LINE, start_HAT_LINE, end_HAT_LINE, HAT_LINE_bound_region, HAT_vertices = cgd.draw_trapezoid(HEAD_TOP_ROW-2, 
                                                                                              HEAD_LEFT_TOP, HEAD_RIGHT_TOP, 
                                                                                              HEAD_TOP_ROW+1)
    HAT = HAT_LINE_bound_region+cg.horizontal_lines([(HAT_vertices[-1][0], (HAT_vertices[-2][1]-2, HAT_vertices[-1][1]+2))])
    select_HAT = cg.select_mask(HAT, hex_rc_arr)
    HAT_colors = cg.select_normal_color(select_HAT, cg.hex_to_rgb("#aaa573"), np.ones(3)*sigma_color*3)
    

if "2nd" in cg_time:
    print(sigma_color)
    select_WALL = [col >=start_col[1] for row, col in hex_rc_arr]
    WALL_colors = cg.select_normal_color(select_WALL, cg.hex_to_rgb(frontwall_color), np.ones(3)*sigma_color)

    hex_colors[select_WALL] = WALL_colors 
    
    select_WINDOW = cg.select_mask(
                                   cg.draw_block((0,(14,24)), 3)+cg.draw_block((0,(28,34)), 22),
#                                   cg.draw_block((0,(33,34)), 4)+cg.draw_block((7,(28,31)), 13)+
#                                   cg.draw_block((17,(28,29)), 22)+cg.draw_block((17,(32,34)), 22),
                                   hex_rc_arr)
    WINDOW_colors = cg.select_normal_color(select_WINDOW, cg.hex_to_rgb("#2f2d2a"), np.ones(3)*sigma_color_details)
    hex_colors[select_WINDOW] = WINDOW_colors 
    
    select_WINDOWSILL = cg.select_mask(cg.draw_block((4,(13,25)),5)+
                                       cg.draw_block((0,(28,29)),22)+
                                       cg.draw_block((0,(30,31)),22),hex_rc_arr)
    hex_colors[select_WINDOWSILL] = [0,0,0] 
    
   
    select_LIGHT = cg.select_mask(cg.draw_block((1,(3,3)), 4)+cg.draw_block((0,(2,2)), 6)+cg.draw_block((0,(0,0)), 8)+
                                   cg.hex_neighbours_n(3,9, n=1, keep_origin = True), hex_rc_arr)
    LIGHT_colors = cg.select_normal_color(select_LIGHT, cg.hex_to_rgb("#ffd647"), np.ones(3)*sigma_color_details)
    hex_colors[select_LIGHT] = LIGHT_colors 
    
    left_forearm = cg.horizontal_lines([(left_albow_start[0], (left_albow_start[1], left_albow_start[1]-n))])
    right_forearm = cg.horizontal_lines([(right_albow_start[0], (right_albow_start[1], right_albow_start[1]-n))])
    select_limb = cg.select_mask(left_forearm+right_forearm, hex_rc_arr)
    limb_colors = cg.select_normal_color(select_limb, cg.hex_to_rgb(limb_Color), np.ones(3)*sigma_color_details)
    

if "3rd" in cg_time: #if cg_time == "" or cg_time == "4th":
    
    HANDRAILS = cg.draw_slope_8p3_diagonal(start_row-1, start_col[0], end_row, 
                                          left_down=True, right_down=False, left_up=False, right_up=False)
    VALID_HANDRAILS = list(set([HANDRAIL  for HANDRAIL in HANDRAILS if HANDRAIL in hex_rc_arr]))
    
    down_HANDRAILS = []
    for H in VALID_HANDRAILS:
        result = left_STREET_LINE_col_to_row.get(H[1])
        if result is None: 
            result = left_STREET_LINE_col_to_row.get(H[1]+1)
        if result is None: 
            result =  end_row
        down_H = cg.draw_block((H[0],(H[1],H[1]+1)),result)
        down_HANDRAILS.extend(down_H)
    select_HANDRAILS = cg.select_mask(down_HANDRAILS+VALID_HANDRAILS, hex_rc_arr)
    HANDRAILS_colors = cg.select_normal_color(select_HANDRAILS, cg.hex_to_rgb(street_line_color), np.ones(3)*sigma_color)
    hex_colors[select_HANDRAILS] = HANDRAILS_colors 
          
    select_BUILDINGS = cg.select_mask(cg.horizontal_lines([( start_row, (0,9)) ])+ cg.horizontal_lines([( start_row-1, (0,4)) ])
                                      + cg.horizontal_lines([( start_row-2, (0,1)) ])+cg.horizontal_lines([( start_row+1, (0,3)) ])+
                                      [(4,4), (5,8), (3,0)], hex_rc_arr)
    BUILDINGS_colors = cg.select_normal_color(select_BUILDINGS, cg.hex_to_rgb(main_road_color), np.ones(3)*sigma_color)
    hex_colors[select_BUILDINGS] = BUILDINGS_colors 
     
    
    left_forearm = cg.draw_slope_0p5_diagonal(left_albow_start[0], left_albow_start[1], left_albow_start[0]-n, left_down=True , 
                                         right_down=False , left_up= True , right_up=False)
    right_forearm = cg.draw_slope_0p5_diagonal(right_albow_start[0], right_albow_start[1], right_albow_start[0]-n, left_down= False, 
                                         right_down=False, left_up= False , right_up= True )
    select_limb = cg.select_mask(left_forearm+right_forearm, hex_rc_arr)
    limb_colors = cg.select_normal_color(select_limb, cg.hex_to_rgb(limb_Color), np.ones(3)*sigma_color*3)
    
    
hex_colors[select_character] = char_colors
hex_colors[select_limb] = limb_colors

if "1st" in cg_time:
    hex_colors[select_HAT] = HAT_colors


pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)



plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')