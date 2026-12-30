"""Check the monitor mesh, DX9 effect and PMX binding as one set."""

import re
import runpy
import sys
from pathlib import Path

import numpy as np


def panels(text):
    assert text.startswith("xof 0303txt 0032")
    assert text.count('TextureFilename { "screen.bmp"; }') == 1
    lines = iter(text.splitlines()[3:])

    def read(count, triangles=False):
        assert next(lines) == str(count) + ';'
        result = []
        for i in range(count):
            row = next(lines)
            assert row.endswith(';;' if i == count - 1 else ';,')
            if triangles:
                assert row.startswith('3;')
                result.append(list(map(int, row[2:-2].split(','))))
            else:
                result.append(list(map(float, row[:-2].split(';'))))
        return np.array(result)

    xyz, faces = read(32), read(16, True)
    assert next(lines) == 'MeshNormals {'
    normals = read(32)
    assert np.array_equal(read(16, True), faces)
    assert next(lines) == '}' and next(lines) == 'MeshTextureCoords {'
    uv = read(32)
    for k in range(8):
        block = slice(k * 4, k * 4 + 4)
        quad = xyz[block]
        radial, height, width, sign = (39.1, 77.5, 73.2, 1) if k < 4 else (272.9, 114.2, 126, -1)
        centre = quad.mean(axis=0)
        assert np.isclose(centre[1], height)
        centre[1] = 0
        assert np.isclose(np.linalg.norm(centre), radial)
        assert np.allclose(normals[block], sign * centre / radial, atol=1e-6)
        assert np.isclose(np.linalg.norm(quad[1] - quad[0]), width)
        assert np.isclose(quad[0, 1] - quad[3, 1], width * 9 / 16)
        assert np.array_equal(uv[block], [[0, 0], [1, 0], [1, 1], [0, 1]])
        for a, b, c in faces[2 * k : 2 * k + 2]:
            cross = np.cross(xyz[b] - xyz[a], xyz[c] - xyz[a])
            assert np.dot(cross, normals[a]) > 0
    assert len(np.unique(xyz, axis=0)) == 32


def check_show(model, folder):
    panels((folder / 'SkylineScreens.x').read_text('ascii'))
    source = (folder / 'SkylineLights.fx').read_bytes()
    fx = source.decode('ascii')
    controls = re.findall(r'CONTROLOBJECT < string name="Skyline_Arena\.pmx"; string item="(\w+)";', fx)
    assert len(controls) == len(set(controls)) == 19
    names = ["Root"] + [b.name for b in model.bones[-6:]] + [m.name for m in model.morphs[:-1]]
    assert sorted(controls) == sorted(names)
    assert list(model.display_slots[1].references) == [(1, i) for i in range(13)]
    dim = model.morphs[-1]
    assert dim.name == 'RingOnly'
    targets = [i for i, m in enumerate(model.materials) if not m.name.startswith(('Ring_', 'Rope_'))]
    assert any(m.name.startswith('Ring_') for m in model.materials)
    assert any(m.name.startswith('Crowd_') for m in model.materials)
    assert [d.material_index for d in dim.data] == targets
    for d in dim.data:
        assert d.calc_mode == 0 and d.diffuse.a == 1 and d.texture_factor.a == 1
        value = 0.018 if model.materials[d.material_index].name.startswith('Crowd_') else 0.055
        for color in (d.diffuse, d.ambient, d.specular):
            assert np.allclose([color.r, color.g, color.b], value)
    print('Verified native RingOnly morph', len(targets), 'surfaces', flush=True)
    for m in model.morphs[:-1]:
        assert len(m.name.encode('ascii')) <= 15
        (offset,) = m.offsets
        d = offset.position_offset
        assert (d.x, d.y, d.z) == (0, 0, 0)
    for label in ('object', 'object_ss'):
        for flag in ('true', 'false'):
            assert f'MMDPass="{label}"; bool UseTexture={flag};' in fx
    if sys.platform == 'win32':
        verifier = Path(__file__).resolve().parents[3] / 'Common/Tools/compile_effect.py'
        runpy.run_path(str(verifier))['compile_effect'](source)
    assert [(b.name, b.parent_index) for b in model.bones[-2:]] == [('FeedCamera', 0), ('FeedAim', 0)]
    assert model.display_slots[-1].name == 'Broadcast'
    assert list(model.display_slots[-1].references) == [(0, 85), (0, 86)]
    panel = (folder / 'SkylineBroadcast.x').read_text('ascii')
    assert panel == (folder / 'SkylineScreens.x').read_text('ascii').replace(
        'TextureFilename { "screen.bmp"; }', ''
    )
    fx_panel = (folder / 'SkylineBroadcast.fx').read_bytes()
    fx_camera = (folder / 'SkylineFeed.fx').read_bytes()
    assert b'self=hide;SkylineBroadcast*.x=hide;SkylineScreens*.x=hide;*=SkylineFeed.fx;' in fx_panel
    assert b'OFFSCREENRENDERTARGET' in fx_panel and fx_camera.startswith(b'#define SKYLINE_FEED')
    assert b'item="FeedCamera"' in fx_camera and b'item="FeedAim"' in fx_camera
    if sys.platform == 'win32':
        for effect in (fx_panel, fx_camera):
            runpy.run_path(str(verifier))['compile_effect'](effect)
    print('Verified 8 screen panels, 4 lamp/aim bones, 12 sliders', flush=True)
