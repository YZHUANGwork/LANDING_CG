import numpy as np
import matplotlib
import math
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap

rng = np.random.default_rng(42)

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection


def make_hex_scene(IMG_W=1280, IMG_H=720, HEX_R=22, DPI=100, hex_index = True, z_order_max = 5):
    HEX_apothem = np.sqrt(3)/2 * HEX_R
    HEX_SIDE_LEN = HEX_R
    
    dx_hex_center = HEX_apothem * 2
    dy_hex_center = HEX_SIDE_LEN * 0.5 + HEX_R
    n_cols = int(IMG_W / dx_hex_center) + 3
    n_rows = int(IMG_H / dy_hex_center) + 3
    
    detail_info = [IMG_W, IMG_H, HEX_R, dx_hex_center, dy_hex_center]
    
    hex_vertex_angles = np.radians(np.arange(30., 390, 60))
    hex_vertex_coord = HEX_R * np.column_stack([np.cos(hex_vertex_angles), np.sin(hex_vertex_angles)])

    patches = []
    hex_center_coords = []
    hex_rc_arr = []

    for row_i in range(-1, n_rows):
        for col_i in range(-1, n_cols):
            x_hex_center = col_i * dx_hex_center + (HEX_apothem if row_i % 2 == 1 else 0)
            y_hex_center = row_i * dy_hex_center
            verts = hex_vertex_coord + np.array([x_hex_center, y_hex_center])
            patches.append(MplPolygon(verts, closed=True))
            hex_center_coords.append((x_hex_center, y_hex_center))
            hex_rc_arr.append((row_i, col_i))

    hex_center_coords = np.array(hex_center_coords)
    hex_ntotal = len(patches)
    hex_colors = np.full((hex_ntotal, 3), 0.96)

    fig, ax = plt.subplots(figsize=(IMG_W/DPI, IMG_H/DPI), dpi=DPI)
    fig.patch.set_facecolor('#f5f5f5')
    ax.set_facecolor('#f5f5f5')
    ax.set_xlim(0, IMG_W)
    ax.set_ylim(IMG_H, 0)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)

    pc = PatchCollection(patches, facecolor=hex_colors,
                         edgecolor='#cccccc', linewidth=0.4, zorder=0)
    ax.add_collection(pc)
    
    if hex_index:
        for i, (row_i, col_i) in enumerate(hex_rc_arr):
            x_hex_center, y_hex_center = hex_center_coords[i]
            if -HEX_R <= x_hex_center <= IMG_W + HEX_R and -HEX_R <= y_hex_center <= IMG_H + HEX_R:
                ax.text(x_hex_center, y_hex_center-3, str(row_i), ha='center', va='center', fontsize=3.5, color='#993333', zorder=z_order_max)
                ax.text(x_hex_center, y_hex_center+4, str(col_i), ha='center', va='center', fontsize=3.5, color='#333399', zorder=z_order_max)

        ax.add_collection(pc)
    
    
    return fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc, detail_info


def hex_neighbours(row, col):
    """6 neighbours for offset hex grid (flat-top pointy-top)."""
    if row % 2 == 0:
        return [
            (row-1, col-1), (row-1, col),
            (row,   col-1), (row,   col+1),
            (row+1, col-1), (row+1, col),
        ]
    else:
        return [
            (row-1, col),   (row-1, col+1),
            (row,   col-1), (row,   col+1),
            (row+1, col),   (row+1, col+1),
        ]
    

def hex_neighbours_n(row, col, n=1, keep_origin = True, return_frontier=False):
    region = {(row, col)}
    frontier = {(row, col)}
    for _ in range(n):
        new_frontier = set()
        for r, c in frontier:
            for nb in hex_neighbours(r, c):
                if nb not in region:
                    new_frontier.add(nb)
                    region.add(nb)
        frontier = new_frontier
    if keep_origin== False:
        region.discard((row, col))
    if return_frontier:
        return list(region), list(frontier)
    return list(region)


