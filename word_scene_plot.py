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

sigma_color = 0.03

cg_time = "003"
if cg_time == "000":
    BKGD_COLOR = '#ff0000'
    WORD_COLOR ='#00fff7'
    sigma_color*=5
elif cg_time == "001":
    BKGD_COLOR = '#0f4f4d'
    WORD_COLOR ='#f9ff8a'
    sigma_color*=5
elif cg_time == "002":
    BKGD_COLOR ="#57113d"
    WORD_COLOR =  "#e7e2ff"
    sigma_color*=3
elif cg_time == "003":
    BKGD_COLOR ="#ffffff"
    WORD_COLOR =  '#ff48a6'
    sigma_color*=3
    print(BKGD_COLOR)

hex_colors[[True]*len(hex_rc_arr)] = cg.select_normal_color([True]*len(hex_rc_arr), cg.hex_to_rgb(BKGD_COLOR), np.ones(3)*sigma_color)  


    
    
if '002' in cg_time:
    print('exclamation  mark')
    MARK = cg.hex_neighbours_n(5,29, n=2, keep_origin = True)+cg.draw_block((5+2+1, (29, 30)), 12
                                                                           )+cg.hex_neighbours_n(15,29, n=1, keep_origin = True
                                                                                                )
else:
    print('question mark')
    MARK = [(r,c) for r,c in cg.hex_neighbours_n(5,29, n=2, keep_origin = False, return_frontier=True )[-1]
                    if c>=29]+cg.draw_block((5+2, (29,30)), 12)+[(14, 30 )]
    
select_WORDS = cg.select_mask(cg.draw_block((3, (3,4)), 12)+cg.horizontal_lines([(12, (3,7))])+
                           cg.draw_block((3, (9,10)), 12)+cg.draw_block((3, (12,13)), 12)+cg.horizontal_lines([(12, (10,12))])+
                           
                           cg.draw_block((4, (16, 17)), 11)+cg.horizontal_lines([(3, (17, 19))])+cg.horizontal_lines([(12, (17, 19))])+
                           cg.draw_block((3, (21,22)), 12)+
                           cg.draw_slope_0p5_diagonal(7,23, 3,  
                                               left_down=False, right_down=False , left_up=False, right_up=True )+
                           cg.draw_slope_0p5_diagonal(7,23, 12,  
                                               left_down=False, right_down= True, left_up=False, right_up=False)+
                           MARK
                                  
                           , hex_rc_arr)
    
WORDS_colors = cg.select_normal_color(select_WORDS, cg.hex_to_rgb(WORD_COLOR), np.ones(3)*sigma_color)
hex_colors[select_WORDS] = WORDS_colors 



            
cg_name ="word_"+cg_time+"."+DOC
print(cg_name)

pc = PatchCollection(patches, facecolor=hex_colors,
                        edgecolor='#bbba90', linewidth=0.4, zorder=z_order_max-1)



plt.savefig('CG/'+cg_name, dpi=DPI, bbox_inches='tight')
print('saved')