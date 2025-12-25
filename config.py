import math
import numpy as np

# Window
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 750
WINDOW_TITLE = "CG LAB 2 (3D Objects transformations)"

# Camera
CAMERA_FOV_DEG = 60.0
CAMERA_NEAR = 0.1
CAMERA_FAR = 100.0
CAMERA_DISTANCE_MIN = 1.2
CAMERA_DISTANCE_MAX = 12.0
CAMERA_PITCH_MIN = -1.2
CAMERA_PITCH_MAX = 1.2

# Camera controls
MOUSE_SENSITIVITY = 0.006
SCROLL_ZOOM_BASE = 0.92
INVERT_YAW = True

# Static camera views (angles in radians)
VIEW_X_YAW = math.pi / 2.0
VIEW_X_PITCH = 0.0

VIEW_Z_YAW = 0.0
VIEW_Z_PITCH = 0.0

VIEW_Y_YAW = 0.0
VIEW_Y_PITCH = CAMERA_PITCH_MAX

# Object controls
MOVE_SPEED = 1.4
ROT_SPEED = 1.6
SCALE_SPEED = 1.2
SCROLL_SCALE_BASE = 1.08
SCALE_FACTOR_MIN = 0.2

# Picking
PICK_BOUND_RADIUS = 0.95

# Mesh parameters
TORUS_R = 0.75
TORUS_r = 0.22
TORUS_MAJOR = 64
TORUS_MINOR = 28

SPHERE_RADIUS = 0.62
SPHERE_STACKS = 26
SPHERE_SLICES = 36

CYL_RADIUS = 0.42
CYL_HEIGHT = 1.25
CYL_SLICES = 36
CYL_STACKS = 12

# Lighting
DIR_LIGHT_DIR = np.array([0.6, -1.0, 0.25], dtype=np.float32)
DIR_LIGHT_COLOR = np.array([1.0, 1.0, 1.0], dtype=np.float32)

POINT_LIGHT_COLOR = np.array([1.0, 0.92, 0.78], dtype=np.float32)
POINT_LIGHT_BASE = np.array([0.0, 1.2, 0.0], dtype=np.float32)
POINT_LIGHT_ORBIT_RADIUS = 2.0
POINT_LIGHT_ORBIT_SPEED = 0.9

# Material
SHININESS = 48.0

# Debounce for "single press" keys (seconds)
KEY_DEBOUNCE = 0.12
