"""Static TSO1 backgrounds. Python 3 + NumPy + Pillow, no game installation."""

import argparse
import json
import os
import runpy
import subprocess
import tempfile
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from struct import calcsize, pack, unpack

import numpy as np
from PIL import Image

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME.parents[1]
OUT = GAME / 'Builds/XP5'
STAGE = ROOT / '.work/tdcg'
CREDIT = 'potion-boxing/BoxingArenaModels'
placement = runpy.run_path(str(ROOT / 'Common/Tools/photo_placement.py'))
FOCUS = placement['FOCUS']
MATRIX = np.eye(4, dtype='<f4').tobytes()
RECORD = np.dtype([('data', '<f4', 8), ('count', '<i4'), ('index', '<i4'), ('weight', '<f4')])


# In metres, from the standing origin to 3 mm above the editor grid.
MAP_LIFT = {'Arena': 1.013, 'Training': 1.003, 'WeighIn': 0.203}


def read(stream, fmt):
    return unpack('<' + fmt, stream.read(calcsize('<' + fmt)))


def block(stream):
    return stream.read(read(stream, 'I')[0])


def integer(value):
    return pack('<I', value)


def cstring(value):
    return value.encode('cp932') + b'\0'


def string(stream):
    data = bytearray()
    while len(data) < 4096:
        ch = stream.read(1)
        if not ch:
            raise EOFError()
        if ch == b'\0':
            return data.decode('cp932')
        data.extend(ch)
    raise ValueError('Invalid TSO string')


def stripify(faces):
    """Walk directed edges. Connect runs with zero-area faces and restore winding."""
    edges = {}
    for i, (a, b, c) in enumerate(faces.tolist()):
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            edges[(x, y)] = (i, z)
    used = bytearray(len(faces))
    output = []
    for i, (a, b, c) in enumerate(faces.tolist()):
        if used[i]:
            continue
        used[i] = 1
        for start in ((a, b, c), (b, c, a), (c, a, b)):
            x, y, z = start
            pair = edges.get((z, y))
            if pair and not used[pair[0]]:
                break
        if output:
            output.extend([output[-1], x])
            if len(output) % 2:
                output.append(x)
        output.extend([x, y, z])
        while True:
            pair = edges.get((output[-1], output[-2]) if len(output) % 2 else (output[-2], output[-1]))
            if not pair or used[pair[0]]:
                break
            used[pair[0]] = 1
            output.append(pair[1])
    idx = np.asarray(output, dtype='<u2')
    # Reconstruct and compare all oriented triangles, including repeated instances.
    triangles = np.lib.stride_tricks.sliding_window_view(idx, 3).copy()
    triangles[1::2] = triangles[1::2, ::-1]

    def keys(t):
        x, y, z = t.astype(np.uint64).T
        a = (x << 32) + (y << 16) + z
        b = (y << 32) + (z << 16) + x
        c = (z << 32) + (x << 16) + y
        return np.sort(np.minimum(np.minimum(a, b), c)[(x != y) & (x != z) & (y != z)])

    assert np.array_equal(keys(faces), keys(triangles))
    assert len(idx) < 65536
    return idx


EFFECT = Path(__file__).with_name('Skyline.cgfx')


def effect_lines(path=EFFECT):
    lines = path.read_text(encoding='ascii').splitlines()
    if not any(line.startswith('technique ShadowOff_InkOff ') for line in lines):
        raise ValueError('Missing Skyline render technique')
    return lines


def compatible_texture(pixels, flat=False):
    # Preserve normalized UVs, including the centre of every palette swatch.
    h, w = pixels.shape[:2]
    size = tuple(min(512, 1 << (x - 1).bit_length()) for x in (w, h))
    if size == (w, h):
        return pixels
    mode = Image.Resampling.NEAREST if flat else Image.Resampling.LANCZOS
    scaled = np.array(Image.fromarray(pixels).resize(size, mode))
    scaled[:, :, 3] = np.where(scaled[:, :, 3] >= 128, 255, 0)
    return scaled


