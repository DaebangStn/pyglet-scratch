import pyglet
from pyglet.gl import *
from pyglet.math import Mat4, Vec3
from pyglet.graphics.shader import Shader, ShaderProgram
import numpy as np
from pathlib import Path


from pyglet.gl.gl_compat import glMatrixMode

m_height = -98.09
z_near_max = 0.1
z_far_max = 1000
window = pyglet.window.Window(width=540, height=540, resizable=True)
batch2D = pyglet.graphics.Batch()
batch3D = pyglet.graphics.Batch()
print("OpenGL Context: {}".format(window.context.get_info().version))

"""
Cannot use default shader because texture in the model triggers useMaterial.
So that we need a shader which ignores texture.
"""
vertex_source = """#version 330 core
    in vec3 position;
    in vec4 colors;
    out vec4 vertex_colors;

    uniform WindowBlock 
    {                       // This UBO is defined on Window creation, and available
        mat4 projection;    // in all Shaders. You can modify these matrixes with the
        mat4 view;          // Window.view and Window.projection properties.
    } window;  

    void main()
    {
        gl_Position = window.projection * window.view * vec4(position, 1);
        vertex_colors = colors;
    }
"""

fragment_source = """#version 330 core
    in vec4 vertex_colors;
    out vec4 final_color;

    void main()
    {
        final_color = vertex_colors;
    }
"""


@window.event
def on_draw():
    global m1, m2, m_height
    m_height = (m_height + 0.1)
    m1.matrix = Mat4.from_translation(Vec3(0.0, m_height, 1.16))
    m2.matrix = Mat4.from_translation(Vec3(0.0, m_height * 2, 1.16))

    window.clear()
    batch2D.draw()
    batch3D.draw()
    m2.draw()


@window.event
def on_resize(width, height):
    window.viewport = (0, 0, *window.get_framebuffer_size())
    window.projection = Mat4.perspective_projection(window.aspect_ratio, z_near=z_near_max, z_far=z_far_max, fov=60)
    return pyglet.event.EVENT_HANDLED


rot_x = 0
rot_y = 0


@window.event
def on_mouse_drag(x, y, dx, dy, buttons, modifiers):
    global rot_x, rot_y

    rot_x += dx / 100
    rot_y += dy / 100

    window.view = Mat4.look_at(position=Vec3(0, 0, view_height), target=Vec3(0, 0, 0), up=Vec3(0, 1, 0)) @ \
                  Mat4.from_rotation(rot_x, Vec3(0, 1, 0)) @ \
                  Mat4.from_rotation(rot_y, Vec3(1, 0, 0))

    return pyglet.event.EVENT_HANDLED


view_height = 200


@window.event
def on_mouse_scroll(x, y, scroll_x, scroll_y):
    global view_height
    view_height += scroll_y * 4
    window.view = Mat4.look_at(position=Vec3(0, 0, view_height), target=Vec3(0, 0, 0), up=Vec3(0, 1, 0)) @ \
                  Mat4.from_rotation(rot_x, Vec3(0, 1, 0)) @ \
                  Mat4.from_rotation(rot_y, Vec3(1, 0, 0))

    return pyglet.event.EVENT_HANDLED


def axis_position_color(direction: np.ndarray, length: float = 10.0, thickness: float = 0.1):
    assert len(direction) == 3, f"Direction must be a 3D vector. Got {direction}"
    dir_length = np.linalg.norm(direction)
    assert dir_length > 0, f"Direction must have a length greater than 0. Got {dir_length}"

    direction /= dir_length
    colors = np.tile(np.append(direction, 1.0), 8)

    # picks two orthonormal vectors to the direction
    if direction[0] != 0 or direction[1] != 0:
        ax1 = np.array([direction[1], -direction[0], 0])
        ax2 = np.cross(direction, ax1)
        ax1 /= np.linalg.norm(ax1)
        ax2 /= np.linalg.norm(ax2)
    else:
        ax1 = np.array([1, 0, 0])
        ax2 = np.array([0, 1, 0])

    positions = [element for i in [-thickness, thickness]
                 for j in [-thickness, thickness]
                 for k in [0.0, length]
                 for element in (direction * k + ax1 * i + ax2 * j)]

    return tuple(positions), tuple(colors)


if __name__ == "__main__":
    global m1, m2
    g1 = pyglet.graphics.Group()
    g2 = pyglet.graphics.Group()

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)
    pyglet.gl.glClearColor(0.2, 0.3, 0.3, 1)

    pos1, col1 = axis_position_color(np.array([0.0, 0.0, 1.0]), 400, 0.5)
    pos2, col2 = axis_position_color(np.array([0.0, 1.0, 0.0]), 400, 0.5)
    pos3, col3 = axis_position_color(np.array([1.0, 0.0, 0.0]), 400, 0.5)
    indices = [
        0, 1, 2, 1, 3, 2,  # Front face
        5, 4, 7, 4, 6, 7,  # Back face
        4, 5, 0, 5, 1, 0,  # Top face
        2, 3, 6, 3, 7, 6,  # Bottom face
        4, 0, 6, 0, 2, 6,  # Left face
        1, 5, 3, 5, 7, 3  # Right face
    ]

    vert_shader = Shader(vertex_source, 'vertex')
    frag_shader = Shader(fragment_source, 'fragment')
    program = ShaderProgram(vert_shader, frag_shader)
    program.use()
    program.vertex_list_indexed(8, GL_TRIANGLES, batch=batch2D, indices=indices,
                                position=('f', pos1), colors=('f', col1))
    program.vertex_list_indexed(8, GL_TRIANGLES, batch=batch2D, indices=indices,
                                position=('f', pos2), colors=('f', col2))
    program.vertex_list_indexed(8, GL_TRIANGLES, batch=batch2D, indices=indices,
                                position=('f', pos3), colors=('f', col3))

    m1 = pyglet.resource.model("skeleton_obj/Pelvis.obj", batch=batch3D)
    m1.matrix = Mat4.from_translation(Vec3(0.0, -98.09, 1.16))

    m2 = pyglet.resource.model("skeleton_obj/Spine.obj")
    m2.matrix = Mat4.from_translation(Vec3(0.0, -198.09, 1.16))

    # asset_path = Path("skeleton_obj/")
    # for p in asset_path.iterdir():
    #     if p.suffix == ".obj" and p.is_file():
    #         pyglet.resource.model(p.as_posix(), batch=batch3D)

    window.view = Mat4.look_at(position=Vec3(0, 0, view_height), target=Vec3(0, 0, 0), up=Vec3(0, 1, 0))
    pyglet.app.run()
