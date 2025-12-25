import math
import numpy as np
from math3d import normalize, get_translation

def unproject_screen_to_world(mx, my, depth01, view, proj, fb_w, fb_h):
    x = (2.0 * mx) / fb_w - 1.0
    y = 1.0 - (2.0 * my) / fb_h
    z = 2.0 * depth01 - 1.0
    ndc = np.array([x, y, z, 1.0], dtype=np.float32)

    inv_pv = np.linalg.inv((proj @ view).astype(np.float32))
    world = inv_pv @ ndc
    if abs(world[3]) < 1e-8:
        return world[0:3]
    world = world / world[3]
    return world[0:3].astype(np.float32)

def screen_ray(mx, my, view, proj, fb_w, fb_h):
    p_near = unproject_screen_to_world(mx, my, 0.0, view, proj, fb_w, fb_h)
    p_far  = unproject_screen_to_world(mx, my, 1.0, view, proj, fb_w, fb_h)
    ray_o = p_near
    ray_d = normalize(p_far - p_near)
    return ray_o, ray_d

def ray_sphere_intersect(ray_o, ray_d, center, radius):
    oc = ray_o - center
    b = float(np.dot(oc, ray_d))
    c = float(np.dot(oc, oc) - radius * radius)
    disc = b * b - c
    if disc < 0.0:
        return None
    s = math.sqrt(disc)
    t0 = -b - s
    t1 = -b + s
    if t0 > 0.0:
        return t0
    if t1 > 0.0:
        return t1
    return None

def pick_object(mx, my, objects, view, proj, fb_w, fb_h, base_radius=0.95):
    ray_o, ray_d = screen_ray(mx, my, view, proj, fb_w, fb_h)
    best_t, best_i = None, None

    for i, o in enumerate(objects):
        center = get_translation(o.model)
        t = ray_sphere_intersect(ray_o, ray_d, center, base_radius)
        if t is not None and (best_t is None or t < best_t):
            best_t, best_i = t, i
    return best_i