# RGB exponent and darkest shade. Keep more contrast in the night arena.
LIGHTING = {'Training': (0.76, 220), 'Arena': (0.80, 205)}


def lift_colors(pixels, exponent):
    # Lift dark walls and midtones without clipping white ropes or changing masks.
    x = np.arange(256, dtype=np.float64) / 255
    curve = np.rint(255 * x**exponent).astype('u1')
    result = pixels.copy()
    result[:, :, :3] = curve[pixels[:, :, :3]]
    return result


def shade(meta):
    floor = LIGHTING.get(meta.get('source'), (1, 155))[1]
    ramp = np.linspace(floor, 255, 256).round().astype('u1')
    pixels = np.full((4, 256, 4), 255, 'u1')
    pixels[:, :, :3] = ramp[None, :, None]
    return pixels


def cutoff(src):
    with src.open('rb') as f:
        assert f.read(4) == b'glTF'
        f.seek(12)
        size, kind = read(f, 'I4s')
        assert kind == b'JSON'
        doc = json.loads(f.read(size))
    values = {m.get('alphaCutoff', 0.5) for m in doc['materials'] if m.get('alphaMode') == 'MASK'}
    if len(values) > 1:
        raise ValueError('Mixed mask thresholds need separate material batches')
    for sampler in doc['samplers']:
        if sampler.get('wrapS', 10497) != sampler.get('wrapT', 10497):
            raise ValueError('Mixed wrap modes')
    return next(iter(values), 0.5)


