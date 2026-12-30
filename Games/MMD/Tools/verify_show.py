"""Check the monitor mesh, DX9 effect and PMX binding as one set."""
from pathlib import Path
import re
import runpy
import sys
import numpy as np


def panels(text):
    assert text.startswith("xof 0303txt 0032")
    assert text.count('TextureFilename { "screen.bmp"; }') == 1
    lines = iter(text.splitlines()[3:])

    def read(count,triangles=False):
        assert next(lines) == str(count)+';'
        result = []
        for i in range(count):
            row = next(lines)
            assert row.endswith(';;' if i==count-1 else ';,')
            if triangles:
                assert row.startswith('3;')
                result.append(list(map(int,row[2:-2].split(','))))
            else:
                result.append(list(map(float,row[:-2].split(';'))))
        return np.array(result)

    xyz, faces = read(32), read(16,True)
    assert next(lines)=='MeshNormals {'
    normals = read(32)
    assert np.array_equal(read(16,True),faces)
    assert next(lines)=='}' and next(lines)=='MeshTextureCoords {'
    uv = read(32)
    for k in range(8):
        block = slice(k*4,k*4+4)
        quad = xyz[block]
        radial, height, width, sign = (39.1,77.5,73.2,1) if k<4 else (272.9,114.2,126,-1)
        centre = quad.mean(axis=0)
        assert np.isclose(centre[1],height)
        centre[1] = 0
        assert np.isclose(np.linalg.norm(centre),radial)
        assert np.allclose(normals[block],sign*centre/radial,atol=1e-6)
        assert np.isclose(np.linalg.norm(quad[1]-quad[0]),width)
        assert np.isclose(quad[0,1]-quad[3,1],width*9/16)
        assert np.array_equal(uv[block],[[0,0],[1,0],[1,1],[0,1]])
        for a,b,c in faces[2*k:2*k+2]:
            cross = np.cross(xyz[b]-xyz[a],xyz[c]-xyz[a])
            assert np.dot(cross,normals[a])>0
    assert len(np.unique(xyz,axis=0))==32


def check_show(model,folder):
    panels((folder/'SkylineScreens.x').read_text('ascii'))
    source = (folder/'SkylineLights.fx').read_bytes()
    fx = source.decode('ascii')
    controls = re.findall(r'CONTROLOBJECT < string name="Skyline_Arena\.pmx"; string item="(\w+)";',fx)
    assert len(controls)==len(set(controls))==17
    names = ["Root"]+[b.name for b in model.bones[-4:]]+[m.name for m in model.morphs]
    assert sorted(controls)==sorted(names)
    assert list(model.display_slots[1].references)==[(1,i) for i in range(12)]
    for m in model.morphs:
        assert len(m.name.encode('ascii'))<=15
        offset, = m.offsets
        d = offset.position_offset
        assert (d.x,d.y,d.z)==(0,0,0)
    for label in ('object','object_ss'):
        for flag in ('true','false'):
            assert f'MMDPass="{label}"; bool UseTexture={flag};' in fx
    if sys.platform=='win32':
        verifier = Path(__file__).resolve().parents[2]/'TDCG/Tools/verify_effect.py'
        runpy.run_path(str(verifier))['compile_effect'](source)
    print('Verified 8 screen panels, 4 lamp/aim bones, 12 sliders',flush=True)
