import math
import glfw
import numpy as np
from OpenGL.GL import *

import config
from math3d import mat4_translate, mat4_rot_x, mat4_rot_y, look_at, perspective
from meshes import make_torus, make_sphere, make_cylinder
from textures import make_checker_texture, make_stripes_texture, upload_texture
from gl_utils import create_program, create_vao
from picking import pick_object
from scene import SceneObject, InputState
from controls import Controls


def main():
    if not glfw.init():
        raise RuntimeError("Failed to init GLFW")

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

    win = glfw.create_window(config.WINDOW_WIDTH, config.WINDOW_HEIGHT, config.WINDOW_TITLE, None, None)
    if not win:
        glfw.terminate()
        raise RuntimeError("Failed to create window")

    glfw.make_context_current(win)
    glEnable(GL_DEPTH_TEST)

    # Program
    program = create_program()
    glUseProgram(program)

    # Textures
    tex_checker = upload_texture(make_checker_texture(256, 8))
    tex_stripes = upload_texture(make_stripes_texture(256, 16))

    # Meshes (from config)
    torus_v = make_torus(config.TORUS_R, config.TORUS_r, config.TORUS_MAJOR, config.TORUS_MINOR)
    sphere_v = make_sphere(config.SPHERE_RADIUS, config.SPHERE_STACKS, config.SPHERE_SLICES)
    cyl_v = make_cylinder(config.CYL_RADIUS, config.CYL_HEIGHT, config.CYL_SLICES, config.CYL_STACKS)

    torus_vao, _, torus_count = create_vao(torus_v)
    sphere_vao, _, sphere_count = create_vao(sphere_v)
    cyl_vao, _, cyl_count = create_vao(cyl_v)

    # Scene objects
    objects = [
        SceneObject(
            "Torus",
            torus_vao, torus_count, tex_checker,
            mat4_translate(-1.55, 0.0, 0.0) @ mat4_rot_y(0.6)
        ),
        SceneObject(
            "Sphere",
            sphere_vao, sphere_count, tex_stripes,
            mat4_translate(1.45, 0.0, 0.0)
        ),
        SceneObject(
            "Cylinder",
            cyl_vao, cyl_count, tex_checker,
            mat4_translate(0.0, -0.2, -1.7) @ mat4_rot_x(0.2)
        ),
    ]

    inp = InputState()
    controls = Controls(win, inp, objects, pick_object)

    glfw.set_mouse_button_callback(win, controls.mouse_button_cb)
    glfw.set_cursor_pos_callback(win, controls.cursor_cb)
    glfw.set_scroll_callback(win, controls.scroll_cb)

    # Uniform locations
    loc_model = glGetUniformLocation(program, "uModel")
    loc_view  = glGetUniformLocation(program, "uView")
    loc_proj  = glGetUniformLocation(program, "uProj")
    loc_uvt   = glGetUniformLocation(program, "uUVTransform")

    loc_cam     = glGetUniformLocation(program, "uCamPos")
    loc_dir_dir = glGetUniformLocation(program, "uDirLightDir")
    loc_dir_col = glGetUniformLocation(program, "uDirLightColor")
    loc_pt_pos  = glGetUniformLocation(program, "uPointLightPos")
    loc_pt_col  = glGetUniformLocation(program, "uPointLightColor")
    loc_shiny   = glGetUniformLocation(program, "uShininess")
    loc_selected = glGetUniformLocation(program, "uSelected")

    glUniform1i(glGetUniformLocation(program, "uTex"), 0)

    # Reset function
    def reset_object(idx: int):
        name = objects[idx].name
        if name == "Torus":
            objects[idx].model = mat4_translate(-1.55, 0.0, 0.0) @ mat4_rot_y(0.6)
        elif name == "Sphere":
            objects[idx].model = mat4_translate(1.45, 0.0, 0.0)
        else:
            objects[idx].model = mat4_translate(0.0, -0.2, -1.7) @ mat4_rot_x(0.2)
        objects[idx].uv_angle = 0.0
        objects[idx].uv_scale = 1.0

    print("Controls:")
    print("  Mouse: LMB drag = change camera's angle, Scroll = camera zoom")
    print("  Mouse: LMB click on object = select object")
    print("  CTRL + Scroll = scale selected object")
    print("  Camera static views: X / Y / Z keys")
    print("  TAB = next object")
    print("  Object move: A/D = X, W/S = Y, T/G = Z")
    print("  Object rotate: Arrow keys (←→ = Y, ↑↓ = X) around center")
    print("  Object scale: C/V")
    print("  R = reset selected object")
    print("  1 = toggle texture transform animation")
    print("  2 = toggle point light orbit")
    print("  ESC = quit")

    last_time = glfw.get_time()

    while not glfw.window_should_close(win):
        now = glfw.get_time()
        dt = float(now - last_time)
        last_time = now

        glfw.poll_events()

        if glfw.get_key(win, glfw.KEY_ESCAPE) == glfw.PRESS:
            glfw.set_window_should_close(win, True)

        # controls update
        selected, uv_anim, point_orbit, did_reset = controls.update(now, dt)
        obj = objects[selected]

        if did_reset:
            reset_object(selected)

        # Animate UV transform (only selected object)
        if uv_anim:
            obj.uv_angle += 0.9 * dt
            obj.uv_scale = 1.0 + 0.12 * math.sin(now * 1.7)

        # Point light orbit
        if point_orbit:
            r = config.POINT_LIGHT_ORBIT_RADIUS
            point_light_pos = np.array([
                r * math.cos(now * config.POINT_LIGHT_ORBIT_SPEED),
                1.1 + 0.25 * math.sin(now * 1.2),
                r * math.sin(now * config.POINT_LIGHT_ORBIT_SPEED)
            ], dtype=np.float32)
        else:
            point_light_pos = config.POINT_LIGHT_BASE.copy()

        # Camera orbit
        cam_x = inp.distance * math.cos(inp.pitch) * math.sin(inp.yaw)
        cam_y = inp.distance * math.sin(inp.pitch)
        cam_z = inp.distance * math.cos(inp.pitch) * math.cos(inp.yaw)
        cam_pos = np.array([cam_x, cam_y, cam_z], dtype=np.float32)

        view = look_at(
            cam_pos,
            np.array([0.0, 0.0, 0.0], dtype=np.float32),
            np.array([0.0, 1.0, 0.0], dtype=np.float32),
        )

        fb_w, fb_h = glfw.get_framebuffer_size(win)
        glViewport(0, 0, fb_w, fb_h)
        proj = perspective(
            math.radians(config.CAMERA_FOV_DEG),
            fb_w / float(fb_h),
            config.CAMERA_NEAR,
            config.CAMERA_FAR
        )

        # update for picking
        controls.set_render_matrices(view, proj)

        # Render
        glClearColor(0.08, 0.09, 0.11, 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glUseProgram(program)

        # transpose matrices when sending to OpenGL
        glUniformMatrix4fv(loc_view, 1, GL_FALSE, view.T)
        glUniformMatrix4fv(loc_proj, 1, GL_FALSE, proj.T)

        glUniform3f(loc_cam, cam_pos[0], cam_pos[1], cam_pos[2])
        glUniform3f(loc_dir_dir, float(config.DIR_LIGHT_DIR[0]), float(config.DIR_LIGHT_DIR[1]), float(config.DIR_LIGHT_DIR[2]))
        glUniform3f(loc_dir_col, float(config.DIR_LIGHT_COLOR[0]), float(config.DIR_LIGHT_COLOR[1]), float(config.DIR_LIGHT_COLOR[2]))
        glUniform3f(loc_pt_pos, point_light_pos[0], point_light_pos[1], point_light_pos[2])
        glUniform3f(loc_pt_col, float(config.POINT_LIGHT_COLOR[0]), float(config.POINT_LIGHT_COLOR[1]), float(config.POINT_LIGHT_COLOR[2]))
        glUniform1f(loc_shiny, float(config.SHININESS))

        for i, o in enumerate(objects):
            glActiveTexture(GL_TEXTURE0)
            glBindTexture(GL_TEXTURE_2D, o.tex)

            glUniformMatrix4fv(loc_model, 1, GL_FALSE, o.model.T)
            glUniformMatrix3fv(loc_uvt, 1, GL_FALSE, o.uv_transform().T)

            # HIGHLIGHT SELECTED OBJECT
            glUniform1i(loc_selected, 1 if i == selected else 0)

            glBindVertexArray(o.vao)
            glDrawArrays(GL_TRIANGLES, 0, o.vcount)
            glBindVertexArray(0)

        glfw.swap_buffers(win)

    glfw.terminate()


if __name__ == "__main__":
    main()
