"""Build Housing sets from the repository GLBs."""

import json
import runpy
import shutil
import struct
import subprocess
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import show
from native import mdl, mtrl, tex
from PIL import Image
from ropes import oriented, posed, presets

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME.parents[1]
OUT = GAME / 'Builds'
placement = runpy.run_path(str(ROOT / 'Common/Tools/photo_placement.py'))
HOUSING = {
    'Arena': ('0756', 'Level Checker Replica'),
    'Training': ('0758', 'Fat Cat Bank'),
    'WeighIn': ('0759', 'Tree Slice Tower'),
}
HOUSING_VERSION = '0.3.3'


def encode(data):
    return json.dumps(data, ensure_ascii=False, indent=2).encode()


def solid(rgb):
    return np.full((4, 4, 4), (*rgb, 255), dtype='u1')


def checked_model(parts, materials):
    model = mdl(parts, materials)
    # Re-read each mesh from the final buffers before creating the package.
    vo, io = struct.unpack_from('<I8xI', model, 16)
    at = 68 + 136 * len(parts)
    at += 8 + struct.unpack_from('<I', model, at + 4)[0] + 56 + 180
    for i, (v, faces, mat, colors) in enumerate(parts):
        nv, ni, mid, first, start = struct.unpack_from('<H2xIH6xII', model, at + i * 36)
        assert (nv, ni, mid) == (len(v), faces.size, mat)
        rows = np.frombuffer(model, 'u1', nv * 40, vo + start).reshape(nv, 40)
        assert np.array_equal(rows[:, :24].view('<f4'), v[:, :6])
        assert np.array_equal(rows[:, 28:32], colors)
        assert np.array_equal(rows[:, 32:36].view('<f2'), v[:, 6:].astype('<f2'))
        assert np.array_equal(np.frombuffer(model, '<u2', ni, io + first * 2), faces.ravel())
    return model


def housing_contact(archive, target, prefix, parts, materials, meta, mapping):
    from segments import cylinder, remove_ropes

    # Same game paths as the static pose except for a distinct stage signature
    # and private segment assets that exist only while this option is active.
    shape = remove_ropes(parts, meta['ropeSpans'], None)
    names = materials.copy()
    names[0] = prefix + '/material/skyline_auto.mtrl'
    stage = 'poses/auto/' + target.rsplit('/', 1)[1]
    archive.writestr(stage, checked_model(shape, names))
    paths = {target: stage, names[0]: mapping[materials[0]]}
    for color, rgb in [(263, (224, 227, 229)), (264, (25, 58, 158)), (265, (180, 23, 30))]:
        stem = f'skyrod{color}'
        mat = f'{prefix}/material/{stem}.mtrl'
        model = f'{prefix}/bgparts/{stem}.mdl'
        textures = []
        for suffix, value in [('d', rgb), ('n', (128, 128, 255)), ('s', (42, 42, 42))]:
            path = f'{prefix}/texture/{stem}_{suffix}.tex'
            textures.append(path)
            paths[path] = 'auto/' + Path(path).name
            archive.writestr(paths[path], tex(solid(value)))
        paths[mat] = f'auto/{stem}.mtrl'
        paths[model] = f'auto/{stem}.mdl'
        archive.writestr(paths[mat], mtrl(textures, False, True))
        archive.writestr(paths[model], checked_model([cylinder()], [mat]))
    meta['autoContact'] = dict(meshes=len(shape), triangles=sum(len(f) for _, f, _, _ in shape))
    return dict(Name='Auto contact', Description='GPose with Skyline Boards 1.2 and Brio. Reload the furnishing.',
                Files=paths, FileSwaps={}, Manipulations=[])


