"""Keep the Housing arena near the mesh and buffer sizes of Training."""

from io import BytesIO

import numpy as np
from PIL import Image


def scenery(vertices, triangles, group):
    # Only solid-colour scenery. Keep ring surfaces, moving ropes and UV art intact.
    if group not in ('Set', 'Crowd', 'Ceiling', 'Backdrop') or len(vertices) < 1000:
        return vertices, triangles
    from fast_simplification import simplify

    uv = vertices[:, 6:]
    assert np.all(uv[triangles] == uv[triangles[:, :1]])
    tiles, ids = np.unique(uv[triangles[:, 0]], axis=0, return_inverse=True)
    chunks, indices = [], []
    offset = 0
    for idx, tile in enumerate(tiles):
        faces = triangles[ids.ravel() == idx]
        points, remap = np.unique(vertices[faces.ravel(), :3], axis=0, return_inverse=True)
        local = remap.reshape(-1, 3).astype(np.int32)
        if len(local) > 1000:
            ratio = 0.38 if group == 'Crowd' else 0.32
            points, local = simplify(points, local, target_count=int(len(local) * ratio))
        points = points.astype('<f4')
        a, b, c = points[local.T]
        normal = np.cross(b - a, c - a)
        size = np.linalg.norm(normal, axis=1)
        keep = size > 1e-8
        local = local[keep]
        normal = normal[keep] / size[keep, None]
        averaged = np.zeros_like(points)
        for corner in local.T:
            np.add.at(averaged, corner, normal)
        lengths = np.linalg.norm(averaged, axis=1)
        averaged[lengths < 1e-6] = (0, 1, 0)
        averaged /= np.linalg.norm(averaged, axis=1)[:, None]
        chunks.append(np.column_stack((points, averaged, np.broadcast_to(tile, (len(points), 2)))))
        indices.append(local + offset)
        offset += len(points)
    return np.vstack(chunks), np.vstack(indices)


# Leave gutters around every image for bilinear filtering with half-precision UVs.
TILES = {0: (8, 2064), 2: (4, 4), 3: (8, 2208), 4: (1048, 2208),
         5: (1576, 2208), 6: (1048, 2480), 7: (8, 3256)}
SIZE = 4096


def atlas(images):
    sheet = np.zeros((SIZE, SIZE, 4), dtype='u1')
    sizes = {}
    for index, (x, y) in TILES.items():
        bump, data = images[index]
        assert not bump
        image = Image.open(BytesIO(data)).convert('RGBA')
        if index == 2:
            image = image.resize((4088, 2044), Image.Resampling.LANCZOS)
        if index == 7:
            # Each fascia quad spans at most 3.17 repeats.
            image = image.resize((1020, 128), Image.Resampling.LANCZOS)
        sizes[index] = image.size
        pixels = np.array(image)
        if index == 0:
            # bg.shpk can display white glyph quads when tint or cutout is ignored.
            # Flatten the first two cells onto the same RGB as the Arena mat.
            assert image.size == (3072, 128)
            canvas = pixels[:, :2048]
            alpha = canvas[:, :, 3:] / np.float32(255)
            canvas[:, :, :3] = np.rint((1 - alpha) * [145, 169, 185] + alpha * [16, 34, 57])
            canvas[:, :, 3] = 255
            pixels[:, 2048:, :3] = [230, 239, 247]
        if index in (3, 4, 5, 6):
            pixels[:, :, 3] = 255
        if index == 7:
            pixels = np.tile(pixels, (1, 4, 1))
        h, w = pixels.shape[:2]
        sheet[y-4:y+h+4, x-4:x+w+4] = np.pad(pixels, ((4, 4), (4, 4), (0, 0)), mode='edge')
    return sizes, sheet


def map_uv(uv, image, sizes):
    if image == 7:
        quads = uv[:, 0].reshape(-1, 4)
        quads -= np.floor(quads.min(1))[:, None]
    assert uv.min() >= -0.001 and uv.max() <= (4 if image == 7 else 1) + 0.001
    uv[:] = (uv * sizes[image] + TILES[image]) / SIZE


def blackout(sheet):
    dark = sheet.copy()
    # The canvas and apron prints share tile zero and must stay bright.
    x, y = TILES[0]
    dark[:, :, :3] = np.rint(dark[:, :, :3] * np.float32(0.055))
    logo = np.s_[y - 4:y + 132, x - 4:x + 3076]
    dark[logo] = sheet[logo]
    return dark


def prioritize(parts, spans, materials):
    # Draw the canvas, rope PVC, signage, screens and shafts before the distant seats.
    def priority(index):
        name = materials[parts[index][2]]
        if index == 0:
            return 0
        if name.endswith('_screens.mtrl'):
            return 3
        if name.endswith('_lighting.mtrl'):
            return 4
        if name.endswith('_03.mtrl'):  # Tiled city backdrop
            return 5
        if parts[index][2] == 0:
            return 6
        return 1 if index in ropes else 2

    ropes = {i for ranges in spans.values() for i, _, _ in ranges}
    order = sorted(range(len(parts)), key=priority)
    new_index = {old: new for new, old in enumerate(order)}
    parts[:] = [parts[i] for i in order]
    for key, ranges in spans.items():
        spans[key] = [(new_index[i], start, end) for i, start, end in ranges]
    assert len(parts) <= 9 and len(materials) <= 6
    assert sum(len(p[0]) for p in parts) < 320000
    assert sum(p[1].size for p in parts) < 1048576


def canvas_ink(vertices, image, swatch):
    """Turn the two canvas print quads into opaque, palette-coloured letter strokes."""
    assert vertices.shape == (8, 8)
    mask = Image.open(BytesIO(image)).getchannel('A')
    quads = []
    for word in vertices.reshape(2, 4, 8):
        uv = word[:, 6:]
        low, high = uv.min(0), uv.max(0)
        assert high[0] <= 2 / 3
        corners = word[np.argsort((uv[:, 1] > low[1]).astype(int) * 2 + (uv[:, 0] > low[0])), :3]
        origin, right, bottom, _ = corners
        box = tuple(np.r_[low, high] * np.tile(mask.size, 2))
        pixels = np.array(mask.resize((512, 64), Image.Resampling.BOX, box=box)) >= 128
        # Merge identical spans across rows to keep the geometry compact.
        quads_word = []
        runs = {}
        for y, row in enumerate(pixels):
            active = set()
            for start, stop in np.flatnonzero(np.diff(np.r_[False, row, False])).reshape(-1, 2):
                key = (start, stop)
                active.add(key)
                if key not in runs:
                    runs[key] = [start, y, stop, y + 1]
                    quads_word.append(runs[key])
                else:
                    runs[key][3] = y + 1
            runs = {k: runs[k] for k in active}
        assert len(quads_word) > 20
        rect = np.asarray(quads_word)
        s = rect[:, [0, 0, 2, 2]].reshape(-1, 1) / 512
        t = rect[:, [1, 3, 3, 1]].reshape(-1, 1) / 64
        quads.append(origin + (right - origin) * s + (bottom - origin) * t)
    points = np.vstack(quads)
    attrs = np.broadcast_to([0, 1, 0, *swatch], (len(points), 5))
    mesh = np.column_stack((points, attrs)).astype('<f4')
    indices = np.arange(len(points)).reshape(-1, 4)[:, [[0, 1, 2], [0, 2, 3]]].reshape(-1, 3)
    a, b, c = points[indices[0]]
    if np.cross(b - a, c - a)[1] < 0:
        indices = indices[:, ::-1]
    return mesh, indices.astype('<u2')
