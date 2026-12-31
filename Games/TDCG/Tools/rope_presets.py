"""Build optional XP5 menu entries alongside the verified straight backgrounds."""

import argparse
import json
import runpy
import subprocess
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
from backgrounds import icon
from build import CREDIT, FOCUS, GAME, ROOT, STAGE, batches, export, verify
from grid_coverage import check_standing
from PIL import Image, ImageDraw, ImageFont
from tall_ring import SOURCE, TARGET

ropes = runpy.run_path(str(GAME.parents[1] / 'Common/Tools/rope_shapes.py'))
SIZES = ('Standard', 'Tall')
POSES = [(title, *p) for title in ('Arena', 'Training') for p in ropes['presets'](title) if p[1]]
assert len(POSES) == 17


def prepare(title, tall):
    pack = runpy.run_path(str(GAME.parents[1] / 'Common/Tools/Unity/skymap.py'))['pack_map']
    pack(title, True, output=STAGE)
    return batches(title, 10, tall)


def deform(strips, rings, side, pose, tall):
    levels = TARGET if tall else SOURCE
    result = []
    changed = set()
    axis = 0 if side % 2 == 0 else 2
    sign = (1, -1, -1, 1)[side]
    for name, tex, v, idx, cut in strips:
        if name.startswith('Sky_Rope_'):
            ring, direction, tier = name.split('_')[2:5]
            if ring in rings and int(direction) == side:
                tier = int(tier)
                before = v.copy()
                before[:, :3] /= 10
                after = ropes['bend'](before, ring, side, pose, (levels[0], levels[3]))
                assert np.isfinite(after).all() and np.array_equal(before[:, 6:], after[:, 6:])
                assert np.allclose(np.linalg.norm(after[:, 3:6], axis=1), 1, atol=1e-5)
                delta = after[:, :3] - before[:, :3]
                assert (sign * delta[:, axis]).min() >= -1e-6 and delta[:, 1].max() <= 1e-6
                assert (sign * delta[:, axis]).max() > 0.004
                if tier == 3:
                    assert abs((sign * delta[:, axis]).max() - (0.43 if pose == 'lean' else 0.11)) < 0.002
                    assert abs(delta[:, 1].min() + (0.045 if pose == 'lean' else 0.24)) < 0.002
                after[:, :3] *= 10
                along = before[:, 2 - axis] - (11.3 if ring == 'East' and axis == 2 else 0)
                ends = np.abs(along) > 2.9399
                if tier != 4:
                    assert ends.any()
                    after[ends] = v[ends]
                v = after
                changed.add((ring, tier))
        result.append((name, tex, v, idx, cut))
    assert changed == {(r, t) for r in rings for t in range(5)}
    return result


def badge(rings, side, pose):
    # Top view, with the affected edge highlighted. Codes remain legible at menu size.
    image = Image.new('RGB', (128, 128), '#101c30')
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype('arialbd.ttf', 31)
    label = 'BOTH' if len(rings) == 2 else rings[0].upper()
    draw.text((64, 16), label, font=font, anchor='mm', fill='white')
    draw.rectangle((28, 38, 100, 94), outline='#91a4bd', width=4)
    edge = [(100, 38, 100, 94), (28, 94, 100, 94), (28, 38, 28, 94), (28, 38, 100, 38)][side]
    color = '#ffac48' if pose == 'press' else '#36dbd1'
    draw.line(edge, fill=color, width=10)
    draw.text((64, 67), ('+X', '-Z', '-X', '+Z')[side], font=font, anchor='mm', fill='white')
    draw.text((64, 112), 'DOWN' if pose == 'press' else 'LEAN', font=font, anchor='mm', fill=color)
    buf = BytesIO()
    image.save(buf, format='PNG')
    buf.seek(0)
    return icon(buf)


def generate(packer, size, title, folder):
    tall = size == 'Tall'
    textures, strips, meta = prepare(title, tall)
    src = ROOT / 'Common/Models/GLB' / ('Skyline_' + title + '.glb')
    assert meta['project'] == CREDIT and meta['sha256'] == sha256(src.read_bytes()).hexdigest()

    def one(item):
        number, (scene, label, rings, side, pose) = item
        stem = f'Skyline_Pose{number:02d}'
        model = folder / (stem + '.tso')
        psd = folder / (stem + '.psd')
        tah = folder / (stem + '.tah')
        info = dict(
            meta,
            ropePose=label,
            ringTopMetres=1.60 if tall else 1.30,
            scale=10,
            focus=FOCUS[scene],
            menuSlot=f'N{870 + number}SKYR_Z00',
        )
        posed = deform(strips, rings, side, pose, tall)
        export(model, textures, posed, info)
        count = verify(model, textures, posed, info)
        assert count + meta['removedSlivers'] == {'Arena': 619598, 'Training': 289723}[scene]
        check_standing(scene, model, 10)
        info.update(triangles=count, tsoSHA256=sha256(model.read_bytes()).hexdigest())
        psd.write_bytes(badge(rings, side, pose))
        tah.unlink(missing_ok=True)
        subprocess.run([packer, model, tah, psd], check=True)
        info['tahSHA256'] = sha256(tah.read_bytes()).hexdigest()
        model.with_suffix('.json').write_text(json.dumps(info, indent=2), 'utf8')
        model.unlink()

    jobs = [p for p in enumerate(POSES, 1) if p[1][0] == title]
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(one, jobs))


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    ap = argparse.ArgumentParser()
    ap.add_argument('packer', type=Path)
    args = ap.parse_args()
    for size in SIZES:
        folder = STAGE / ('Presets' + size)
        folder.mkdir(exist_ok=True, parents=True)
        for title in ('Training', 'Arena'):
            generate(args.packer.resolve(), size, title, folder)


if __name__ == '__main__':
    main()