def world_metres_to_pixel(x,y, IMG_W, IMG_H):
    """
    Map a trajectory position (x, y) to pixel coordinates (px_x, px_y).
    (x,y) can be any two of the cartesian coordinate
    vertical is flipped because world-vertical points up but image-vertical points down.
    """
    px_x = (x - x.min()) / (x.max() - x.min()) * IMG_W
    px_y = (1.0 - (y - y.min()) / (y.max() - y.min())) * IMG_H
    return px_x, px_y


def world_metres_to_hex_index(x,y, detail_info):
    """
    Map arrays of physical positions (x_m, z_m) to flat hex indices.

    Steps:
      1. Convert world metres -> pixel coords via world_metres_to_pixel()
      2. Snap pixel-y to the nearest hex row  (divide by dy_hex_center)
      3. Snap pixel-x to the nearest hex col  (subtract odd-row stagger, divide by dx_hex_center)
      4. Look up (row, col) in rc_to_idx to get the flat hex index
    """
    IMG_W, IMG_H, HEX_R, dx_hex_center, dy_hex_center = detail_info
    px_x, px_y = world_metres_to_pixel(x,y, IMG_W, IMG_H)
    hex_row = np.round(px_y / dy_hex_center).astype(int)
    
    HEX_apothem = np.sqrt(3)/2 * HEX_R
    odd_row_stagger = np.where(hex_row % 2 == 1, HEX_apothem, 0.0)
    hex_col = np.round((px_x - odd_row_stagger) / dx_hex_center).astype(int)

    # nearest hex row
    hex_row = np.round(px_y / dy_hex_center).astype(int)

    # odd rows are staggered right by half a column width
    odd_row_stagger = np.where(hex_row % 2 == 1, HEX_apothem, 0.0)

    # nearest hex col
    hex_col = np.round((px_x - odd_row_stagger) / dx_hex_center).astype(int)

    
    return list(zip(hex_row, hex_col))#[(row1,col1), (row2,col2), (row3,col3), ...]


def get_number_of_terms(last_term, first_term, diff=1):
    return (last_term - first_term )/diff+1

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) / 255 for i in (0, 2, 4))
    
def select_normal_color(select, rgb_mean, rgb_std):
    n_color  = sum(select)
    colors = np.column_stack([
    rng.normal(rgb_mean[0], rgb_std[0], n_color),
    rng.normal(rgb_mean[1], rgb_std[1], n_color),
    rng.normal(rgb_mean[2], rgb_std[2], n_color),
    ]).clip(0, 1)
    return colors


def select_uniform_color(select, rgb_start, rgb_end):
    n_color  = sum(select)
    colors = np.column_stack([
    rng.uniform(rgb_start[0], rgb_end[0], n_color),
    rng.uniform(rgb_start[1], rgb_end[1], n_color),
    rng.uniform(rgb_start[2], rgb_end[2], n_color),
    ]).clip(0, 1)
    return colors

def select_mask(sub_coord, total_coord):
    sub_rcs = set(map(tuple, sub_coord))
    mask = np.array([tuple(rc) in sub_rcs for rc in total_coord])
    return mask

def horizontal_lines(lines_info):
    result = []
    for row, (col_1, col_2) in lines_info:
        col_start = min(col_1, col_2)
        col_end = max(col_1, col_2)
        result.extend((row, col) for col in range(col_start, col_end + 1))
    return result

def draw_block(line_info, end_row):
    """
    Generate a filled hexagonal block between two rows.

    Starting from a horizontal line of hexes, extends it row by row
    toward end_row, adjusting column bounds at each step to account
    for the hex grid's alternating row offset. Returns all hex
    coordinates covered by the block.

    Parameters
    ----------
    line_info : tuple (start_row, (col1, col2))
        The starting row and the inclusive column range of the first line.
    end_row : int
        The row to extend toward (exclusive). Can be above or below start_row.

    Returns
    -------
    Result of horizontal_lines() — all hex (row, col) coordinates in the block.
    """
    
    start_row, (orig_col1, orig_col2) = line_info
    result = [tuple(line_info)]
    step = 1 if end_row > start_row else -1
    for row in range(start_row, end_row, step):
        if start_row % 2 == 1:
            next_cols = (orig_col1+1, orig_col2) if row % 2 == 1 else (orig_col1, orig_col2)
        else:
            next_cols = (orig_col1, orig_col2-1) if row % 2 == 0 else (orig_col1, orig_col2)
        if next_cols[0] <= next_cols[1]:
            result.append((row + step, next_cols))
    return horizontal_lines(result)


