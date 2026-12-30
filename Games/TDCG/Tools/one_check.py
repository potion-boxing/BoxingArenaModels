"""One standalone XP5 menu entry with three visual checks in one draw sequence."""

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import build
from backgrounds import icon
from PIL import Image, ImageDraw, ImageFont
from render_check import BAND, ring, room

WORLD = """
float4 RoomVS(float3 p : POSITION) : POSITION {
    return mul(float4(p,1.0),wvp);
}
float4 RoomPS() : COLOR {
    return float4(0.0,0.85,0.95,1.0);
}
technique CheckRoom {
    pass Main {
        ZEnable = true;
        ZWriteEnable = true;
        CullMode = None;
        AlphaBlendEnable = false;
        VertexShader = compile vs_2_0 RoomVS();
        PixelShader = compile ps_2_0 RoomPS();
    }
}
"""

GUIDE = """# Skyline XP5 single check

Close XP5. Copy only SkylineCheck_One.tah from arcs into the game's arcs
folder next to base.tah. You can leave Skyline Boxing 1.0.2 installed.
Restart XP5, select the cyan and pink TEST icon once, hide the menu and
send one screenshot. Please include the entire screen even if it is blank.

Look for a pink bar near the top, a cyan background and a boxing ring.
These are diagnostic markers, not a finished stage. To uninstall, close
XP5 and remove only SkylineCheck_One.tah.
"""


def marker(folder):
    # Distinct menu label so the installed Arena does not need to be removed.
    img = Image.new('RGB', (128, 128), '#0bdcea')
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, 127, 25), fill='#ff00cc')
    draw.rectangle((0, 36, 127, 91), fill='#111829')
    draw.text((64, 64), 'TEST', anchor='mm', font=ImageFont.truetype('arialbd.ttf', 39), fill='white')
    png = folder / 'marker.png'
    img.save(png)
    psd = folder / 'marker.psd'
    psd.write_bytes(icon(png))
    return psd


def main(packer):
    if not __debug__:
        raise RuntimeError('Enable build checks')
    out = build.OUT.parent
    with TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        textures, strips, meta = ring(folder)
        colors, walls = room()
        textures.update(colors)
        _, tex, v, idx, mask = walls[0]
        # Draw the depth-tested enclosure first, and the strip last without depth testing.
        parts = walls + strips + [('Bar', tex, v, idx, mask)]
        techniques = {'Room': 'CheckRoom', 'Bar': 'CheckBar'}
        band = BAND.replace('ShadowOff_InkOff', 'CheckBar').replace('360.0+0.52', '2400.0+0.78')
        fx = folder / 'SkyCheck.cgfx'
        fx.write_text(build.EFFECT.read_text(encoding='ascii') + '\n' + WORLD + band, encoding='ascii')
        model = folder / 'Skyline_Probe.tso'
        build.export(model, textures, parts, meta, fx, techniques)
        triangles = build.verify(model, textures, parts, meta, fx, techniques)
        assert 1000 < triangles < 150000
        raw = model.read_bytes()
        for name, count in [('ShadowOff_InkOff', len(strips)), ('CheckBar', 1), ('CheckRoom', 1)]:
            assert raw.count(('string technique = "' + name + '"').encode()) == count
            assert raw.count(('technique ' + name + ' {').encode()) == 1
        tah = folder / 'SkylineCheck_One.tah'
        subprocess.run([packer.resolve(), model, tah, marker(folder)], check=True)
        bundle = folder / 'SkylineBoxing-XP5-OneCheck.zip'
        with ZipFile(bundle, 'w', ZIP_DEFLATED) as z:
            z.write(tah, 'arcs/' + tah.name)
            z.write(build.ROOT / 'LICENSE', 'LICENSE.txt')
            z.writestr('README.md', GUIDE)
            z.writestr('Arena-source.json', json.dumps(meta, ensure_ascii=False))
        with ZipFile(bundle) as z:
            assert not z.testzip() and len(z.namelist()) == 4
            assert z.read('arcs/' + tah.name) == tah.read_bytes()
        print(triangles, model.stat().st_size, bundle.stat().st_size)
        bundle.replace(out / bundle.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('packer', type=Path)
    main(parser.parse_args().packer)
