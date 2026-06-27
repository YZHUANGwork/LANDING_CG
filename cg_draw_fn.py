import numpy as np
import matplotlib
import math
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap
import cg_plot_fn as cg

rng = np.random.default_rng(42)

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection
from collections import defaultdict

def remove_inner_coords(arr):
    rows = defaultdict(list)
    for r, c in arr:
        rows[r].append(c)
    
    removed = []
    n_to_remove = None

    for row in sorted(rows.keys(), reverse=True):
        cols = sorted(rows[row])
        inner_cols = cols[1:-1]  # strip the two edge columns

        if n_to_remove is None:
            n_to_remove = len(inner_cols)  # bottom row: remove all inner

        if n_to_remove < 1:
            break

        n = min(n_to_remove, len(inner_cols))
        start = (len(inner_cols) - n) // 2   # center the slice
        to_remove = inner_cols[start : start + n]

        for c in to_remove:
            removed.append((row, c))

        n_to_remove -= 1

    return removed


def draw_trapezoid(start_row, start_left_col, start_right_col, end_row, slope = '0.5'):
    
    left_line_dir = [True, False, False, False]
    right_line_dir = [False, True, False, False]
    if end_row<start_row:
        left_line_dir = [ False, False,True, False]
        right_line_dir = [False,  False,True, False]
    
    if slope == '0.5':
        
        left_LINE  = cg.draw_slope_0p5_diagonal(start_row, start_left_col, end_row, 
                                          left_down=left_line_dir[0], 
                                          right_down=left_line_dir[1], 
                                          left_up=left_line_dir[2], 
                                          right_up=left_line_dir[3])
    
        right_LINE = cg.draw_slope_0p5_diagonal(start_row, start_right_col, end_row, 
                                          left_down=right_line_dir[0], 
                                          right_down=right_line_dir[1] , 
                                          left_up=right_line_dir[2], 
                                          right_up=right_line_dir[3])
    if slope == '1.5':
        left_LINE  = cg.draw_slope_1p5_diagonal(start_row, start_left_col, end_row, 
                                          left_down=left_line_dir[0], 
                                          right_down=left_line_dir[1], 
                                          left_up=left_line_dir[2], 
                                          right_up=left_line_dir[3])
    
        right_LINE = cg.draw_slope_1p5_diagonal(start_row, start_right_col, end_row, 
                                          left_down=right_line_dir[0], 
                                          right_down=right_line_dir[1] , 
                                          left_up=right_line_dir[2], 
                                          right_up=right_line_dir[3])
    if slope == '8/3':
        left_LINE  = cg.draw_slope_8p3_diagonal(start_row, start_left_col, end_row, 
                                          left_down=left_line_dir[0], 
                                          right_down=left_line_dir[1], 
                                          left_up=left_line_dir[2], 
                                          right_up=left_line_dir[3])
    
        right_LINE = cg.draw_slope_8p3_diagonal(start_row, start_right_col, end_row, 
                                          left_down=right_line_dir[0], 
                                          right_down=right_line_dir[1] , 
                                          left_up=right_line_dir[2], 
                                          right_up=right_line_dir[3])
    end_left_vertex  = (end_row, min(c for r, c in left_LINE if r ==end_row))                      
    end_right_vertex = (end_row, max(c for r, c in right_LINE if r ==end_row))    
    print('end_left_vertex=',end_left_vertex, 'end_right_vertex = ',end_right_vertex)
    
    sorted_left_LINE  = sorted(left_LINE,  key=lambda x: x[0])
    sorted_right_LINE = sorted(right_LINE, key=lambda x: x[0])
    
    entire_region = cg.horizontal_lines([( r1, (c1, c2)) 
                                            for (r1, c1), (r2, c2) in zip(sorted_left_LINE, sorted_right_LINE)])
    
    start_LINE = cg.horizontal_lines([( start_row, (start_left_col, start_right_col)) ])
    end_LINE = cg.horizontal_lines([( end_row, (end_left_vertex[1], end_right_vertex[1])) ])
    
    return left_LINE, right_LINE, start_LINE, end_LINE, entire_region, [(start_row, start_left_col), 
                                                                        (start_row, start_right_col),
                                                                        end_left_vertex, 
                                                                        end_right_vertex]
