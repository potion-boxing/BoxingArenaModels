"""Headless Blender check of the packaged rigid props, independent of source geometry."""

import json
import sys
from io import BytesIO
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

import numpy as np

OUT = Path(__file__).resolve().parents[1] / 'Builds'
CAMERAS = {
    'Arena': ((-5, 3, -6), (0, 0.55, 0), 1.45),
    'Training': ((5, 2.45, 7), (4, 1.25, 0), 1.9),
    'WeighIn': ((-3.8, 1.49, 6.75), (0.55, 1.56, -0.50), 1.2),
}


def decode(archive, title, dim, options=None):
    options = options or {}
    """Read only this exporter's single-stream MDL and its diffuse MTRL bindings."""
    files = json.loads(archive.read('default_mod.json'))['Files']
    info = json.loads(archive.read('SkylineSource.json'))
    if 'sourceTriangles' in info:
        for name in ('group_002_lighting.json', 'group_003_screens.json'):
            group = json.loads(archive.read(name))
            files.update(group['Options'][options.get(group['Name'], group['DefaultSettings'])]['Files'])
        files.update(json.loads(archive.read('group_004_ring_only.json'))['Options'][int(dim)]['Files'])
    if info['ropeOptions']:
        group = json.loads(archive.read('group_001_rope_pose.json'))
        files.update(group['Options'][options.get(group['Name'], group['DefaultSettings'])]['Files'])
    assert info['source'] == title and info['project'] == 'potion-boxing/BoxingArenaModels'
    housing = info.get('housingModel')
    if not housing:
        directory = f"chara/weapon/w9001/obj/body/b{info['body']:04d}"

    def read(path):
        return archive.read(files[path])

    raw = read(housing or directory + f"/model/w9001b{info['body']:04d}.mdl")
    stack, _, count, materials, vo, io = unpack_from('<IIHHI8xI', raw, 4)
    start = 68 + stack + 8
    names = raw[start : start + unpack_from('<I', raw, start - 4)[0]]
    meshes = start + len(names) + 56 + 180
    textures = []
    for i in range(materials):
        (offset,) = unpack_from('<I', raw, meshes + count * 52 + i * 4)
        name = names[offset : names.index(0, offset)].decode('ascii')
        mat = read(name if housing else directory + '/material/v0001' + name)
        string_start = 16 + 4 * sum(mat[12:15])
        diffuse = string_start + unpack_from('<H', mat, 16)[0]
        tex = read(mat[diffuse : mat.index(0, diffuse)].decode('ascii'))
        width, height = unpack_from('<HH', tex, 8)
        pixels = np.frombuffer(tex, 'u1', offset=80).reshape(height, width, 4)
        textures.append((pixels, bool(unpack_from('<I', mat, len(mat) - 48)[0] & 0xA)))

    vertices, triangles, slots = [], [], []
    base = 0
    for i in range(count):
        n, size, material, first, off = unpack_from('<H2xIH6xII', raw, meshes + i * 36)
        v = np.frombuffer(raw, 'u1', n * 40, vo + off).reshape(n, 40)
        xyz = v[:, :12].view('<f4')
        uv = v[:, 32:36].view('<f2')
        vertices.append(np.column_stack((xyz, uv, v[:, 28:31] / 255.0)))
        indices = np.frombuffer(raw, '<u2', size, io + first * 2).reshape(-1, 3)
        assert indices.max() < n
        triangles.append(indices.astype('i4') + base)
        slots.append(np.full(len(indices), material))
        base += n
    assert sum(map(len, triangles)) == info['triangles']
    return np.concatenate(vertices), np.concatenate(triangles), np.concatenate(slots), textures