def build(title, folder, info, *, probe=False):
    focus = placement['FOCUS'][title]
    if probe and title != 'Arena':
        raise ValueError('Probe requires housing Arena')
    furnishing, prop = HOUSING[title]
    prefix = f'bgcommon/hou/indoor/general/{furnishing}'
    files, textures, materials, parts = {}, {}, [], []

    def texture(image):
        raw = tex(image)
        digest = sha256(raw).hexdigest()[:16]
        if digest not in textures:
            path = f'{prefix}/texture/sky_{digest}.tex'
            files[path] = raw
            textures[digest] = path
        return textures[digest]

    spans = {}
    repaired = 0
    # Penumbra's importer takes at most ten materials. Keep one shared
    # swatch sheet, plus one material per original image, tinting per vertex.
    side_len = 32 if title == 'Arena' else 16
    palette = np.full((side_len, side_len, 4), 255, 'u1')
    swatches = {}
    arena = title == 'Arena'
    compact = arena and  not probe
    if compact:
        import venue
    blackout = {}
    dark_palette = palette.copy()

    def factor(group):
        if not arena or group == 'Ring' or group.startswith('Rope_'):
            return 1.0
        return 0.018 if group == 'Crowd' else 0.055

    for_map = {}
    with (folder / (title + '.skymap')).open('rb') as f:

        def read(fmt):
            return struct.unpack('<' + fmt, f.read(struct.calcsize('<' + fmt)))

        def block():
            return f.read(read('I')[0])

        assert f.read(8) == b'SKYKK002'
        meta = json.loads(block())
        assert meta['project'] == 'potion-boxing/BoxingArenaModels'
        assert meta['sha256'] == info['sourceSHA256']
        images = [(read('?')[0], block()) for _ in range(read('I')[0])]
        if compact:
            layout, sheet = venue.atlas(images)
        else:
            layout = show.atlas(images) if arena else {}
        ink = None
        pending = []
        for _ in range(read('I')[0]):
            group = block().decode()
            image, clamp, cut, *params = read('i??8f')
            tint = np.array(params[:3])
            if image < 0:
                w, h = read('ii')
                old = np.frombuffer(f.read(w * h * 4), 'u1').reshape(-1, 4)
                table = []
                for rgba in old:
                    # A colour used by both canvas and seats needs two UV slots.
                    ratio = factor(group)
                    slot = swatches.setdefault((ratio, bytes(rgba)), len(swatches))
                    if slot >= side_len**2:
                        raise ValueError('Expand the swatch sheet before exporting this scene')
                    palette[slot // side_len, slot % side_len] = rgba
                    dark_palette[slot // side_len, slot % side_len] = rgba
                    dark_palette[slot // side_len, slot % side_len, :3] = np.rint(rgba[:3] * ratio)
                    table.append(((slot % side_len + 0.5) / side_len, (slot // side_len + 0.5) / side_len))
            key = image, cut, clamp

            nv, ni = read('II')
            v = np.frombuffer(f.read(nv * 32), '<f4').reshape(nv, 8).copy()
            faces = np.frombuffer(f.read(ni * 2), '<u2').reshape(-1, 3)[:, ::-1]
            assert np.isfinite(v).all() and faces.max() < nv
            v[:, :3] = placement['place'](title, v[:, :3])
            v[:, [2, 5]] *= -1
            if image >= 0:
                v[:, 7] = 1 - v[:, 7]
                if compact and image in layout:
                    if image == 0 and group == 'Ring' and v[:, 6].max() < 2 / 3:
                        assert ink is None
                        ink = v
                        continue
                    if image == 0:
                        # The original tint is baked into the atlas for both ink batches.
                        tint = np.ones(3)
                    venue.map_uv(v[:, 6:], image, layout)
                    key = (0, True, True)
                elif image in layout:
                    assert not cut and v[:, 6:].min() >= -0.001 and v[:, 6:].max() <= 1.001, (
                        image,
                        cut,
                        v[:, 6:].min(),
                        v[:, 6:].max(),
                    )
                    v[:, 6:] = (v[:, 6:] * layout[image] + show.TILES[image]) / show.SIZE
                    key = (3, False, True)
            else:
                index = (v[:, 7] * h).astype(int) * w + (v[:, 6] * w).astype(int)
                v[:, 6:] = np.asarray(table)[index]
                slot = (v[:, 7] * side_len).astype(int) * side_len + (v[:, 6] * side_len).astype(int)
                assert np.array_equal(palette.reshape(-1, 4)[slot], old[index])
            if compact and image < 0:
                v, faces = venue.scenery(v, faces, group)
            v, faces, changed = oriented(v, faces)
            repaired += changed
            for_map.setdefault(key, set()).add(tuple(tint))
            pending.append((v, faces, key, tint, group))
        assert f.read() == b'END!'
    if compact:
        assert ink is not None
        # Append to the solid-colour batches so rope ranges retain their offsets.
        slot = len(swatches)
        assert slot < side_len**2
        y, x = divmod(slot, side_len)
        palette[y, x] = dark_palette[y, x] = [16, 34, 57, 255]
        uv = ((x + .5) / side_len, (y + .5) / side_len)
        letters, strokes = venue.canvas_ink(ink, images[0][1], uv)
        solid_key = next(key for key in for_map if key[0] < 0)
        pending.append((letters, strokes, solid_key, np.ones(3), 'Ring'))
        meta['canvasStrokes'] = len(strokes) // 2
    triangles = sum(len(f) for _, f, _, _, _ in pending)
    if compact:
        meta['originalTriangles'] = info['triangles']
        assert 0 < triangles < info['triangles']
    else:
        assert triangles == info['triangles']
    if len(for_map) > 10:
        raise ValueError('Penumbra material limit exceeded')
    diffuse = set()
    for (image, cut, clamp), tints in for_map.items():
        normal = solid((128, 128, 255))
        if image < 0:
            pixels = palette.repeat(8, 0).repeat(8, 1)
        elif compact and image == 0:
            pixels = sheet
        else:
            bump, data = images[image]
            pixels = np.array(Image.open(BytesIO(data)).convert('RGBA'))
            if bump:
                normal = pixels
                pixels = solid((255, 255, 255))
            if len(tints) == 1:
                pixels[:, :, :3] = np.rint(pixels[:, :, :3] * next(iter(tints))).clip(0, 255)
            if not cut:
                pixels[:, :, 3] = 255
        paths = (texture(pixels), texture(normal), texture(solid((30, 30, 30))))
        diffuse.add(paths[0])
        if arena:
            if image < 0:
                blackout[paths[0]] = tex(dark_palette.repeat(8, 0).repeat(8, 1))
            elif compact and image == 0:
                blackout[paths[0]] = tex(venue.blackout(sheet))
            else:
                # Never dim shared ring ink or PVC. Refuse ambiguous new source images.
                ratios = {factor(g) for _, _, k, _, g in pending if k == (image, cut, clamp)}
                assert len(ratios) == 1, (image, ratios)
                ratio = ratios.pop()
                if ratio < 1:
                    shadow = pixels.copy()
                    shadow[:, :, :3] = np.rint(shadow[:, :, :3] * ratio)
                    blackout[paths[0]] = tex(shadow)
        name = f'{prefix}/material/skyline_{len(materials):02d}.mtrl'
        key = name
        files[key] = mtrl(paths, cut, clamp)
        mid = len(materials)
        materials.append(name)
        for v, faces, key, tint, group in pending:
            if key != (image, cut, clamp):
                continue
            colors = np.full((len(v), 4), 255, 'u1')
            if len(tints) > 1:
                colors[:, :3] = np.rint(tint * 255).clip(0, 255)
            count = len(v)
            if parts and parts[-1][2] == mid and len(parts[-1][0]) + len(v) <= 65535:
                prev, indices, _, shades = parts.pop()
                faces = np.vstack((indices, faces + len(prev)))
                v = np.vstack((prev, v))
                colors = np.vstack((shades, colors))
            if group.startswith('Rope_'):
                _, ring, side, tier = group.split('_')
                key = ring, int(side), int(tier)
                spans.setdefault(key, []).append((len(parts), len(v) - count, len(v)))
            parts.append((v, faces, mid, colors))
    assert len(spans) == {'Arena': 20, 'Training': 40, 'WeighIn': 0}[title]
    print(title, 'repaired', repaired, 'sections', len(spans), flush=True)
    meta['ropeSpans'] = [[*key, list(map(list, ranges))] for key, ranges in spans.items()]
    meta['diffusePaths'] = sorted(diffuse)
    meta['normalRepairs'] = repaired
    meta['ropeOptions'] = [name for name, *_ in presets(title)] if spans else []
    meta.update(
        prop=prop,
        focus=list(focus),
        triangles=triangles,
        meshes=len(parts),
        materials=len(materials),
        textures=len(textures),
    )
    target = f'{prefix}/bgparts/fun_b0_m{furnishing}.mdl'
    meta['housingModel'] = target
    if probe:
        meta.update(ropeOptions=[], ropeSpans=[])
        spans.clear()
        blackout.clear()
    elif title == 'Arena':
        # Render the unposed, unlit set before the screen overlays are added.
        with ZipFile(folder / 'seed.pmp', 'w') as seed:
            seed.writestr('default_mod.json', encode({'Files': {k: k for k in [*files, target]}}))
            seed.writestr('SkylineSource.json', encode(dict(meta, ropeOptions=[])))
            for k, v in files.items():
                seed.writestr(k, v)
            seed.writestr(target, checked_model(parts, materials))
        blender = shutil.which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'
        subprocess.run(
            [
                blender,
                '-b',
                '--factory-startup',
                '--python-exit-code',
                '1',
                '--python',
                str(GAME / 'Tools/preview.py'),
                '--',
                str(folder),
            ],
            check=True,
        )
        for label, mesh in [('lighting', show.fixtures()), ('screens', show.panels())]:
            paths = (
                f'{prefix}/texture/{label}.tex',
                texture(solid((128, 128, 255))),
                texture(solid((0, 0, 0))),
            )
            name = f'{prefix}/material/skyline_{label}.mtrl'
            key = name
            files[key] = mtrl(paths, True, True)
            parts.append(mesh.part(len(materials)))
            materials.append(name)
        if compact:
            meta["fixtureLights"] = True
            venue.prioritize(parts, spans, materials)
            meta['ropeSpans'] = [[*k, list(map(list, ranges))] for k, ranges in spans.items()]
            print('Arena compact', [(len(v), len(f), mid) for v, f, mid, _ in parts], flush=True)
        assert len(materials) <= 10
        meta.update(
            sourceTriangles=triangles,
            triangles=sum(len(p[1]) for p in parts),
            meshes=len(parts),
            materials=len(materials),
            textures=len(textures) + 2,
        )
    if not spans:
        files[target] = checked_model(parts, materials)
    # Split default_mod.json and group_*.json require Penumbra schema 3.
    # Schema 4 reads DefaultData and Groups inside meta.json instead.
    direct = {
        'FileVersion': 3,
        'Author': 'potion-boxing',
        'Website': 'https://github.com/potion-boxing/BoxingArenaModels',
    }
    if probe:
        label = 'Housing-0756-Test'
        direct.update(
            Name='Skyline Boxing - Housing Test 0756',
            Description='Static Arena replaces Level Checker Replica. Disable other mods for this furnishing.',
            Version='0.1.0',
            ModTags=['Housing'],
        )
    else:
        label = 'Housing-' + title
        direct.update(
            Name='Skyline Boxing - Housing ' + title,
            Description=f'Replaces {prop} ({furnishing}). Disable other replacements for this furnishing.',
            Version=HOUSING_VERSION,
            ModTags=['Housing'],
        )
    mapping = {p: 'files/' + p.rsplit('/', 1)[1] for p in files}
    assert len(set(mapping.values())) == len(files)
    default = {
        'Name': 'Default',
        'Files': {k: v for k, v in mapping.items() if k not in blackout},
        'FileSwaps': {},
        'Manipulations': [],
    }
    package = folder / f'SkylineBoxing-FFXIV-{label}.pmp'
    with ZipFile(package, 'w', ZIP_DEFLATED) as z:
        for key, data in files.items():
            z.writestr(mapping[key], data)
        if spans:
            options = []
            for name, rings, side, pose in presets(title):
                path = f'poses/{len(options):02d}/' + target.split('/')[-1]
                shape = posed(parts, spans, rings, side, pose)
                z.writestr(path, checked_model(shape, materials))
                options.append(
                    {
                        'Name': name,
                        'Description': '',
                        'Files': {target: path},
                        'FileSwaps': {},
                        'Manipulations': [],
                    }
                )
                print(title, name, flush=True)
            options.append(housing_contact(z, target, prefix, parts, materials, meta, mapping))
            group = {
                'Name': 'Rope pose',
                'Type': 'Single',
                'DefaultSettings': 0,
                'Priority': 0,
                'Description': 'Reload the furnishing after changing.',
                'Options': options,
            }
            z.writestr('group_001_rope_pose.json', encode(group))
        if title == 'Arena' and not probe:

            def select(index, label, choices):
                options = []
                key = f'{prefix}/texture/{label}.tex'
                for name, pixels in choices:
                    path = f'{label}/{len(options)}.tex'
                    z.writestr(path, tex(pixels))
                    options.append(
                        {
                            'Name': name,
                            'Description': '',
                            'Files': {key: path},
                            'FileSwaps': {},
                            'Manipulations': [],
                        }
                    )
                group = {
                    'Name': label.title(),
                    'Type': 'Single',
                    'DefaultSettings': 1 if label == 'screens' else 0,
                    'Priority': 0,
                    'Description': 'Static effects. Reload the furnishing.',
                    'Options': options,
                }
                z.writestr(f'group_{index:03d}_{label}.json', encode(group))

            select(2, 'lighting', show.fixture_colors())

            def screens():
                yield 'Off', np.zeros((432, 768, 4), 'u1')
                for name in ('Ringside', 'Overhead', 'Custom'):
                    path = folder / (('Ringside' if name == 'Custom' else name) + '.png')
                    yield name, np.array(Image.open(path).convert('RGBA'))

            select(3, 'screens', screens())
            # Both settings own identical TEX paths, disjoint from all other groups.
            bindings = [{key: mapping[key] for key in blackout}, {}]
            for key, raw in blackout.items():
                path = 'blackout/' + key.rsplit('/', 1)[1]
                z.writestr(path, raw)
                bindings[1][key] = path
            options = [
                {'Name': name, 'Description': '', 'Files': b, 'FileSwaps': {}, 'Manipulations': []}
                for name, b in zip(('Off', 'On'), bindings)
            ]
            group = {
                'Name': 'Ring only',
                'Type': 'Single',
                'DefaultSettings': 0,
                'Priority': 0,
                'Description': 'Darken the crowd and venue. Reload the furnishing.',
                'Options': options,
            }
            z.writestr('group_004_ring_only.json', encode(group))
        z.writestr('meta.json', encode(direct))
        z.writestr('default_mod.json', encode(default))
        z.writestr('SkylineSource.json', encode(meta))
        z.write(ROOT / 'LICENSE', 'LICENSE.txt')
    with ZipFile(package) as z:
        assert z.testzip() is None
        assert json.loads(z.read('SkylineSource.json')) == meta
        for key, data in files.items():
            assert z.read(mapping[key]) == data
    print('PASS', title, len(parts), len(materials), len(textures), package.stat().st_size, flush=True)
    return package
