import ctypes
import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import compileShader, compileProgram
from shaders import VERT_SHADER, FRAG_SHADER

def create_program():
    return compileProgram(
        compileShader(VERT_SHADER, GL_VERTEX_SHADER),
        compileShader(FRAG_SHADER, GL_FRAGMENT_SHADER),
    )

def create_vao(vertices: np.ndarray):
    vao = glGenVertexArrays(1)
    vbo = glGenBuffers(1)

    glBindVertexArray(vao)
    glBindBuffer(GL_ARRAY_BUFFER, vbo)
    glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)

    stride = 8 * 4  # 8 floats, 4 bytes
    glEnableVertexAttribArray(0)
    glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))
    glEnableVertexAttribArray(1)
    glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(12))
    glEnableVertexAttribArray(2)
    glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(24))

    glBindBuffer(GL_ARRAY_BUFFER, 0)
    glBindVertexArray(0)

    vcount = vertices.size // 8
    return vao, vbo, vcount
