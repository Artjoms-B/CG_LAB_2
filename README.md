# Computer Graphics – Lab 2

## Description
Interactive 3D scene implemented in Python using OpenGL.
The scene contains multiple curved objects, multiple light sources,
texture mapping with transformations, and user interaction.

## Features
- 3 curved 3D objects (sphere, cylinder, torus)
- Multiple light sources (directional + point light)
- Procedural textures with UV transformation
- Camera, object, and light transformations
- Mouse picking and keyboard interaction

## Controls
- Mouse drag – rotate camera
- Scroll – zoom
- Click – select object
- CTRL + Scroll - scale selected object
- X / Y / Z keys - camera static views
- TAB - next object
- A/D - X axis object move,
- W/S - Y axis object move 
- T/G - Z axis object move
- Arrow keys ←→ - rotate object around center (Y axis), 
- Arrow keys ↑↓ - rotate object around center (X axis)
- C/V - object scale
- R - reset selected object
- 1 – toggle texture animation
- 2 – toggle point light orbit
- ESC - quit

## Requirements
- Python 3.10+
- PyOpenGL
- GLFW
- NumPy

## Run
```bash
python main.py
