import numpy as np
from OpenGL.GL import *

def make_checker_texture(size=256, squares=8):
    img = np.zeros((size, size, 3), dtype=np.uint8)
    step = max(1, size // squares)
    for y in range(size):
        for x in range(size):
            c = ((x // step) + (y // step)) % 2
            img[y, x] = (220, 220, 220) if c == 0 else (40, 40, 40)
    return img

def make_stripes_texture(size=256, stripes=16):
    img = np.zeros((size, size, 3), dtype=np.uint8)
    step = max(1, size // stripes)
    for y in range(size):
        for x in range(size):
            c = (x // step) % 2
            img[y, x] = (50, 160, 255) if c == 0 else (255, 110, 40)
    return img

def upload_texture(rgb_u8: np.ndarray) -> int:
    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    h, w, _ = rgb_u8.shape
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, w, h, 0, GL_RGB, GL_UNSIGNED_BYTE, rgb_u8)
    glGenerateMipmap(GL_TEXTURE_2D)

    glBindTexture(GL_TEXTURE_2D, 0)
    return tex
