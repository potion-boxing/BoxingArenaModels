"""Generate dedicated XP5 maps. The add-on never changes ordinary background shaders."""

import argparse
import json
import runpy
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools'))
from backgrounds import icon
from build import EFFECT, FOCUS, GAME, ROOT, STAGE, batches, blackout, export, np, verify
from grid_coverage import check_standing
from tall_ring import SOURCE, TARGET, check_hardware

HERE = Path(__file__).resolve().parent


def shader(title, tall):
    code = title[0] + ('H' if tall else 'S')
    levels = TARGET if tall else SOURCE
    fx = EFFECT.read_text('ascii')
    body = (HERE / 'Contact.hlsl').read_text('ascii').replace('CODE', code)
    body = body.replace('BOTTOM', str(10 * levels[0])).replace('GAP', str(10 * (levels[1] - levels[0])))
    move = '' if title == 'WeighIn' else 'p = contact(p,uv);'
    return (
        fx.replace('WorldViewProjection;', 'WorldViewProjection : register(c0);')
        .replace('struct Surface', body + '\nstruct Surface')
        .replace(
            '    Surface o;',
            '    Surface o;\n    '
            + move
            + f'''
    o.xyz = p;
    o.show = SkylineStudio{code};
    o.pool = SkylinePool;
    o.house = SkylineHouse;
    p *= 1.0 + o.show.x;''',
        )
        .replace(
            'float light : TEXCOORD1;',
            'float light : TEXCOORD1; float3 xyz : TEXCOORD2; float4 show : TEXCOORD3; float4 pool : TEXCOORD4; float4 house : TEXCOORD5;',
        )
        .replace('paint.rgb *', 'lighting(i.xyz,i.show,i.pool,i.house) * paint.rgb *')
        .replace('vs_2_0', 'vs_3_0')
        .replace('ps_2_0', 'ps_3_0')
    )


def prepare(title, tall, night):
    pack = runpy.run_path(str(GAME.parents[1] / 'Common/Tools/Unity/skymap.py'))['pack_map']
    pack(title, True, split_arena=night, output=STAGE)
    return batches(title, 10, tall)


def generate(folder, packer, title, tall, preview):
    variant = title
    night = variant == 'ArenaNight'
    if night:
        title = 'Arena'
    textures, strips, meta = prepare(title, tall, night)
    if night:
        textures, strips = blackout(textures, strips)
        meta['lighting'] = 'Ring only'
    assert (
        meta['sha256'] == sha256((ROOT / f'Common/Models/GLB/Skyline_{title}.glb').read_bytes()).hexdigest()
    )
    found = set()
    for name, _, v, _, _ in strips:
        assert v[:, 6].max() < 30
        if name.startswith('Sky_Rope_'):
            ring, side, tier = name.split('_')[2:5]
            section = int(side) + (4 if ring == 'East' else 0)
            found.add((section, int(tier)))
            # Integer UV offsets identify rope strips without moving the rest of the scene.
            original = v[:, 6].copy()
            v[:, 6] += 48 + section * 32
            assert np.all(np.floor((v[:, 6] - 32) / 32) == section)
            assert np.max(abs(v[:, 6] - 48 - section * 32 - original)) < 0.00002
    assert found == {
        (s, t) for s in range(4 if title == 'Arena' else 8 if title == 'Training' else 0) for t in range(5)
    }
    effect = folder / ('SkylineLive' + variant + '.cgfx')
    effect.write_text(shader(title, tall), 'ascii')
    path = folder / f'Skyline_{variant}.tso'
    export(path, textures, strips, meta, effect)
    count = verify(path, textures, strips, meta, effect)
    assert count + meta['removedSlivers'] == {'Arena': 619598, 'Training': 289723, 'WeighIn': 34616}[title]
    check_standing(title, path, 10)
    if title != "WeighIn":
        check_hardware(title, path, 10, tall)
    tah = folder / f'SkylineBoxing_{variant}.tah'
    psd = path.with_suffix('.psd')
    psd.write_bytes(icon(preview / (variant + '.png')))
    tah.unlink(missing_ok=True)
    subprocess.run([packer.resolve(), path, tah, psd], check=True)
    meta.update(
        scale=10,
        focus=FOCUS[title],
        ringTopMetres=1.6 if tall else 1.3,
        runtime='SkylineContact',
        triangles=count,
        tsoSHA256=sha256(path.read_bytes()).hexdigest(),
        tahSHA256=sha256(tah.read_bytes()).hexdigest(),
    )
    path.with_suffix('.json').write_text(json.dumps(meta, indent=2), 'utf8')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p = argparse.ArgumentParser()
    p.add_argument('packer', type=Path)
    p.add_argument('preview', type=Path)
    args = p.parse_args()
    for size in ('Standard', 'Tall'):
        folder = STAGE / ('Contact' + size)
        folder.mkdir(parents=True, exist_ok=True)
        for scene in ('Arena', 'ArenaNight', 'Training', 'WeighIn'):
            generate(folder, args.packer, scene, size == 'Tall' and scene != 'WeighIn', args.preview)
        assert (folder / 'SkylineLiveArena.cgfx').read_bytes() == (
            folder / 'SkylineLiveArenaNight.cgfx'
        ).read_bytes()
