"""Arena-only scenery layers. All positions in metres relative to the canvas."""

from io import BytesIO

import numpy as np
from PIL import Image

# Make room for two selectable materials without discarding a source mesh.
# These three clamped images have no tiling. Replicate edge texels for bilinear sampling.
TILES = {3: (2, 2), 4: (1030, 2), 6: (1030, 262)}
SIZE = (2048, 2048)


def atlas(images):
    sheet = Image.new('RGB', SIZE)
    layout = {}
    for index, (x, y) in TILES.items():
        bump, data = images[index]
        assert not bump
        im = Image.open(BytesIO(data)).convert('RGB')
        assert x + im.width + 2 <= SIZE[0] and y + im.height + 2 <= SIZE[1]
        layout[index] = im.size
        sheet.paste(
            Image.fromarray(np.pad(np.asarray(im), ((2, 2), (2, 2), (0, 0)), mode='edge')), (x - 2, y - 2)
        )
    out = BytesIO()
    sheet.save(out, 'PNG')
    images[3] = False, out.getvalue()
    return layout


class Quads:
    def __init__(self):
        self.rows, self.indices = [], []

    def add(self, corners, uv=(0, 0, 1, 1), reverse=False):
        x, y, X, Y = uv
        a, b, c, _d = corners
        normal = np.cross(b - a, c - a)
        normal /= np.linalg.norm(normal)
        if reverse:
            normal *= -1
        base = len(self.rows)
        for p, st in zip(corners, ((x, y), (x, Y), (X, Y), (X, y))):
            self.rows.append((*p, *normal, *st))
        for tri in ((0, 1, 2), (0, 2, 3)):
            self.indices.append([base + i for i in (tri[::-1] if reverse else tri)])

    def part(self, mid):
        return (
            np.array(self.rows, '<f4'),
            np.array(self.indices, '<u2'),
            mid,
            np.full((len(self.rows), 4), 255, 'u1'),
        )


def panels():
    mesh = Quads()
    for i in range(8):
        a = i * np.pi / 4
        radial = np.array([np.cos(a), 0, np.sin(a)])
        wall = i % 2
        radius, h, width = (27.29, 11.42, 12.6) if wall else (3.91, 7.75, 7.32)
        p = radius * radial + [0, h, 0]
        right = np.cross([0, 1, 0], -radial if wall else radial) * width * 0.5
        up = np.array([0, width * 9 / 32, 0])
        mesh.add([p - right + up, p - right - up, p + right - up, p + right + up])
    return mesh


def beams(aim=None):
    mesh = Quads()

    def lamp(slot, src, ground, radius):
        # Padded UVs in a 4-column texture. Two crossed shafts, visible from either side.
        x, X = slot / 4 + 0.001, (slot + 1) / 4 - 0.001
        for side in (np.array([1.0, 0, 0]), np.array([0.0, 0, 1])):
            r = side * radius
            points = [src - r * 0.14, ground - r, ground + r, src + r * 0.14]
            for reverse in (False, True):
                mesh.add(points, (x, 0.001, X, 0.499), reverse)
        r = np.array([radius, 0, 0])
        z = np.array([0, 0, radius])
        mesh.add([ground - r - z, ground - r + z, ground + r + z, ground + r - z], (x, 0.501, X, 0.999))

    for i, s in enumerate((-1, 1)):
        lamp(i, np.array([11.31 * s, 5.9, 18.91 * s]), np.array([13 * s, -0.96, 13 * s]), 1.42)
        lamp(
            2,
            np.array([4.77 * s, 12.91, 7.73 * s]),
            np.array([1.62 * s, 0.012, 1.62 * s] if aim is None else [aim[0], 0.012, aim[1]]),
            1.32,
        )
    return mesh


def lighting():
    # bg.shpk uses alpha test. Fixed coverage patterns approximate soft edges.
    y, x = np.mgrid[:512, :512] / 511.0
    r = np.hypot(2 * x - 1, 2 * y - 1)
    beam = (0.12 + 0.35 * (1 - y)) * (1 - (2 * x - 1) ** 2) ** 2
    pool = np.clip(0.69 * (1 - r * r) + 0.8 * np.exp(-(((r - 0.88) / 0.017) ** 2)), 0, 1)
    coverage = np.vstack([beam, pool])
    visible = np.random.default_rng(42).random(coverage.shape) < coverage
    colors = [(255, 53, 75), (47, 158, 255), (255, 193, 58)]
    for name, active in [
        ('Normal', ()),
        ('Red Entrance', (0,)),
        ('Blue Entrance', (1,)),
        ('Both', (0, 1)),
        ('Championship', (0, 1, 2)),
    ]:
        tex = np.zeros((1024, 2048, 4), 'u1')
        for i in active:
            patch = tex[:, 512 * i : 512 * (i + 1)]
            c = np.asarray(colors[i])
            patch[:, :, :3] = c + (255 - c) * coverage[:, :, None] * 0.69
            patch[:, :, 3] = visible * 255
        yield name, tex


def fixtures():
    # Housing can render transparent pixels as solid black. Keep every triangle
    # inside a short lamp head, with no crossed quads or decals on the mat.
    mesh = Quads()
    for sign in (-1, 1):
        for slot, origin, target in (
            (int(sign > 0), (11.31 * sign, 5.9, 18.91 * sign), (13 * sign, -0.96, 13 * sign)),
            (2, (4.77 * sign, 12.91, 7.73 * sign), (1.62 * sign, 0, 1.62 * sign)),
        ):
            center = np.array(origin)
            axis = np.array(target) - center
            axis /= np.linalg.norm(axis)
            right = np.cross(axis, [0, 1, 0])
            right /= np.linalg.norm(right)
            up = np.cross(axis, right)
            u = slot / 4 + 0.01
            uv = (u, 0.04, u + 0.23, 0.96)
            for i in range(16):
                a, b = np.pi * np.array([i, i + 1]) / 8
                r, t = [np.cos(k) * right + np.sin(k) * up for k in (a, b)]
                front = center + axis * 0.22
                mesh.add([center + r * 0.12, center + t * 0.12, front + t * 0.2, front + r * 0.2], uv)
                mesh.add([front + r * 0.2, front + t * 0.2, front + t * 0.03, front + r * 0.03], uv)
    return mesh


def fixture_colors():
    for name, slots in [('Normal', ()), ('Red Entrance', (0,)), ('Blue Entrance', (1,)),
                        ('Both', (0, 1)), ('Championship', (0, 1, 2))]:
        pixels = np.full((1024, 2048, 4), 255, 'u1')
        for i, color in enumerate([(245, 65, 73), (67, 145, 255), (255, 212, 135)]):
            pixels[:, i * 512:(i + 1) * 512, :3] = color if i in slots else (182, 196, 215)
        yield name, pixels
