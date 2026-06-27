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

def draw_body(start_center_row, start_center_col, n = 2, start = 'head'):
    center_col = start_center_col
    print(start)
    if start == 'head':
        
        head_center_row = start_center_row 
        body_center_row = head_center_row+n+1+n+1
        thigh_center_row = body_center_row+n+1+n+1
    elif start == 'thigh':
        thigh_center_row = start_center_row
        body_center_row = thigh_center_row-(n+1+n+1)
        head_center_row = body_center_row -(n+1+n+1)
    elif start == 'body':
        body_center_row = start_center_row
        head_center_row = body_center_row -(n+1+n+1)
        thigh_center_row = body_center_row+n+1+n+1
        
    head = cg.hex_neighbours_n(head_center_row,center_col, n=n, keep_origin = True)
    head_bottom_r = head_center_row+n
    head_bottom_line_info = (max(r for r, c in head), 
                             (min(c for r, c in head if r ==head_bottom_r), max(c for r, c in head if r ==head_bottom_r))
                            )
    neck = cg.draw_block(head_bottom_line_info, head_bottom_line_info[0]+1)#+n-1)
    neck_valid = [x for x in neck if x not in head]
    
    
    body = cg.hex_neighbours_n(body_center_row,center_col, n=n, keep_origin = True)    
    body_bottom_r = body_center_row+n
    body_bottom_line_info = (max(r for r, c in body), 
                             (min(c for r, c in body if r ==body_bottom_r), max(c for r, c in body if r ==body_bottom_r))
                            )
    pelvis = cg.draw_block(body_bottom_line_info, body_bottom_line_info[0]+1)
    pelvis_valid = [x for x in pelvis if x not in body]
    
    thigh = cg.hex_neighbours_n(thigh_center_row,center_col, n=n, keep_origin = True)    
    
    return head, neck_valid, body, pelvis_valid, thigh, [center_col, head_center_row, body_center_row, thigh_center_row]

def draw_hair(head, head_center_row, n, char):
    if char == 'boss':
        head_bottom_r = head_center_row+n
        hair_left_start  = (head_center_row, min(c for r, c in head if r ==head_center_row))                      
        hair_right_start = (head_center_row, max(c for r, c in head if r ==head_center_row))    
        
        left_hair_tot = cg.draw_slope_0p5_diagonal(hair_left_start[0], hair_left_start[1], head_bottom_r, left_down=True , 
                                         right_down=False, left_up= False, right_up=False)

        right_hair_tot = cg.draw_slope_0p5_diagonal(hair_right_start[0], hair_right_start[1], head_bottom_r, left_down= False, 
                                         right_down=True , left_up= False, right_up=False)

        return left_hair_tot, right_hair_tot
    if char == 'manager':
        head_top_r = head_center_row-n

        hair_left_start  = (head_top_r, min(c for r, c in head if r ==head_top_r))                      
        hair_right_start = (head_top_r, max(c for r, c in head if r ==head_top_r))    

        #head_top = [(r, c) for r, c in head if r == min(r for r, c in head)]
        #head_top_left, head_top_right = min(head_top, key=lambda x: x[1]), max(head_top, key=lambda x: x[1])

        hair_left = cg.draw_slope_0p5_diagonal(hair_left_start[0], hair_left_start[1], hair_left_start[0]-(n-1), left_down= False, 
                                         right_down=False, left_up=True , right_up=False)

        hair_right = cg.draw_slope_0p5_diagonal(hair_right_start[0], hair_right_start[1], hair_right_start[0]-(n-1), left_down= False, 
                                         right_down=False, left_up= False, right_up=True )

        hair_left_flat = cg.horizontal_lines([(min(hair_left, key=lambda x: x[0])[0], 
                                              (min(hair_left, key=lambda x: x[0])[1]-(n-1), min(hair_left, key=lambda x: x[0])[1])
                                             )])
        hair_right_flat = cg.horizontal_lines([(min(hair_right, key=lambda x: x[0])[0], 
                                               (min(hair_right, key=lambda x: x[0])[1]+(n-1), min(hair_right, key=lambda x: x[0])[1])
                                             )])
        #print(min(hair_left, key=lambda x: x[0]), min(hair_right, key=lambda x: x[0]))
        #print(hair_left_flat, hair_right_flat)
        hair_left_down_start, hair_right_down_start= min(hair_left_flat, key=lambda x: x[1]), max(hair_right_flat, key=lambda x: x[1])
        hair_left_down = cg.draw_slope_0p5_diagonal(hair_left_down_start[0], hair_left_down_start[1], 
                                                  hair_left_down_start[0]+(n+1), 
                                                  left_down= True, right_down=False, left_up=False , right_up=False)
        hair_right_down = cg.draw_slope_0p5_diagonal(hair_right_down_start[0], hair_right_down_start[1], 
                                                  hair_right_down_start[0]+(n+1), 
                                                  left_down= False, right_down=True, left_up=False , right_up=False)

        hair_left_down_flat = cg.horizontal_lines([(max(hair_left_down, key=lambda x: x[0])[0], 
                                              (max(hair_left_down, key=lambda x: x[0])[1]-n, max(hair_left_down, key=lambda x: x[0])[1])
                                             )])
        hair_right_down_flat = cg.horizontal_lines([(max(hair_right_down, key=lambda x: x[0])[0], 
                                              (max(hair_right_down, key=lambda x: x[0])[1]+n, max(hair_right_down, key=lambda x: x[0])[1])
                                             )])
        hair_left_down_up_start = min(hair_left_down_flat, key=lambda x: x[1])
        hair_right_down_up_start = max(hair_right_down_flat, key=lambda x: x[1])

        hair_left_down_up = cg.draw_slope_0p5_diagonal(hair_left_down_up_start[0], hair_left_down_up_start[1], 
                                                  hair_left_down_up_start[0]-(n-1), 
                                                  left_down= False, right_down=False, left_up=True  , right_up=False)
        hair_right_down_up = cg.draw_slope_0p5_diagonal(hair_right_down_up_start[0], hair_right_down_up_start[1], 
                                                  hair_right_down_up_start[0]-(n-1), 
                                                  left_down= False, right_down=False, left_up= False , right_up=True )

        left_hair_tot = hair_left+hair_left_flat+hair_left_down+hair_left_down_flat+hair_left_down_up
        right_hair_tot = hair_right+hair_right_flat+hair_right_down+hair_right_down_flat+hair_right_down_up
        return left_hair_tot, right_hair_tot
    else:
        return []

