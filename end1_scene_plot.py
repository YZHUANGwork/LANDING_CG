import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap
import cg_plot_fn as cg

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


cg_time = "001"
cg_name ='end1_scene_'+cg_time+'.'+DOC

if cg_time == "000":
    BKGD_COLOR = "#e7e2ff"
    hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color)  
    
    select_SKY =  [row<=8 for row, col in hex_rc_arr]
    SKY_colors = cg.select_normal_color(select_SKY,[1,1,1], np.ones(3)*sigma_color)
    hex_colors[select_SKY] = SKY_colors 
    
    
    select_FALLPETAL = np.zeros(len(hex_rc_arr), dtype=bool)
    select_FALLPETAL[rng.choice(len(hex_rc_arr), size=100, replace=False)] = True
    FALLPETAL_colors = cg.select_uniform_color(select_FALLPETAL, [0.90, 0.72, 0.74], [0.98, 0.84, 0.86])
    hex_colors[select_FALLPETAL] = FALLPETAL_colors
    
if cg_time == "001":
    BKGD_COLOR = "#57113d"
    hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), 
                                                                np.ones(3)*sigma_color*3)  

    
if cg_time == "002":
    
    
    row_boundary =  15

    # ── street COLORS ─────────────────────────────────────────────────────────────
    select_SAKURA = np.zeros(len(hex_rc_arr), dtype=bool)
    select_SAKURA[rng.choice(len(hex_rc_arr), size=250, replace=False)] = True
    SAKURA_colors = cg.select_uniform_color(select_SAKURA, [0.62, 0.38, 0.38], [0.72, 0.48, 0.48])
    hex_colors[select_SAKURA] = SAKURA_colors
    
    select_DUST = np.zeros(len(hex_rc_arr), dtype=bool)
    select_DUST[rng.choice(len(hex_rc_arr), size=200, replace=False)] = True
    DUST_colors = cg.select_uniform_color(select_DUST, [0.68, 0.58, 0.54], [0.78, 0.68, 0.64])
    hex_colors[select_DUST] = DUST_colors
    
    select_PETAL = np.zeros(len(hex_rc_arr), dtype=bool)
    select_PETAL[rng.choice(len(hex_rc_arr), size=300, replace=False)] = True
    PETAL_colors = cg.select_uniform_color(select_PETAL, [0.88, 0.55, 0.65], [1, 0.82, 0.85])
    hex_colors[select_PETAL] = PETAL_colors
    
    select_FALLPETAL = np.zeros(len(hex_rc_arr), dtype=bool)
    select_FALLPETAL[rng.choice(len(hex_rc_arr), size=100, replace=False)] = True
    FALLPETAL_colors = cg.select_uniform_color(select_FALLPETAL, [0.90, 0.72, 0.74], [0.98, 0.84, 0.86])
    hex_colors[select_FALLPETAL] = FALLPETAL_colors
    
    #vacuum area = ~(select_SAKURA+select_DUST+select_PETAL+select_FALLPETAL)
    select_ROAD = cg.select_mask(
        cg.draw_slope_0p5_diagonal(0, 13, 22,  left_down=True, right_down=False, left_up=False, right_up=False)+
        cg.draw_slope_0p5_diagonal(0, 20, 22,  left_down=False, right_down=True, left_up=False, right_up=False), 
        hex_rc_arr)
    ROAD_colors = cg.select_normal_color(select_ROAD, cg.hex_to_rgb('#9a8984'), np.ones(3)*sigma_color)
    hex_colors[select_ROAD] = ROAD_colors
    
    select_BALL = cg.select_mask(cg.hex_neighbours_n(3, 16, n=10, keep_origin = True), hex_rc_arr)
    BALL_colors = cg.select_normal_color(select_BALL, cg.hex_to_rgb('#11040d'), np.ones(3)*sigma_color)
    hex_colors[select_BALL] = BALL_colors 

    
# ── FIGURE ────────────────────────────────────────────────────────────────────
pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, alpha = 0.8, zorder=z_order_max-1)


plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')
