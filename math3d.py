import math
import numpy as np

def mat4_identity() -> np.ndarray:
    return np.eye(4, dtype=np.float32)

def mat4_translate(x, y, z) -> np.ndarray:
    m = mat4_identity()
    m[0, 3], m[1, 3], m[2, 3] = x, y, z
    return m

def mat4_scale(sx, sy, sz) -> np.ndarray:
    m = mat4_identity()
    m[0, 0], m[1, 1], m[2, 2] = sx, sy, sz
    return m

def mat4_rot_x(rad) -> np.ndarray:
    c, s = math.cos(rad), math.sin(rad)
    m = mat4_identity()
    m[1, 1], m[1, 2] = c, -s
    m[2, 1], m[2, 2] = s, c
    return m

def mat4_rot_y(rad) -> np.ndarray:
    c, s = math.cos(rad), math.sin(rad)
    m = mat4_identity()
    m[0, 0], m[0, 2] = c, s
    m[2, 0], m[2, 2] = -s, c
    return m

def normalize(v: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(v)
    if n < 1e-8:
        return v
    return v / n

def look_at(eye, target, up) -> np.ndarray:
    f = normalize(target - eye)
    r = normalize(np.cross(f, up))
    u = np.cross(r, f)

    m = mat4_identity()
    m[0, 0:3] = r
    m[1, 0:3] = u
    m[2, 0:3] = -f
    m[0, 3] = -np.dot(r, eye)
    m[1, 3] = -np.dot(u, eye)
    m[2, 3] = np.dot(f, eye)
    return m.astype(np.float32)

def perspective(fovy_rad, aspect, near, far) -> np.ndarray:
    f = 1.0 / math.tan(fovy_rad / 2.0)
    m = np.zeros((4, 4), dtype=np.float32)
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = (2.0 * far * near) / (near - far)
    m[3, 2] = -1.0
    return m

def get_translation(model: np.ndarray) -> np.ndarray:
    return np.array([model[0, 3], model[1, 3], model[2, 3]], dtype=np.float32)

def apply_world_rotation_about_object_center(model: np.ndarray, R: np.ndarray) -> np.ndarray:
    p = get_translation(model)
    return mat4_translate(p[0], p[1], p[2]) @ R @ mat4_translate(-p[0], -p[1], -p[2]) @ model
