
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection
import os
import numpy as np
from scipy.integrate import solve_ivp
import astropy.units as u
import astropy.constants as const
import cg_plot_fn as cg



#dimension:
length_UNIT = u.m
mass_UNIT   = u.kg
time_UNIT   = u.s
vel_UNIT    = length_UNIT / time_UNIT
accel_UNIT  = length_UNIT / time_UNIT**2
force_UNIT  = mass_UNIT * length_UNIT / time_UNIT**2   # Newton

# ── PARAMETERS ───────────────────────────────────────────────────────────────
T_MAX   = 25.0       # s
DT      = 0.1
t_eval = np.arange(0, T_MAX, DT)

# ── INITIAL CONDITIONS ────────────────────────────────────────────────────────
M = 10*mass_UNIT

# gravity: plain float array in m/s²
g_vec  = (const.g0 * np.array([0.0, 0.0, -1.])).to(accel_UNIT).value  # (3,)

# initial positions — plain floats in metres
initial_height = 2000. * u.m
x0      = 0.
y0      = 0.
z0      = initial_height.to(length_UNIT).value

# initial velocities
vx0     = 0.
vy0     =  (20.* vel_UNIT).to(vel_UNIT).value
vz0     = 0.


 
# state vector: [x, y, z, vx, vy, vz] — plain floats, SI
X_init  = [x0, y0, z0, vx0, vy0, vz0]

def hit_the_ground(t, X): 
    r_vec = X[0:3]
    Z = r_vec[2]
    #print(Z)
    result = Z>=0
    return result

# ── EOM ──────────────────────────────────────────────────────────────────────
def eom(t, X):
    # INPUT: X = [r_vec, v_vec] plain floats, m and m/s
    r_vec = X[0:3] #  m
    v_vec = X[3:  ] #   m/s
 
    
    v_mag2 = np.dot(v_vec,v_vec)  #   m²/s²
    v_mag = np.sqrt(v_mag2)
    v_hat  = v_vec / v_mag #  dimensionless
 
    # Force (N = kg·m/s²):
    #   gravity        M[kg] * g[m/s²] 
    F_vec = M * g_vec
 
    a_vec = F_vec / M             
 
    dv_vec_dt = a_vec          #m/s²
    dr_vec_dt = v_vec          #m/s

    # OUTPUT: plain floats — solve_ivp requires no units
    #UPDATE [DR_DT_VEC, DV_DT_VEC]
    return np.concatenate([dr_vec_dt.ravel(), dv_vec_dt.ravel()])


# ── SOLVE ─────────────────────────────────────────────────────────────────────
print(f"Solving EOM  ...")
t_eval = np.arange(0, T_MAX, DT)
hit_the_ground.terminal = True
sol = solve_ivp(
    eom,
    t_span=(0, T_MAX),
    y0=X_init,
    t_eval=t_eval,
    events= hit_the_ground #, args = (NORM,)
)
print(f"Done — {sol.t.shape[0]} steps, t_end={sol.t[-1]:.1f}s")
 
trajectory = sol.y[0:3]
SNAPSHOT = sol.t
select = trajectory[2]>=0
HORIZONTAL_traj = trajectory[1][select]
VERTICAL_traj = trajectory[2][select]
SNAPSHOT_traj = SNAPSHOT[select]

z_order_max = 5
DPI = 100
fig, ax, patches, hex_colors, hex_center_coords, hex_rc_arr, pc, detail_info= cg.make_hex_scene(
    IMG_W=1280, IMG_H=720, HEX_R=22, DPI=DPI, hex_index = False, z_order_max = z_order_max)
hex_coord = cg.world_metres_to_hex_index(HORIZONTAL_traj,VERTICAL_traj, detail_info)
#select_hex_coord = cg.select_mask(hex_coord, hex_rc_arr)

# ── UPDATE ────────────────────────────────────────────────────────────────────
def update(snapshot):
    row, col = hex_coord[snapshot]
    idx = hex_rc_arr.index((row, col))
    hex_colors[idx] = [0.0, 0.0, 0.0]
    pc.set_facecolor(hex_colors)
    return pc,

#FPS [1/time] = total_frames / total_seconds, definition: Number of frames shown per second
#same thing: image = smapshot = frame
FPS = (len(SNAPSHOT) / (2*time_UNIT))

#interval definition [time]: time gap between to image
time_gap = ((1/FPS).to(u.ms)).value
ani = animation.FuncAnimation(fig, update, frames=len(SNAPSHOT_traj),
                               interval=time_gap, blit=False)



# ── SAVE ──────────────────────────────────────────────────────────────────────
FILE_NAME  = "landing_TRAJECTORY.webm"
OUTPUT_FOLDER = 'CG'
OUTPUT_FILE = os.path.join(OUTPUT_FOLDER, FILE_NAME)

print(f"Encoding {OUTPUT_FILE} ...")
writer = animation.FFMpegWriter(
    fps=FPS.value, codec='libvpx-vp9',
    extra_args=['-b:v','0','-crf','33','-deadline','good','-cpu-used','2'],
)
ani.save(OUTPUT_FILE, writer=writer, dpi=DPI)
print(f"Saved → {OUTPUT_FILE}")