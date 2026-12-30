"""Separate XP5 model size, normal rendering and a screen-space draw call.
Run after the standard build. Does not replace any release output.
"""

import argparse
import json
import runpy
import subprocess
import tempfile
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import build
import numpy as np
from backgrounds import icon

BAND = """// potion-boxing/BoxingArenaModels
float4 BandVS(float3 p : POSITION) : POSITION {
    return float4(p.x/60.0, (p.y-8.0)/360.0+0.52, 0.5, 1.0);
}
float4 BandPS() : COLOR {
    return float4(1.0,0.0,0.8,1.0);
}
technique ShadowOff_InkOff {
    pass Main {
        ZEnable = false;
        ZWriteEnable = false;
        CullMode = None;
        AlphaBlendEnable = false;
        VertexShader = compile vs_2_0 BandVS();
        PixelShader = compile ps_2_0 BandPS();
    }
}
"""

GUIDE = """# XP5 rendering check

Close XP5. Move the earlier SkylineBoxing files and SkylineDiagnostic_Snow.tah
out of arcs. Leave base.tah and the original game archives in place.
Copy the three included TAH files into arcs and restart XP5. These reuse
the three Skyline menu slots. Do not mix them with the release files.

Select an ordinary working background before each check. Hide the menu
after selecting each icon and send one screenshot per icon.

| Icon | Expected result |
|---|---|
| Arena (ring) | Ring and stairs only, no audience |
| Training (two rings) | Solid cyan room |
| Weigh-In (photo wall) | A pink horizontal bar on the screen |

The two colour tests deliberately contain no arena. Remove the three
SkylineCheck files when finished and restart XP5.
"""


def room():
    # Six inward-facing walls with no camera-facing assumption.
    vertices, faces = [], []
    for axis in range(3):
        for side in (-1, 1):
            k = len(vertices)
            n = np.zeros(3)
            n[axis] = -side
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.roll([side, u, v], axis) * 60 + [0, 8, 0]
                vertices.append([*p, *n, (u + 1) / 2, (v + 1) / 2])
            for tri in ((0, 1, 2), (0, 2, 3)):
                faces.append([k + i for i in (tri if side < 0 else tri[::-1])])
    pixels = np.full((8, 8, 4), (0, 245, 255, 255), 'u1')
    strips = [('Room', 'Cyan', np.array(vertices, '<f4'), build.stripify(np.array(faces)), False)]
    return {'Cyan': pixels}, strips


def ring(folder):
    # Split the ring and ropes before batching, preserving the checked scene reader.
    reader = runpy.run_path(str(build.GAME.parents[1] / 'Common/Tools/Unity/skymap.py'))['pack_map']
    reader('Arena', True, True, output=folder)
    original = build.STAGE
    try:
        build.STAGE = folder
        textures, strips, meta = build.batches('Arena', 10)
    finally:
        build.STAGE = original
    strips = [s for s in strips if s[0].startswith(('Sky_Ring_', 'Sky_Rope_Main_'))]
    assert all(any(s[0].startswith(prefix) for s in strips) for prefix in ('Sky_Ring_', 'Sky_Rope_Main_'))
    return {s[1]: textures[s[1]] for s in strips}, strips, meta


def main(packer):
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    out = build.OUT.parent
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        band = folder / 'SkyBand.cgfx'
        band.write_text(BAND, encoding='ascii')
        bundle = folder / 'SkylineBoxing-XP5-RenderCheck.zip'
        with ZipFile(bundle, 'w', ZIP_DEFLATED) as z:
            z.write(build.ROOT / 'LICENSE', 'LICENSE.txt')
            z.writestr('README.md', GUIDE)
            for title in ('Arena', 'Training', 'WeighIn'):
                if title == 'Arena':
                    textures, strips, meta = ring(folder)
                    z.writestr('Arena-source.json', json.dumps(meta, ensure_ascii=False))
                else:
                    textures, strips = room()
                    meta = {'sha256': sha256(strips[0][2].tobytes()).hexdigest()}
                effect = band if title == 'WeighIn' else build.EFFECT
                model = folder / ('Skyline_' + title + '.tso')
                build.export(model, textures, strips, meta, effect)
                triangles = build.verify(model, textures, strips, meta, effect)
                if title != 'Arena':
                    assert triangles == 12
                    data = model.read_bytes()
                    if title == 'Training':
                        room_mesh = data[data.index(b'Room\x00' + build.MATRIX) :]
                    else:
                        assert data.endswith(room_mesh)
                else:
                    assert 1000 < triangles < 150000
                psd = folder / (title + '.psd')
                psd.write_bytes(icon(build.STAGE / 'preview' / (title + '.png')))
                tah = folder / ('SkylineCheck_' + title + '.tah')
                subprocess.run([packer.resolve(), model, tah, psd], check=True)
                z.write(tah, 'arcs/' + tah.name)
                print(title, triangles, model.stat().st_size, tah.stat().st_size, flush=True)
        with ZipFile(bundle) as z:
            assert len(z.namelist()) == 6 and z.testzip() is None
            for tah in folder.glob('*.tah'):
                assert tah.read_bytes() == z.read('arcs/' + tah.name)
        bundle.replace(out / bundle.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('packer', type=Path)
    main(parser.parse_args().packer)
