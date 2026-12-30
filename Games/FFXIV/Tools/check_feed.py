"""Independent GPU pass on the actual PMP. Does not connect to the FFXIV process."""

import argparse
from io import BytesIO
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import moderngl as gl
import numpy as np
from PIL import Image
from preview import decode


def view(eye, aim, fov):
    forward = np.subtract(aim, eye, dtype=float)
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, [0, 1, 0])
    right /= np.linalg.norm(right)
    rot = np.stack((right, np.cross(right, forward), -forward))
    matrix = np.eye(4)
    matrix[:3, :3] = rot
    matrix[:3, 3] = -rot @ eye
    y = 1 / np.tan(np.radians(fov / 2))
    clip = np.array([[y * 9 / 16, 0, 0, 0], [0, y, 0, 0], [0, 0, -1.0004, -0.080016], [0, 0, -1, 0]])
    return (clip @ matrix).T.astype('f4').tobytes()


def check(package, output, dim):
    with ZipFile(package) as archive, ZipFile(BytesIO(archive.read('SkylineBoxing-FFXIV-Arena.pmp'))) as pmp:
        vertices, faces, slots, textures = decode(pmp, 'Arena', dim)
    draw, read, feed, main, ctx, panels, vertices = renderer(vertices, faces, slots, textures)
    observer = view((0, 6, 11), (0, 7.75, 3.91), 39)
    camera = view((1.7, 2.25, 2.8), (0, 1.1, 0), 45)
    side = view((-2, 1.8, 2.8), (0, 1.1, 0), 45)
    draw(feed, camera, 0, False)
    base = read(feed)
    draw(main, observer, 0, False)
    off = read(main)
    draw(main, observer, 0, True)
    on = read(main)
    assert np.mean(off != on) > 0.08, 'Main camera did not see the board'
    draw(feed, side, 0, False)
    assert np.mean(read(feed) != base) > 0.1, 'No independent camera change'
    draw(main, observer, 0, True)
    assert np.mean(read(main) != on) > 0.05
    draw(main, observer, 0, False)
    assert np.array_equal(off, read(main)), 'Did not restore original boards'
    ctx.finish()
    start = perf_counter()
    frames = 60
    for x in np.linspace(-0.85, 0.85, frames):
        draw(feed, camera, x, False)
        draw(main, observer, x, True)
    ctx.finish()
    rate = frames / (perf_counter() - start)
    result = read(feed)
    green = np.all(result == (0, 255, 0), axis=2)
    assert green.sum() > 500 and np.mean(base != result) > 0.01
    shots = []
    for i, pair in enumerate(panels.reshape(8, 2, 3)):
        points = vertices[np.unique(pair), :3]
        centre = points.mean(axis=0)
        direction = centre * [1, 0, 1]
        direction /= np.linalg.norm(direction)
        width = 2 * np.linalg.norm(points[:, [0, 2]] - centre[[0, 2]], axis=1).max()
        eye = centre + direction * width * (0.9 if np.linalg.norm(centre[[0, 2]]) < 10 else -0.9)
        shot = view(eye, centre, 38)
        shots.append(shot)
        draw(main, shot, 0.85, True)
        board = read(main)
        mask = np.all(board == (0, 255, 0), axis=2)
        assert mask.sum() > 300, (i, 'missing feed', mask.sum())
        assert np.where(mask)[1].mean() > 384 and np.where(mask)[0].mean() < 255, (i, 'orientation')
    # Move only the test card in the feed. The main scene and board cameras stay fixed.
    draw(feed, camera, -0.85, False)
    for i, shot in enumerate(shots):
        draw(main, shot, 0.85, True)
        mask = np.all(read(main) == (0, 255, 0), axis=2)
        assert mask.sum() > 300 and np.where(mask)[1].mean() < 384, (i, 'stale board')
    if output:
        draw(feed, camera, 0.85, False)
        draw(main, observer, 0.85, True)
        Image.fromarray(np.vstack((result, read(main)))).save(output)
    print(ctx.info['GL_RENDERER'], f'{rate:.1f} pairs/s, 8 panels, ring only = {dim}')


def renderer(vertices, faces, slots, textures, marker_enabled=True):
    # The exporter appends the screen material after the beam material.
    panels = faces[slots == len(textures) - 1]
    assert panels.shape == (16, 3)
    ctx = gl.create_standalone_context(require=330)
    ctx.enable(gl.DEPTH_TEST)
    shader = ctx.program(
        vertex_shader="""#version 330
        uniform mat4 vp;
        uniform vec3 offset;
        in vec3 position;
        in vec2 uv;
        in vec3 tint;
        out vec2 st;
        out vec3 color;
        void main() {
            gl_Position = vp * vec4(position+offset,1);
            st = uv;
            color = tint;
        }
    """,
        fragment_shader="""#version 330
        uniform sampler2D image;
        uniform bool live;
        in vec2 st;
        in vec3 color;
        out vec4 pixel;
        void main() {
            vec4 texel = texture(image, live ? vec2(st.x,1-st.y) : st);
            if (texel.a < .5) discard;
            pixel = vec4(texel.rgb * color,1);
        }
    """,
    )

    def mesh(vbo, indices):
        return ctx.vertex_array(
            shader, [(vbo, '3f 2f 3f', 'position', 'uv', 'tint')], ctx.buffer(indices.astype('i4').tobytes())
        )

    vbo = ctx.buffer(vertices.astype('f4').tobytes())
    room = []
    for i, (pixels, clamp) in enumerate(textures[:-1]):
        tex = ctx.texture(pixels.shape[1::-1], 4, pixels.tobytes())
        tex.swizzle = 'BGRA'
        tex.repeat_x = tex.repeat_y = not clamp
        room.append((tex, mesh(vbo, faces[slots == i])))
    screens = mesh(vbo, panels)
    # A moving green test card at ring centre represents a changing scene.
    card = np.array(
        [[x, y, 0, 0, 0, 0, 1, 0] for x, y in [(-0.24, 0.5), (0.24, 0.5), (0.24, 1.8), (-0.24, 1.8)]], 'f4'
    )
    marker = mesh(ctx.buffer(card.tobytes()), np.array([0, 1, 2, 0, 2, 3]))
    white = ctx.texture((1, 1), 4, bytes([255] * 4))
    size = (768, 432)

    def target():
        return ctx.framebuffer(ctx.texture(size, 4), ctx.depth_renderbuffer(size))

    feed, main = target(), target()
    image = feed.color_attachments[0]

    def draw(dst, vp, x, live):
        dst.use()
        dst.clear(0.04, 0.05, 0.07, 1)
        shader['vp'].write(vp)
        shader['offset'].value = (0, 0, 0)
        shader['live'].value = False
        for tex, vao in room:
            tex.use()
            vao.render()
        white.use()
        shader['offset'].value = (x, 0, 0)
        if marker_enabled:
            marker.render()
        if live:
            shader['offset'].value = (0, 0, 0)
            shader['live'].value = True
            image.use()
            screens.render()
            white.use()

    def read(dst):
        return np.frombuffer(dst.read(components=3), 'u1').reshape(432, 768, 3)[::-1]

    return draw, read, feed, main, ctx, panels, vertices


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zip', type=Path)
    parser.add_argument('--capture', type=Path)
    parser.add_argument('--dim', action='store_true')
    args = parser.parse_args()
    check(args.zip, args.capture, args.dim)