def batches(title, scale, tall=False):
    textures = {}
    strips = []
    geometry = []

    def add(pixels, flat=False):
        pixels = compatible_texture(pixels, flat)
        if title in LIGHTING:
            pixels = lift_colors(pixels, LIGHTING[title][0])
        key = 'S' + sha256(pack('<II', *pixels.shape[:2]) + pixels.tobytes()).hexdigest()[:12]
        if key in textures and not np.array_equal(textures[key], pixels):
            raise ValueError('Texture identifier collision')
        textures.setdefault(key, pixels)
        return key

    with (STAGE / (title + '.skymap')).open('rb') as f:
        assert f.read(8) == b'SKYKK002'
        meta = json.loads(block(f))
        src = ROOT / 'Common/Models/GLB' / ('Skyline_' + title + '.glb')
        assert meta['project'] == CREDIT and meta['sha256'] == sha256(src.read_bytes()).hexdigest()
        threshold = cutoff(src)
        meta.update(alphaCutoff=threshold, maskedParts=0, clampedParts=0)
        raw = []
        for _ in range(read(f, 'I')[0]):
            (normal,) = read(f, '?')
            raw.append((normal, block(f)))
        meta['images'] = [sha256(data).hexdigest() for _, data in raw]
        cache = {}
        for part in range(read(f, 'I')[0]):
            group = block(f).decode()
            image, clamp, cut, *params = read(f, 'i??8f')
            tint = np.array(params[:3], np.float32)
            if image < 0:
                width, height = read(f, 'ii')
                palette = np.frombuffer(f.read(width * height * 4), np.uint8).reshape(height, width, 4)
                # Give each flat colour a gutter against bilinear filtering.
                tex = add(palette.repeat(8, axis=0).repeat(8, axis=1), flat=True)
            else:
                meta['maskedParts'] += int(cut)
                meta['clampedParts'] += int(clamp)
                key = (image, tuple(tint), cut, clamp)
                if key not in cache:
                    normal, data = raw[image]
                    if normal:
                        pixels = np.full((4, 4, 4), 255, np.uint8)
                    else:
                        pixels = np.array(Image.open(BytesIO(data)).convert('RGBA'))[::-1].copy()
                    pixels[:, :, :3] = np.rint(pixels[:, :, :3] * tint).clip(0, 255).astype('u1')
                    pixels[:, :, 3] = np.where(pixels[:, :, 3] >= threshold * 255, 255, 0) if cut else 255
                    if clamp:
                        pixels = np.pad(
                            pixels,
                            ((pixels.shape[0] // 2,) * 2, (pixels.shape[1] // 2,) * 2, (0, 0)),
                            mode='edge',
                        )
                    cache[key] = add(pixels)
                tex = cache[key]
            nv, ni = read(f, 'ii')
            v = np.frombuffer(f.read(nv * 32), '<f4').reshape(nv, 8).copy()
            faces = np.frombuffer(f.read(ni * 2), '<u2').reshape(-1, 3)
            assert np.isfinite(v).all() and faces.max() < nv
            # Undo the Unity adapter's handedness change. Blender TSO uses X,Z,-Y.
            v[:, :3] = placement['place'](title, v[:, :3])
            if title == 'WeighIn' and group == 'Walls':
                # The four coloured foot markers stood 5-11 mm above the platform.
                marks = (
                    (np.abs(v[:, 0]) < 0.8) & (np.abs(v[:, 2]) < 0.65) & (v[:, 1] > 0.004) & (v[:, 1] < 0.012)
                )
                v[marks, 1] *= 0.06
            if tall:
                from tall_ring import raise_hardware

                raise_hardware(title, v[:, :3])
            v[:, :3] *= scale
            v[:, [2, 5]] *= -1
            faces = faces[:, ::-1]
            if image < 0:
                # Keep UV triangles inside their flat-colour cells, including seams.
                offsets = np.random.default_rng(part).uniform(-0.24, 0.24, (nv, 2))
                v[:, 6:8] += offsets / [width, height]
            if clamp:
                size = np.array(textures[tex].shape[1::-1]) // 2
                uv = v[:, 6:8]
                if uv.min() < -0.49 or uv.max() > 1.49:
                    raise ValueError('Out-of-range clamped UV requires subdivision')
                v[:, 6:8] = (uv * size + size // 2) / (size * 2)
            geometry.append((group, tex, v, faces, cut))
        assert f.read() == b'END!'
    # Preserve source indices for connected surface analysis across strip boundaries.
    index = []
    base = 0
    for _, _, v, faces, _ in geometry:
        index.append(faces.astype('i4') + base)
        base += len(v)
    indices = np.concatenate(index)
    xyz = np.concatenate([g[2][:, :3] for g in geometry])[indices] / scale
    with tempfile.TemporaryDirectory(dir=STAGE) as tmp:
        path = Path(tmp) / 'surface.npz'
        np.savez(path, xyz=xyz, indices=indices)
        subprocess.run(
            [
                os.environ.get('BLENDER', 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'),
                '-b',
                '--factory-startup',
                '--python-exit-code',
                '1',
                '--python',
                Path(__file__).with_name('surfaces.py'),
                '--',
                path,
            ],
            check=True,
        )
        deltas = np.load(str(path) + '.offsets.npy')
    meta['layeredFaces'] = int(np.any(deltas, axis=1).sum())
    meta['removedSlivers'] = 0
    cursor = 0
    for part, (group, tex, v, faces, cut) in enumerate(geometry):
        for start in range(0, len(faces), 10000):
            tri = faces[start : start + 10000]
            delta = deltas[cursor : cursor + len(tri)]
            cursor += len(tri)
            corners = v[tri].copy()
            corners[:, :, :3] += delta[:, None, :] * scale
            edges = corners[:, :, :3] - np.roll(corners[:, :, :3], 1, axis=1)
            valid = np.min(np.linalg.norm(edges, axis=2), axis=1) > scale * 3e-6
            meta['removedSlivers'] += int((~valid).sum())
            if not valid.any():
                continue
            attrs, remap = np.unique(corners[valid].reshape(-1, 8), axis=0, return_inverse=True)
            idx = stripify(remap.reshape(-1, 3))
            label = f"Sky_{group}_{part:03d}_{start // 10000:02d}"
            strips.append((label, tex, attrs, idx, cut))
    assert cursor == len(deltas)
    return textures, strips, meta


def material_lines(meta, tex, effect, technique):
    # XP5 material descriptor. Keep the creator and full source digest in-band.
    return [
        'string description = "' + CREDIT + ' ' + meta['sha256'] + '"',
        'string shader = "' + effect.name + '"',
        'string technique = "' + technique + '"',
        'float LightDirX = [0.36]',
        'float LightDirY = [0.8]',
        'float LightDirZ = [0.48]',
        'float LightDirW = [0]',
        'float4 ShadowColor = [0.1, 0.12, 0.18, 1]',
        'texture ShadeTex = SkyShade',
        'float HighLight = [0]',
        'float ColorBlend = [10]',
        'float HighLightBlend = [0]',
        'float4 PenColor = [0, 0, 0, 1]',
        'float Ambient = [38]',
        'texture ColorTex = ' + tex,
        'float Thickness = [0]',
        'float ShadeBlend = [10]',
        'float HighLightPower = [8]',
    ]


def export(path, textures, strips, meta, effect_path=EFFECT, techniques=None):
    with path.open('wb') as f:
        put = f.write
        put(b'TSO1' + integer(1) + cstring('|W_Hips') + integer(1) + MATRIX)
        put(integer(len(textures) + 1))
        for name, pixels in [('SkyShade', shade(meta)), *textures.items()]:
            h, w, d = pixels.shape
            put(cstring(name) + cstring('"' + name + '.bmp"') + pack('<3i', w, h, d) + pixels.tobytes())
        effect = effect_lines(effect_path)
        put(integer(1) + cstring(effect_path.name) + integer(len(effect)) + b''.join(map(cstring, effect)))
        meta['effect'] = effect_path.name
        meta['effectSHA256'] = sha256('\n'.join(effect).encode('ascii')).hexdigest()
        put(integer(len(strips)))
        for name, tex, _, _, _ in strips:
            lines = material_lines(meta, tex, effect_path, (techniques or {}).get(name, 'ShadowOff_InkOff'))
            put(cstring(name) + cstring('cgfxShader') + integer(len(lines)) + b''.join(map(cstring, lines)))
        put(integer(len(strips)))
        for i, (name, _tex, v, idx, _cut) in enumerate(strips):
            put(cstring(name) + MATRIX + pack('<6i', 1, 1, i, 1, 0, len(idx)))
            rows = np.zeros(len(v), RECORD)
            rows['data'] = v
            rows['count'] = rows['weight'] = 1
            put(rows[idx].tobytes())


def verify(path, textures, strips, meta, effect_path=EFFECT, techniques=None):
    total = 0
    with path.open('rb') as f:
        assert f.read(4) == b'TSO1' and read(f, 'i') == (1,) and string(f) == '|W_Hips'
        assert read(f, 'i') == (1,) and f.read(64) == MATRIX
        assert read(f, 'i') == (len(textures) + 1,)
        for i in range(len(textures) + 1):
            key = string(f)
            assert string(f) == '"' + key + '.bmp"'
            w, h, d = read(f, '3i')
            assert d == 4 and all(0 < x <= 512 and not x & (x - 1) for x in (w, h))
            pixels = f.read(w * h * d)
            assert pixels == (textures[key].tobytes() if i else shade(meta).tobytes())
        assert read(f, 'i') == (1,) and string(f) == effect_path.name
        embedded = [string(f) for _ in range(read(f, 'i')[0])]
        assert embedded == effect_lines(effect_path)
        from verify_effect import compile_effect

        compile_effect('\n'.join(embedded).encode('ascii'))
        assert read(f, 'i') == (len(strips),)
        for name, tex, *_ in strips:
            assert string(f) == name and string(f) == 'cgfxShader'
            lines = [string(f) for _ in range(read(f, 'i')[0])]
            assert len(lines) == 18 and lines == material_lines(
                meta, tex, effect_path, (techniques or {}).get(name, 'ShadowOff_InkOff')
            )
            assert lines[1:3] == [
                'string shader = "' + effect_path.name + '"',
                'string technique = "' + (techniques or {}).get(name, 'ShadowOff_InkOff') + '"',
            ]
            assert CREDIT in lines[0] and meta['sha256'] in lines[0] and 'texture ColorTex = ' + tex in lines
        assert read(f, 'i') == (len(strips),)
        for i, (name, _tex, v, idx, _) in enumerate(strips):
            assert string(f) == name and f.read(64) == MATRIX
            assert read(f, '6i') == (1, 1, i, 1, 0, len(idx)) and len(idx) < 65536
            rows = np.frombuffer(f.read(len(idx) * 44), RECORD)
            assert (rows['count'] == 1).all() and (rows['weight'] == 1).all() and not rows['index'].any()
            assert np.array_equal(rows['data'], v[idx])
            p = rows['data'][:, :3]
            unique = (p[2:] != p[1:-1]).any(1) & (p[2:] != p[:-2]).any(1) & (p[1:-1] != p[:-2]).any(1)
            total += int(unique.sum())
        assert not f.read(1)
    return total


def blackout(textures, strips):
    # A palette or image can serve both the ring and the house. Give each
    # brightness its own texture ID so shared rope colours stay untouched.
    output = {}
    parts = []
    cache = {}
    for name, tex, vertices, indices, cut in strips:
        if name.startswith(('Sky_Ring_', 'Sky_Rope_')):
            output[tex] = textures[tex]
        else:
            gain = 0.08 if name.startswith('Sky_Crowd_') else 0.19
            if (tex, gain) not in cache:
                data = textures[tex].copy()
                data[:, :, :3] = np.rint(data[:, :, :3] * gain).astype('u1')
                key = 'S' + sha256(pack('<II', *data.shape[:2]) + data.tobytes()).hexdigest()[:12]
                output[key] = data
                cache[tex, gain] = key
            tex = cache[tex, gain]
        parts.append((name, tex, vertices, indices, cut))
    for prefix in ('Sky_Ring_', 'Sky_Rope_', 'Sky_Crowd_'):
        assert any(p[0].startswith(prefix) for p in parts)
    return output, parts


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '--grid-cover',
        action='store_true',
        help='Lift the entire set above the editor grid, including stairs',
    )
    parser.add_argument('--tall', action='store_true', help='Fit the top rope to 1.60 m above the canvas')
    parser.add_argument('--scale', type=float, default=10)
    parser.add_argument('maps', nargs='*')
    args = parser.parse_args()
    assert 0 < args.scale <= 100
    STAGE.mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True, parents=True)
    converter = runpy.run_path(str(GAME.parents[1] / 'Common/Tools/Unity/skymap.py'))
    for title in args.maps or FOCUS:
        variant = title
        dark = variant == 'ArenaNight'
        if dark:
            title = 'Arena'
        assert title in FOCUS
        info = converter['pack_map'](title, rigged=dark, split_arena=dark, output=STAGE)
        textures, strips, meta = batches(title, args.scale, args.tall)
        if args.tall and title != 'WeighIn':
            meta['ringTopMetres'] = 1.60
        if args.grid_cover:
            # Move final vertices together, after strip generation and seam correction.
            lift = MAP_LIFT[title] * args.scale
            for _, _, vertices, _, _ in strips:
                vertices[:, 1] += lift
            meta['mapLiftXP5'] = lift
        if dark:
            textures, strips = blackout(textures, strips)
            meta['lighting'] = 'Ring only'
        path = OUT / ('Skyline_' + variant + '.tso')
        export(path, textures, strips, meta)
        count = verify(path, textures, strips, meta)
        assert count + meta['removedSlivers'] == info['triangles']
        meta.update(
            scale=args.scale,
            focus=FOCUS[title],
            triangles=count,
            strips=len(strips),
            textures=len(textures) + 1,
            tsoSHA256=sha256(path.read_bytes()).hexdigest(),
        )
        path.with_suffix('.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf8')
        print('PASS', variant, count, len(strips), len(textures) + 1, path.stat().st_size, flush=True)
        del textures, strips


if __name__ == '__main__':
    main()
