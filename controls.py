import glfw
import numpy as np

import config
from math3d import (
    mat4_translate, mat4_scale, mat4_rot_x, mat4_rot_y,
    apply_world_rotation_about_object_center
)


class Controls:

    def __init__(self, win, inp, objects, pick_fn):
        self.win = win
        self.inp = inp
        self.objects = objects
        self.pick_fn = pick_fn

        self.selected = 0
        self.uv_anim = True
        self.point_orbit = True

        # Render state for picking (updated each frame from main)
        self.view = np.eye(4, dtype=np.float32)
        self.proj = np.eye(4, dtype=np.float32)

        # Debounce
        self._last_press_time = {}

    def set_render_matrices(self, view: np.ndarray, proj: np.ndarray):
        self.view = view
        self.proj = proj

    def _pressed_once(self, key, now):
        last = self._last_press_time.get(key, -1e9)
        if glfw.get_key(self.win, key) == glfw.PRESS and (now - last) > config.KEY_DEBOUNCE:
            self._last_press_time[key] = now
            return True
        return False

    def set_camera_view(self, axis: str):
        if axis == "X":
            self.inp.yaw = config.VIEW_X_YAW
            self.inp.pitch = config.VIEW_X_PITCH
        elif axis == "Z":
            self.inp.yaw = config.VIEW_Z_YAW
            self.inp.pitch = config.VIEW_Z_PITCH
        elif axis == "Y":
            self.inp.yaw = config.VIEW_Y_YAW
            self.inp.pitch = config.VIEW_Y_PITCH

    # Callbacks
    def mouse_button_cb(self, window, button, action, mods):
        # LMB click => pick object
        if button == glfw.MOUSE_BUTTON_LEFT and action == glfw.PRESS:
            x, y = glfw.get_cursor_pos(window)
            fb_w, fb_h = glfw.get_framebuffer_size(window)
            idx = self.pick_fn(
                x, y, self.objects,
                self.view, self.proj,
                fb_w, fb_h,
                base_radius=config.PICK_BOUND_RADIUS
            )
            if idx is not None:
                self.selected = idx
                print("Selected by click:", self.objects[self.selected].name)

        # LMB drag => orbit camera
        if button == glfw.MOUSE_BUTTON_LEFT:
            if action == glfw.PRESS:
                self.inp.mouse_down = True
                x, y = glfw.get_cursor_pos(window)
                self.inp.last_x, self.inp.last_y = x, y
            elif action == glfw.RELEASE:
                self.inp.mouse_down = False

    def cursor_cb(self, window, x, y):
        if self.inp.mouse_down:
            dx = (x - self.inp.last_x) * config.MOUSE_SENSITIVITY
            dy = (y - self.inp.last_y) * config.MOUSE_SENSITIVITY

            if config.INVERT_YAW:
                self.inp.yaw -= dx
            else:
                self.inp.yaw += dx

            self.inp.pitch += dy
            self.inp.pitch = max(config.CAMERA_PITCH_MIN, min(config.CAMERA_PITCH_MAX, self.inp.pitch))
            self.inp.last_x, self.inp.last_y = x, y

    def scroll_cb(self, window, xoff, yoff):
        ctrl = (glfw.get_key(window, glfw.KEY_LEFT_CONTROL) == glfw.PRESS or
                glfw.get_key(window, glfw.KEY_RIGHT_CONTROL) == glfw.PRESS)

        if ctrl:
            o = self.objects[self.selected]
            factor = config.SCROLL_SCALE_BASE ** float(yoff)
            if factor < config.SCALE_FACTOR_MIN:
                factor = config.SCALE_FACTOR_MIN
            o.model = o.model @ mat4_scale(factor, factor, factor)
        else:
            self.inp.distance *= (config.SCROLL_ZOOM_BASE ** float(yoff))
            self.inp.distance = max(config.CAMERA_DISTANCE_MIN, min(config.CAMERA_DISTANCE_MAX, self.inp.distance))

    # Per-frame update
    def update(self, now: float, dt: float):
        did_reset = False

        # Static camera views
        if self._pressed_once(glfw.KEY_X, now):
            self.set_camera_view("X")
        if self._pressed_once(glfw.KEY_Y, now):
            self.set_camera_view("Y")
        if self._pressed_once(glfw.KEY_Z, now):
            self.set_camera_view("Z")

        # Select next object
        if self._pressed_once(glfw.KEY_TAB, now):
            self.selected = (self.selected + 1) % len(self.objects)
            print("Selected:", self.objects[self.selected].name)

        # Toggles
        if self._pressed_once(glfw.KEY_1, now):
            self.uv_anim = not self.uv_anim
            print("UV animation:", self.uv_anim)

        if self._pressed_once(glfw.KEY_2, now):
            self.point_orbit = not self.point_orbit
            print("Point light orbit:", self.point_orbit)

        # Reset
        if self._pressed_once(glfw.KEY_R, now):
            did_reset = True

        # Continuous transforms
        obj = self.objects[self.selected]
        move = config.MOVE_SPEED * dt
        rot = config.ROT_SPEED * dt
        scl = config.SCALE_SPEED * dt

        # Translation: A/D = X, W/S = Y, T/G = Z
        if glfw.get_key(self.win, glfw.KEY_A) == glfw.PRESS:
            obj.model = mat4_translate(-move, 0, 0) @ obj.model
        if glfw.get_key(self.win, glfw.KEY_D) == glfw.PRESS:
            obj.model = mat4_translate(move, 0, 0) @ obj.model
        if glfw.get_key(self.win, glfw.KEY_W) == glfw.PRESS:
            obj.model = mat4_translate(0, move, 0) @ obj.model
        if glfw.get_key(self.win, glfw.KEY_S) == glfw.PRESS:
            obj.model = mat4_translate(0, -move, 0) @ obj.model
        if glfw.get_key(self.win, glfw.KEY_T) == glfw.PRESS:
            obj.model = mat4_translate(0, 0, -move) @ obj.model
        if glfw.get_key(self.win, glfw.KEY_G) == glfw.PRESS:
            obj.model = mat4_translate(0, 0, move) @ obj.model

        # Rotation: arrows (world axes around object center)
        if glfw.get_key(self.win, glfw.KEY_LEFT) == glfw.PRESS:
            obj.model = apply_world_rotation_about_object_center(obj.model, mat4_rot_y(rot))
        if glfw.get_key(self.win, glfw.KEY_RIGHT) == glfw.PRESS:
            obj.model = apply_world_rotation_about_object_center(obj.model, mat4_rot_y(-rot))
        if glfw.get_key(self.win, glfw.KEY_UP) == glfw.PRESS:
            obj.model = apply_world_rotation_about_object_center(obj.model, mat4_rot_x(rot))
        if glfw.get_key(self.win, glfw.KEY_DOWN) == glfw.PRESS:
            obj.model = apply_world_rotation_about_object_center(obj.model, mat4_rot_x(-rot))

        # Scale: C/V
        if glfw.get_key(self.win, glfw.KEY_C) == glfw.PRESS:
            s = max(0.2, 1.0 - scl)
            obj.model = obj.model @ mat4_scale(s, s, s)
        if glfw.get_key(self.win, glfw.KEY_V) == glfw.PRESS:
            s = 1.0 + scl
            obj.model = obj.model @ mat4_scale(s, s, s)

        return self.selected, self.uv_anim, self.point_orbit, did_reset
