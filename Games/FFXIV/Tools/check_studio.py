"""Exercise the editor against the delivered PMP files with a hidden Tk window."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from tkinter import Tk
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
from check_presets import model
from studio import POSE, RINGS, SIDES, Studio, contact, decode

OUT = Path(__file__).resolve().parents[1] / 'Builds'


def check(app, src, temp):
    with patch('tkinter.filedialog.askopenfilename', return_value=str(src)):
        app.open()
    body = app.state['body']
    app.look.set('Training')
    app.update(None)
    for ring in RINGS[body]:
        app.ring.set(ring)
        for side in SIDES:
            app.side.set(side)
            app.start(SimpleNamespace(x=340, y=90))
            app.move(SimpleNamespace(x=465, y=40))
            app.finish(None)
            assert app.rows()[3] == [0, 0.48, 0.13]
            app.undo()
            assert app.rows()[3] == [0, 0, 0]
            app.free.set(True)
            app.start(SimpleNamespace(x=340, y=90))
            app.move(SimpleNamespace(x=465, y=40))
            app.finish(None)
            assert app.rows()[3] == [0, 1, 0.4]
            app.free.set(False)
    if body == 269:
        app.state['aim'] = [-0.7, 0.6]
    dest = temp / src.name
    with patch('tkinter.filedialog.asksaveasfilename', return_value=str(dest)):
        app.write()
    with ZipFile(src) as base, ZipFile(dest) as z:
        meta = json.loads(z.read('SkylineSource.json'))
        assert meta['studio'] == app.state and meta['sha256'] == app.meta['sha256']
        assert base.read('LICENSE.txt') == z.read('LICENSE.txt')
        keys = ['files/' + Path(k).name for k in meta['diffusePaths']]
        assert any(base.read(k) != z.read(k) for k in keys)
        if body != 267:
            g = json.loads(z.read(POSE))
            assert g['Options'][g['DefaultSettings']]['Name'] == 'Studio'
            model(z.read(next(iter(g['Options'][-1]['Files'].values()))))
            original, custom = [
                decode(z.read(next(iter(opt['Files'].values()))))[0]
                for opt in (g['Options'][0], g['Options'][-1])
            ]
            for ring, side, tier, ranges in meta['ropeSpans']:
                for i, a, b in ranges:
                    v = original[i][0][a:b]
                    w = custom[i][0][a:b]
                    delta = w[:, :3] - v[:, :3]
                    axis = 2 * (side % 2)
                    along = v[:, 2 - axis] - (11.3 if ring == 'East' and axis == 2 else 0)
                    assert np.allclose(np.linalg.norm(w[:, 3:6], axis=1), 1, atol=0.002)
                    if tier < 3:
                        assert not np.any(delta)
                    else:
                        assert np.max(abs(delta[:, axis])) > 0.2
                        assert np.allclose(delta[abs(along) > 2.93999], 0, atol=1e-5)
            if body == 269:
                assert not np.array_equal(original[-2][0], custom[-2][0])
                assert np.array_equal(original[-1][0], custom[-1][0])
        print('PASS', src.name, len(meta['ropeSpans']), 'spans')


if __name__ == '__main__':
    assert contact(0.4, 0.1, 0.05, 0.18)[0][1] > 0.14
    assert not any(row[1] for row in contact(1, 0, 1, 0.1))
    root = Tk()
    root.withdraw()
    app = Studio(root)
    with TemporaryDirectory() as tmp:
        for name in ('Arena', 'Training', 'WeighIn'):
            check(app, OUT / f'SkylineBoxing-FFXIV-{name}.pmp', Path(tmp))
    root.destroy()
