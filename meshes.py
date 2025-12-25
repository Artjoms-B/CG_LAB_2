import math
import numpy as np
from math3d import normalize

# Vertex format: pos(3), normal(3), uv(2) => 8 floats

def make_sphere(radius=0.62, stacks=26, slices=36):
    verts = []
    for i in range(stacks):
        v0 = i / stacks
        v1 = (i + 1) / stacks
        phi0 = math.pi * (v0 - 0.5)
        phi1 = math.pi * (v1 - 0.5)

        for j in range(slices):
            u0 = j / slices
            u1 = (j + 1) / slices
            theta0 = 2 * math.pi * u0
            theta1 = 2 * math.pi * u1

            def p(phi, theta):
                x = math.cos(phi) * math.cos(theta)
                y = math.sin(phi)
                z = math.cos(phi) * math.sin(theta)
                pos = np.array([x, y, z], dtype=np.float32) * radius
                nrm = normalize(np.array([x, y, z], dtype=np.float32))
                return pos, nrm

            p00, n00 = p(phi0, theta0)
            p10, n10 = p(phi1, theta0)
            p11, n11 = p(phi1, theta1)
            p01, n01 = p(phi0, theta1)

            tri = [
                (p00, n00, (u0, v0)), (p10, n10, (u0, v1)), (p11, n11, (u1, v1)),
                (p00, n00, (u0, v0)), (p11, n11, (u1, v1)), (p01, n01, (u1, v0)),
            ]
            for pos, nrm, uv in tri:
                verts.extend([pos[0], pos[1], pos[2], nrm[0], nrm[1], nrm[2], uv[0], uv[1]])
    return np.array(verts, dtype=np.float32)

def make_cylinder(radius=0.42, height=1.25, slices=36, stacks=12):
    verts = []
    y0 = -height * 0.5
    y1 = height * 0.5

    # side
    for i in range(stacks):
        v0 = i / stacks
        v1 = (i + 1) / stacks
        yy0 = y0 + (y1 - y0) * v0
        yy1 = y0 + (y1 - y0) * v1

        for j in range(slices):
            u0 = j / slices
            u1 = (j + 1) / slices
            a0 = 2 * math.pi * u0
            a1 = 2 * math.pi * u1

            x0, z0 = radius * math.cos(a0), radius * math.sin(a0)
            x1, z1 = radius * math.cos(a1), radius * math.sin(a1)
            n0 = normalize(np.array([x0, 0.0, z0], dtype=np.float32))
            n1 = normalize(np.array([x1, 0.0, z1], dtype=np.float32))

            p00 = (x0, yy0, z0)
            p10 = (x0, yy1, z0)
            p11 = (x1, yy1, z1)
            p01 = (x1, yy0, z1)

            tri = [
                (p00, n0, (u0, v0)), (p10, n0, (u0, v1)), (p11, n1, (u1, v1)),
                (p00, n0, (u0, v0)), (p11, n1, (u1, v1)), (p01, n1, (u1, v0)),
            ]
            for pos, nrm, uv in tri:
                verts.extend([pos[0], pos[1], pos[2], nrm[0], nrm[1], nrm[2], uv[0], uv[1]])

    # caps
    def cap(y, normal_y):
        for j in range(slices):
            u0 = j / slices
            u1 = (j + 1) / slices
            a0 = 2 * math.pi * u0
            a1 = 2 * math.pi * u1
            x0, z0 = radius * math.cos(a0), radius * math.sin(a0)
            x1, z1 = radius * math.cos(a1), radius * math.sin(a1)
            n = (0.0, normal_y, 0.0)
            center = (0.0, y, 0.0)

            def uv_from_xz(x, z):
                return (0.5 + (x / (2 * radius)), 0.5 + (z / (2 * radius)))

            tri = [
                (center, n, (0.5, 0.5)),
                ((x0, y, z0), n, uv_from_xz(x0, z0)),
                ((x1, y, z1), n, uv_from_xz(x1, z1)),
            ]
            for pos, nrm, uv in tri:
                verts.extend([pos[0], pos[1], pos[2], nrm[0], nrm[1], nrm[2], uv[0], uv[1]])

    cap(y1, 1.0)
    cap(y0, -1.0)
    return np.array(verts, dtype=np.float32)

def make_torus(R=0.75, r=0.22, major_segments=64, minor_segments=28):
    verts = []
    for i in range(major_segments):
        u0 = i / major_segments
        u1 = (i + 1) / major_segments
        t0 = 2 * math.pi * u0
        t1 = 2 * math.pi * u1

        for j in range(minor_segments):
            v0 = j / minor_segments
            v1 = (j + 1) / minor_segments
            p0 = 2 * math.pi * v0
            p1 = 2 * math.pi * v1

            def torus_point(theta, phi):
                cp = math.cos(phi)
                sp = math.sin(phi)
                ct = math.cos(theta)
                st = math.sin(theta)
                x = (R + r * cp) * ct
                y = r * sp
                z = (R + r * cp) * st
                nx = cp * ct
                ny = sp
                nz = cp * st
                n = normalize(np.array([nx, ny, nz], dtype=np.float32))
                return (x, y, z), n

            p00, n00 = torus_point(t0, p0)
            p10, n10 = torus_point(t1, p0)
            p11, n11 = torus_point(t1, p1)
            p01, n01 = torus_point(t0, p1)

            tri = [
                (p00, n00, (u0, v0)), (p10, n10, (u1, v0)), (p11, n11, (u1, v1)),
                (p00, n00, (u0, v0)), (p11, n11, (u1, v1)), (p01, n01, (u0, v1)),
            ]
            for pos, nrm, uv in tri:
                verts.extend([pos[0], pos[1], pos[2], nrm[0], nrm[1], nrm[2], uv[0], uv[1]])

    return np.array(verts, dtype=np.float32)
