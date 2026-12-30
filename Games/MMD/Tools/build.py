"""Export the shared GLBs as poseable PMX 2.0 photo sets."""

import json
import runpy
from hashlib import sha256
from pathlib import Path
from struct import pack

import numpy as np
import photo
import show
from PIL import Image
from ropes import ROPE_VERTEX, RopeRig

GAME = Path(__file__).resolve().parents[1]
OUT = GAME / 'Builds'
placement = runpy.run_path(str(GAME.parents[1] / 'Common/Tools/photo_placement.py'))
FOCUS, place = placement['FOCUS'], placement['place']
VERTEX = np.dtype([('data', '<f4', 8), ('skin', 'u1'), ('root', '<i4'), ('edge', '<f4')])


def text(value):
    data = value.encode('utf-16-le')
    return pack('<i', len(data)) + data


def stages(title):
    # Share the GLB decoder's transform, tint and provenance checks. Use its
    # in-memory batches before the Unity-specific index and palette packing.
    shared = runpy.run_path(str(GAME.parents[1] / 'Common/Tools/Unity/skymap.py'))
    decode = shared['decode_map']
    _, meta, images, normals, batches, counts, _, _ = decode(title, rigged=True, split_arena=title == "Arena")
    assert tuple(counts) == shared['SETS'][title]
    return meta, images, normals, batches, counts[1]


def export(title, folder):
    meta, images, normals, batches, triangles = stages(title)
    name = 'Skyline_' + title
    folder.mkdir(parents=True, exist_ok=True)
    rig = RopeRig(title)
    textures, parts, opaque = [], [], {}
    for i, image in enumerate(images):
        file = folder / (f"source{i:02d}.png")
        file.write_bytes(image)
        assert file.read_bytes() == image
        with Image.open(file) as png:
            png.verify()
        if i not in normals:
            # PMX always samples PNG alpha, even for GLB OPAQUE materials.
            # Keep the untouched source on disk for credits and masked parts.
            if any(k[1] == i and not k[3] for k in batches):
                with Image.open(file) as src:
                    if src.convert('RGBA').getchannel('A').getextrema()[0] < 255:
                        opaque[i] = f"opaque{i:02d}.png"
                        src.convert('RGB').save(folder / opaque[i])
                        textures.append(opaque[i])
            if i not in opaque or any(k[1] == i and k[3] for k in batches):
                textures.append(file.name)
    offset = 0
    for key, chunks in batches.items():
        group, image, clamp, cut, tint, _metal, _smooth, _glow = key
        indices, count = [], 0
        for xyz, _norm, _uv, faces in chunks:
            indices.append(faces.astype('<i4').ravel() + count + offset)
            count += len(xyz)
        xyz, norm, uv = [np.concatenate(c) for c in list(zip(*chunks))[:3]]
        tex = -1
        if image == -1:
            # Each face has one swatch. Keep a full filtering gutter around it.
            colors, inv = np.unique(uv, axis=0, return_inverse=True)
            inv = inv.ravel()
            width = min(128, len(colors))
            height = (len(colors) + width - 1) // width
            pixels = np.zeros((height * width, 3), 'u1')
            pixels[: len(colors)] = colors
            palette = pixels.reshape(height, width, 3).repeat(8, 0).repeat(8, 1)
            file = folder / (f"palette{len(parts):02d}.png")
            Image.fromarray(palette).save(file)
            tex = len(textures)
            textures.append(file.name)
            uv = np.column_stack(((inv % width + 0.5) / width, (inv // width + 0.5) / height))
        else:
            uv = uv.copy()
            uv[:, 1] = 1 - uv[:, 1]
            if image not in normals:
                original = f"source{image:02d}.png"
                tex = textures.index(original if cut else opaque.get(image, original))
                if clamp:
                    # PMX uses repeat addressing. Constrain atlas coordinates.
                    uv = np.clip(uv, 0.00001, 0.99999)
        moving = group.startswith('Rope_')
        vertices = np.zeros(count, ROPE_VERTEX if moving else VERTEX)
        vertices['data'] = np.column_stack((place(title, xyz) * 10, norm, uv))
        if moving:
            rig.bind(group, vertices)
        vertices['edge'] = 1
        faces = np.concatenate(indices).astype('<i4')
        assert np.isfinite(vertices['data']).all() and offset <= faces.min() <= faces.max() < offset + count
        parts.append((group, vertices, faces, tint, tex, cut))
        offset += count
    assert sum(len(p[2]) for p in parts) == triangles * 3
    credit = meta['project'] + ' ' + meta['sha256']
    path = folder / (name + '.pmx')
    with path.open('wb') as stream:
        w = stream.write
        w(b'PMX ' + pack('<f9B', 2.0, 8, 0, 0, 4, 4, 4, 4, 4, 4))
        w(text(name) * 2 + text(credit) * 2)
        w(pack('<i', offset))
        for part in parts:
            w(part[1].tobytes())
        w(pack('<i', triangles * 3))
        for part in parts:
            w(part[2].tobytes())
        w(pack('<i', len(textures)))
        for tex in textures:
            w(text(tex))
        w(pack('<i', len(parts)))
        for i, (group, _, faces, tint, tex, _cut) in enumerate(parts):
            rgb = np.array(tint)
            w(text(f'{group}_{i:03d}') * 2)
            w(
                pack('<11fB5fii3B', *rgb, 1, 0, 0, 0, 1, *(rgb * 0.45), 15, 0, 0, 0, 1, 0, tex, -1, 0, 1, 0)
                + text('')
                + pack('<i', len(faces))
            )
        rig.write(w, text, [p[0] for p in parts])
    for filename, data in photo.files(title).items():
        (folder / filename).write_bytes(data)
    if title == 'Arena':
        for filename, data in show.files().items():
            (folder / filename).write_bytes(data)
    meta.update(
        vertices=offset,
        triangles=triangles,
        materials=len(parts),
        textures=textures,
        ropeControls=len(rig.spans) * 5,
        focus=FOCUS[title],
        pmxSHA256=sha256(path.read_bytes()).hexdigest(),
    )
    (folder / 'source.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf8')
    print(title, offset, triangles, len(parts), len(textures), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    for title in FOCUS:
        export(title, OUT / ('Skyline_' + title))