def draw_slope_8p3_diagonal(start_row, start_col, end_row, left_down=True, right_down=True, left_up=True, right_up=True):
    
    step = 1 if end_row > start_row else -1
    shift = -1 if (left_down or left_up) else 1
    result = [(start_row, start_col)]
    
    for next_row in range(start_row + step, end_row + step, step):
        #print(draw_slope_1p5_diagonal(start_row, start_col, next_row, left_down, right_down, left_up, right_up))
        
        start_col = draw_slope_1p5_diagonal(start_row, start_col, next_row, left_down, right_down, left_up, right_up)[-1][1] + shift
        #print(start_col, start_row)
        start_row = next_row
        result.append((start_row, start_col))
        #print((start_row, start_col))
    
    return result

def draw_slope_1p5_diagonal(start_row, start_col, end_row, left_down=True, right_down=True, left_up=True, right_up=True):
    slope = 1.5
    is_odd = start_row % 2 == 1
    result = [(start_row, start_col)]
    
    def left_col(diff):
        d = abs(diff)
        return math.floor(start_col - d*slope + 0.5) if is_odd else math.ceil(start_col - d*slope - 0.5)
    
    def right_col(diff):
        d = abs(diff)
        return math.floor(start_col + d*slope + 0.5) if is_odd else math.ceil(start_col + d*slope - 0.5)
    
    if end_row > start_row:
        step = 1
        if left_down:
            result += [(row, left_col(row - start_row)) for row in range(start_row + step, end_row + step, step)]
        if right_down:
            result += [(row, right_col(row - start_row)) for row in range(start_row + step, end_row + step, step)]
    
    if end_row < start_row:
        step = -1
        if left_up:
            result += [(row, left_col(row - start_row)) for row in range(start_row + step, end_row + step, step)]
        if right_up:
            result += [(row, right_col(row - start_row)) for row in range(start_row + step, end_row + step, step)]
    
    return result



def draw_slope_0p5_diagonal(start_row, start_col, end_row, left_down=True, right_down=True, left_up=True, right_up=True):
    is_odd = start_row % 2 == 1
    result = [(start_row, start_col)]
    for row in range(min(start_row, end_row), max(start_row, end_row) + 1):
        if row == start_row:
            continue
        rows_away = abs(row - start_row)
        if row > start_row:
            if left_down:  result.append((row, start_col - (math.floor(rows_away/2) if is_odd else math.ceil(rows_away/2))))
            if right_down: result.append((row, start_col + (math.ceil(rows_away/2) if is_odd else math.floor(rows_away/2))))
        if row < start_row:
            if left_up:    result.append((row, start_col - (math.floor(rows_away/2) if is_odd else math.ceil(rows_away/2))))
            if right_up:   result.append((row, start_col + (math.ceil(rows_away/2) if is_odd else math.floor(rows_away/2))))
    return result
    

def random_walks(start, n_walks, hex_rc_arr, down_weight=1, left_weight=1, right_weight=1, up_weight=1, seed=None):

    valid_cells = {tuple(rc) for rc in hex_rc_arr}

    def _single_walk(start_row_i, start_col_i):
        path = []
        row_i, col_i = start_row_i, start_col_i
        visited = set()

        while True:
            path.append((row_i, col_i))
            visited.add((row_i, col_i))

            nbrs = hex_neighbours(row_i, col_i)
            weighted = []
            for nr, nc in nbrs:
                if (nr, nc) in visited or (nr, nc) not in valid_cells:
                    continue
                if nr > row_i:
                    w = down_weight
                elif nr < row_i:
                    w = up_weight
                elif nc < col_i:
                    w = left_weight
                else:
                    w = right_weight
                weighted.extend([(nr, nc)] * w)

            if not weighted:
                break

            row_i, col_i = weighted[rng.integers(len(weighted))]

        return path

    rng = np.random.default_rng(seed)
    start_row_i, start_col_i = start
    return [_single_walk(start_row_i, start_col_i) for _ in range(n_walks)]