def draw_shoulder(body, n, char):
    body_top_r = min(r for r, c in body)
    body_bottom_r = max(r for r, c in body)
    
    left_shoulder  = (body_top_r, min(c for r, c in body if r ==body_top_r))                 
    right_shoulder = (body_top_r, max(c for r, c in body if r ==body_top_r))
    shoulder_extensions = math.ceil(n/2)
    
    
    left_arm_tot = []
    right_arm_tot = []
    #print(left_shoulder[0])
    for shoulder_extension in range(shoulder_extensions):
        left_arm = cg.draw_slope_0p5_diagonal(left_shoulder[0], left_shoulder[1]-shoulder_extension-1, 
                                             body_bottom_r-shoulder_extension, 
                                            left_down=True, right_down=False, left_up=False, right_up=False)
        right_arm = cg.draw_slope_0p5_diagonal(right_shoulder[0], right_shoulder[1]+shoulder_extension+1, 
                                              body_bottom_r-shoulder_extension, 
                                             left_down=False, right_down=True, left_up=False, right_up=False)
        left_arm_tot+=left_arm
        right_arm_tot+=right_arm
        if shoulder_extension == 0:
            left_albow_start = max(left_arm, key=lambda x: x[0])
            right_albow_start = max(right_arm, key=lambda x: x[0])
    if char == 'manager':
        left_shoulder_start = (body_top_r, min(c for r, c in left_arm if r == body_top_r))
        right_shoulder_start = (body_top_r, max(c for r, c in right_arm if r == body_top_r))

        #print(left_shoulder_start, right_shoulder_start)
        left_shoulder_ext = cg.draw_slope_0p5_diagonal(left_shoulder_start[0], left_shoulder_start[1]-1, 
                                                  left_shoulder_start[0]+(n-1), 
                                                  left_down= True  , right_down=False, left_up=False , right_up=False)
        right_shoulder_ext = cg.draw_slope_0p5_diagonal(right_shoulder_start[0], right_shoulder_start[1]+1, 
                                                  right_shoulder_start[0]+(n-1), 
                                                  left_down= False, right_down=True , left_up= False , right_up= False)
        left_arm_tot+=left_shoulder_ext
        right_arm_tot+=right_shoulder_ext
    
    return left_arm_tot, right_arm_tot, left_albow_start, right_albow_start


