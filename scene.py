import math
import numpy as np
from math3d import mat4_identity

class SceneObject:
    def __init__(self, name, vao, vcount, texture_id, base_model=None):
        self.name = name
        self.vao = vao
        self.vcount = vcount
        self.tex = texture_id
        self.model = mat4_identity() if base_model is None else base_model.copy()
        self.uv_angle = 0.0
        self.uv_scale = 1.0

    def uv_transform(self):
        s = self.uv_scale
        a = self.uv_angle
        c, sn = math.cos(a), math.sin(a)

        T1 = np.array([[1, 0, -0.5],
                       [0, 1, -0.5],
                       [0, 0,  1.0]], dtype=np.float32)
        R  = np.array([[c, -sn, 0],
                       [sn,  c, 0],
                       [0,   0,  1.0]], dtype=np.float32)
        S  = np.array([[s, 0, 0],
                       [0, s, 0],
                       [0, 0, 1.0]], dtype=np.float32)
        T2 = np.array([[1, 0,  0.5],
                       [0, 1,  0.5],
                       [0, 0,  1.0]], dtype=np.float32)

        return (T2 @ R @ S @ T1).astype(np.float32)

class InputState:
    def __init__(self):
        self.mouse_down = False
        self.last_x = 0.0
        self.last_y = 0.0
        self.yaw = 0.0
        self.pitch = 0.25
        self.distance = 4.3