def preview(title, archive, shot=None, path=None, dim=False, options=None):
    import bpy
    from mathutils.bvhtree import BVHTree

    vertices, faces, slots, textures = decode(archive, title, dim, options)
    assert np.isfinite(vertices).all()
    tree = BVHTree.FromPolygons(vertices[:, :3].tolist(), faces.tolist(), all_triangles=True)
    # Probe the actual decoded surface beneath an actor's feet at scale one.
    # The centre logo is layered above the canvas. Probe the bare mat on each side too.
    for centre in (0, 11.30) if title == 'Training' else (0,):
        for offset in (-1.0, -0.12, 0.0, 0.12, 1.0):
            x = centre + offset
            point, _, _, _ = tree.ray_cast((x, 0.10, 0), (0, -1, 0), 0.2)
            assert point is not None and abs(point.y) < 0.001, (title, x, point)
            print(title, 'foot', x, 'surface height', point.y, flush=True)

    width, height = 768, 432
    eye, aim, span = shot or CAMERAS[title]
    forward = np.subtract(aim, eye)
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, (0, 1, 0))
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    y, x = np.mgrid[:height, :width]
    rays = (
        forward
        + span / width * ((x + 0.5 - width / 2)[..., None] * right + (y + 0.5 - height / 2)[..., None] * up)
    ).reshape(-1, 3)
    rgb = np.zeros_like(rays)
    ids = np.arange(len(rays))
    origin = np.broadcast_to(eye, rays.shape).copy().astype(float)
    for _ in range(10):
        if not len(ids):
            break
        hits = [(i, p, k) for i in ids for p, _, k, _ in [tree.ray_cast(origin[i], rays[i])] if k is not None]
        if not hits:
            break
        idx, points, face = map(np.asarray, zip(*hits))
        a, b, c = vertices[faces[face]].transpose(1, 0, 2)
        ab, ac, ap = b[:, :3] - a[:, :3], c[:, :3] - a[:, :3], points - a[:, :3]
        n = np.cross(ab, ac)
        n /= (n * n).sum(1)[:, None]
        u = (np.cross(ap, ac) * n).sum(1)
        v = (np.cross(ab, ap) * n).sum(1)
        attrs = a[:, 3:] + u[:, None] * (b[:, 3:] - a[:, 3:]) + v[:, None] * (c[:, 3:] - a[:, 3:])
        rgba = np.empty((len(idx), 4), dtype='u1')
        for slot, (tex, clamp) in enumerate(textures):
            selected = slots[face] == slot
            uv = attrs[selected, :2]
            uv = np.clip(uv, 0, 0.99999999) if clamp else uv % 1.0
            s, t = (uv * tex.shape[1::-1]).astype(int).T
            rgba[selected] = tex[t, s]
        solid = rgba[:, 3] >= 128
        rgb[idx[solid]] = rgba[solid, 2::-1] * attrs[solid, 2:] / 255.0
        ids = idx[~solid]
        origin[ids] = points[~solid] + 0.00005 * rays[ids]
    assert np.isfinite(rgb).all() and rgb.std() > 0.04
    image = bpy.data.images.new(title, width, height, alpha=False)
    image.pixels.foreach_set(np.column_stack((rgb, np.ones(len(rgb)))).astype('f').ravel())
    image.file_format = 'PNG'
    image.filepath_raw = str(path or OUT / f'{title}-albedo.png')
    image.save()
    bpy.data.images.remove(image)


if __name__ == '__main__':
    if '--housing' in sys.argv:
        for title in CAMERAS:
            with ZipFile(OUT / f'SkylineBoxing-FFXIV-Housing-{title}.pmp') as prop:
                preview(title, prop, path=OUT / f'Housing-{title}.png')
                if title == 'Arena':
                    preview(title, prop, path=OUT / 'Housing-match.png',
                            options={'Lighting': 4, 'Rope pose': 1})
                    for dim in (False, True):
                        preview(title, prop, ((13, 6, 0), (3.91, 7.75, 0), 1.05),
                                OUT / f'Housing-screen-{int(dim)}.png', dim)
    elif '--probe' in sys.argv:
        with ZipFile(OUT / 'SkylineBoxing-FFXIV-Housing-0756-Test.pmp') as prop:
            preview('Arena', prop, path=OUT / 'Housing-0756.png')
    elif '--' in sys.argv:
        folder = Path(sys.argv[-1])
        with ZipFile(folder / 'seed.pmp') as prop:
            preview('Arena', prop, CAMERAS['Arena'], folder / 'Ringside.png')
            preview('Arena', prop, ((2, 5.2, 3), (0.0, 0.0, 0.0), 1.95), folder / 'Overhead.png')
    else:
        with ZipFile(OUT / 'SkylineBoxing-FFXIV-GPose.zip') as bundle:
            for title in CAMERAS:
                with ZipFile(BytesIO(bundle.read(f'SkylineBoxing-FFXIV-{title}.pmp'))) as prop:
                    preview(title, prop)
                    if title == 'Arena':
                        preview(title, prop, path=OUT / 'Arena-ring-only.png', dim=True)