def draw_calf(thigh, thigh_center_row, n, char):   
    if char == 'deliverer':
        print('char deliverer, has no leg feature')
        sk_row = thigh_center_row+1
        sk_left_start =  (sk_row, min(c for r, c in thigh if r == sk_row))
        sk_right_start = (sk_row, max(c for r, c in thigh if r == sk_row))
        sk_end_row = thigh_center_row+3*n
        sk_left = cg.draw_slope_0p5_diagonal(sk_left_start[0], sk_left_start[1], sk_end_row, 
                                           left_down= True ,  right_down=False, left_up= False, right_up=False)

        sk_right = cg.draw_slope_0p5_diagonal(sk_right_start[0], sk_right_start[1], sk_end_row, 
                                            left_down= False, right_down=True , left_up= False, right_up= False)
        sorted_sk_left  = sorted(sk_left,  key=lambda x: x[0])
        sorted_sk_right = sorted(sk_right, key=lambda x: x[0])


        sk_region = cg.horizontal_lines([( r1, (c1, c2)) for (r1, c1), (r2, c2) in zip(sorted_sk_left, sorted_sk_right)])
        return sk_region
    else:
        print('char not deliverer, has leg feature')
        
        thigh_bottom_r =  max(r for r, c in thigh)
        left_knee  = (thigh_bottom_r, min(c for r, c in thigh if r ==thigh_bottom_r))                      
        right_knee = (thigh_bottom_r, max(c for r, c in thigh if r ==thigh_bottom_r))    
        ankle_row = thigh_bottom_r+n
        knee_extensions = math.ceil(n/2)
        
        left_calf_tot = []
        right_calf_tot = []

        left_start_ = (thigh_bottom_r, min(c for r, c in thigh if r ==thigh_bottom_r))
        right_start_= (thigh_bottom_r, max(c for r, c in thigh if r ==thigh_bottom_r)) 
        for calf_thick in range(knee_extensions ):
            left_calf = cg.draw_slope_0p5_diagonal(left_start_[0], left_start_[1]-1, ankle_row, left_down=False, 
                                             right_down=True, left_up=False, right_up=False)
            right_calf = cg.draw_slope_0p5_diagonal(right_start_[0], right_start_[1]+1, ankle_row, left_down=True , 
                                         right_down=False, left_up=False, right_up=False)

            if calf_thick == 0:
                left_ankle = max(left_calf, key=lambda x: x[0])
                right_ankle = max(right_calf, key=lambda x: x[0])
            left_calf_tot += left_calf
            left_start_ = left_calf[math.floor(len(left_calf)/2)]

            right_calf_tot += right_calf
            right_start_ = right_calf[math.floor(len(right_calf)/2)]
        

        return left_calf_tot, right_calf_tot, left_knee, right_knee, left_ankle, right_ankle

def modify_head(head, n, head_center_row, head_center_col, char):
    if char == 'wanderer':
        head_remove = cg.hex_neighbours_n(head_center_row, head_center_col, n=n//2, keep_origin = True)
        head_final = [x for x in head if x not in head_remove]
        return head_final 

    if char == 'deliverer':
        _, head_remove = cg.hex_neighbours_n(head_center_row,head_center_col, n=n-1, keep_origin = False, return_frontier=True)
        head_final = [x for x in head if x not in head_remove]
        return head_final 

    if char == 'manager' or char == 'boss':
        return head

def modify_pelvis(pelvis,  char):
    if char == 'wanderer':
        return pelvis
    if char == 'deliverer':
        return pelvis
    if char == 'manager' or char == 'boss':
        pelvis_left, pelvis_right = min(pelvis, key=lambda x: x[1]), max(pelvis, key=lambda x: x[1])
        pelvis_tot = pelvis+[(pelvis_left[0], pelvis_left[1] - 1), (pelvis_right[0], pelvis_right[1] + 1)]
        return pelvis_tot


def modify_thigh(thigh, thigh_center_row, char):
    if char == 'wanderer' or char == 'manager':
        thigh_bottom_r =  max(r for r, c in thigh)
        thigh_remove = cgd.remove_inner_coords(thigh)
        thigh_final = [x for x in thigh if x not in thigh_remove]
        return thigh_final 

    if char == 'deliverer':
        hip_left = (thigh_center_row, min(c for r, c in thigh if r == thigh_center_row))
        hip_right = (thigh_center_row, max(c for r, c in thigh if r == thigh_center_row))
        thigh_remove = [hip_left, hip_right]
        thigh_final = [x for x in thigh if x not in thigh_remove]
        return thigh_final 

    if char == 'boss':
        return thigh

def modify_legs(thigh, thigh_center_row, left_calf, right_calf, paw_row, n, char):
    if char == 'wanderer':
        return left_calf, right_calf
    if char == 'manager' or char == 'boss':
        thigh_bottom_r =  max(r for r, c in thigh)
        
        left_starting_pts = [(r, min(c for rr, c in thigh if rr == r)) for r in range(thigh_center_row, thigh_bottom_r + 1)]
        right_starting_pts = [(r, max(c for rr, c in thigh if rr == r)) for r in range(thigh_center_row, thigh_bottom_r + 1)]
        
        for (left_starting_pt, right_starting_pt) in zip(left_starting_pts, right_starting_pts):
            left_calf+=cg.draw_block((left_starting_pt[0], (left_starting_pt[1],left_starting_pt[1])), paw_row)
            right_calf+=cg.draw_block((right_starting_pt[0], (right_starting_pt[1],right_starting_pt[1])), paw_row)
                                                
        left_calf_final = list(set([x for x in left_calf if x not in thigh]))
        right_calf_final = list(set([x for x in right_calf if x not in thigh]))
        return left_calf_final, right_calf_final                            
    
def draw_feet(left_ankle, right_ankle, n, char):   
    left_foot = cg.draw_slope_0p5_diagonal(left_ankle[0], left_ankle[1], left_ankle[0]+n, left_down=True , 
                                     right_down=False, left_up=False, right_up=False)
    right_foot = cg.draw_slope_0p5_diagonal(right_ankle[0], right_ankle[1], right_ankle[0]+n, left_down=False, 
                                     right_down=True , left_up=False, right_up=False)
    
    left_paw_start= max(left_foot, key=lambda x: x[0])
    right_paw_start= max(right_foot, key=lambda x: x[0])
    paw_row = left_paw_start[0]
    if char == 'wanderer':
        foot_extensions = n-2
        left_foot_ext = cg.horizontal_lines([(left_paw_start[0], (left_paw_start[1], left_paw_start[1]-foot_extensions))])
        right_foot_ext = cg.horizontal_lines([(right_paw_start[0], (right_paw_start[1], right_paw_start[1]+foot_extensions))])
    
    elif char == 'manager' :
        foot_extensions = n-1
        left_foot_ext = cg.horizontal_lines([(left_paw_start[0], (left_paw_start[1], left_paw_start[1]-foot_extensions))])
        right_foot_ext = cg.horizontal_lines([(right_paw_start[0], (right_paw_start[1], right_paw_start[1]+foot_extensions))])
    elif char == 'boss':
        foot_extensions = n-1
        left_foot_ext = cg.horizontal_lines([(left_paw_start[0], 
                                              (left_paw_start[1], left_paw_start[1]-foot_extensions))]
                                           )+cg.draw_slope_0p5_diagonal(left_paw_start[0], 
                                                                      left_paw_start[1]-foot_extensions, left_paw_start[0]-1, 
                                                                      left_down=False , right_down=False, left_up=True , right_up=False)
        right_foot_ext = cg.horizontal_lines([(right_paw_start[0], 
                                               (right_paw_start[1], right_paw_start[1]+foot_extensions))]
                                            )+cg.draw_slope_0p5_diagonal(right_paw_start[0], 
                                                                      right_paw_start[1]+foot_extensions, right_paw_start[0]-1, 
                                                                      left_down=False , right_down=False, left_up=False , right_up=True )
    
    left_foot_tot = left_foot+left_foot_ext
    right_foot_tot = right_foot+right_foot_ext
    return left_foot_tot, right_foot_tot, paw_row

def draw_wanderer(start_center_row, start_center_col, n = 2, start = 'head'):
    char = 'wanderer'
    head, neck, body, pelvis, thigh, raw_body_detail= draw_body(start_center_row, start_center_col, n = n, start = start)
    center_col, head_center_row, body_center_row, thigh_center_row = raw_body_detail
    
    head_final = modify_head(head, n, head_center_row, center_col, char)
    pelvis_final = modify_pelvis(pelvis,  char)
    thigh_final = modify_thigh(thigh, thigh_center_row, char)
    
    
    left_arm, right_arm, left_albow_start, right_albow_start = draw_shoulder(body, n, char)
    
    left_calf_temp, right_calf_temp, left_knee, right_knee, left_ankle, right_ankle = draw_calf(thigh, thigh_center_row, n, char)
    left_foot, right_foot, paw_row = draw_feet(left_ankle, right_ankle, n, char)
    left_calf, right_calf = modify_legs(thigh, thigh_center_row, left_calf_temp, right_calf_temp, paw_row, n, char)
    
    return head_final,neck,body,left_arm, right_arm,pelvis_final,thigh_final,left_calf,right_calf,left_foot,right_foot, left_albow_start, right_albow_start


def draw_deliverer(start_center_row, start_center_col, n = 2, start = 'head'):
    char = 'deliverer'
    head, neck, body, pelvis, thigh, raw_body_detail= draw_body(start_center_row, start_center_col, n = n, start = start)
    center_col, head_center_row, body_center_row, thigh_center_row = raw_body_detail
    
    left_arm, right_arm, left_albow_start, right_albow_start = draw_shoulder(body, n, char)
    
    head_final = modify_head(head, n, head_center_row, center_col, char)
    thigh_final = modify_thigh(thigh, thigh_center_row, char)#[x for x in thigh if x not in thigh_remove]
    pelvis_final = modify_pelvis(pelvis,  char)
    
    sk_region = draw_calf(thigh, thigh_center_row, n, char)
    
    return head_final,neck,body,left_arm, right_arm,pelvis_final,thigh_final,sk_region, left_albow_start, right_albow_start
    
    
    

def draw_manager(start_center_row, start_center_col, n = 2, start = 'head'):
    char = 'manager'
    head, neck, body, pelvis, thigh, raw_body_detail= draw_body(start_center_row, start_center_col, n = n, start = start)
    center_col, head_center_row, body_center_row, thigh_center_row = raw_body_detail
    
    left_arm, right_arm, left_albow_start, right_albow_start = draw_shoulder(body, n, char)
    
    head_final = modify_head(head, n, head_center_row, center_col, char)
    thigh_final =modify_thigh(thigh, thigh_center_row, char)
    pelvis_final = modify_pelvis(pelvis,  char)
    
    left_hair, right_hair = draw_hair(head, head_center_row, n, char)
    
    left_calf_temp, right_calf_temp, left_knee, right_knee, left_ankle, right_ankle = draw_calf(thigh, thigh_center_row, n, char)
    left_foot, right_foot, paw_row = draw_feet(left_ankle, right_ankle, n, char)
    left_calf, right_calf = modify_legs(thigh, thigh_center_row, left_calf_temp, right_calf_temp, paw_row, n, char)
    
   
    return head_final,neck,body,left_arm, right_arm,pelvis_final,thigh_final,left_calf,right_calf,left_foot,right_foot, left_hair, right_hair, left_albow_start, right_albow_start
    

def draw_boss(start_center_row, start_center_col, n = 2, start = 'head'):
    char = 'boss'
    head, neck, body, pelvis, thigh, raw_body_detail= draw_body(start_center_row, start_center_col, n = n, start = start)
    center_col, head_center_row, body_center_row, thigh_center_row = raw_body_detail
    
    
    head_final = modify_head(head, n, head_center_row, center_col, char)
    pelvis_final = modify_pelvis(pelvis,  char)
    thigh_final = modify_thigh(thigh, thigh_center_row, char)
    
    left_hair, right_hair = draw_hair(head, head_center_row, n, char)
    
    left_arm, right_arm, left_albow_start, right_albow_start = draw_shoulder(body, n, char)
    
    left_calf_temp, right_calf_temp, left_knee, right_knee, left_ankle, right_ankle = draw_calf(thigh, thigh_center_row, n, char)
    left_foot, right_foot, paw_row = draw_feet(left_ankle, right_ankle, n, char)
    left_calf, right_calf = modify_legs(thigh, thigh_center_row, left_calf_temp, right_calf_temp, paw_row, n, char)
    
    
    return head_final,neck,body,left_arm, right_arm,pelvis_final,thigh_final,left_calf,right_calf,left_foot,right_foot, left_hair, right_hair, left_albow_start, right_albow_start
    
