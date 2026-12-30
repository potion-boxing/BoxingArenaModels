"""Single-slot XP5 colour diagnostic. Build after the standard scene export."""

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import build
from backgrounds import icon
from PIL import Image, ImageDraw, ImageFont
from render_check import ring


def diagnostic_shader():
    base = build.EFFECT.read_text(encoding='ascii')
    code = base.replace(
        'float light : TEXCOORD1;', 'float light : TEXCOORD1;\n    float2 screen : TEXCOORD2;'
    )
    code = code.replace('o.uv = uv;', 'o.screen = o.clipPosition.xw;\n    o.uv = uv;')
    # Interpolate x and w together. Dividing in the pixel stage keeps bands
    # aligned across different depths and across all the material batches.
    return (
        code[: code.index('    clip(paint.a')]
        + """    float x = i.screen.x / i.screen.y;
    float3 shade = tex2D(ShadeTex,float2(i.light,0.5)).rgb;
    float3 lit = paint.rgb * (ColorBlend * 0.1) * shade * (ShadeBlend * 0.1);
    float3 right = x > 0.333333 ? lit : paint.rgb;
    float3 rgb = x < -0.333333 ? float3(0.0,1.0,1.0) : right;
    // Keep all three regions opaque, including samples with invalid alpha.
    return float4(rgb,1.0);
}
"""
        + code[code.index('technique ShadowOff_InkOff') :]
    )


def main(packer):
    if not __debug__:
        raise RuntimeError('Enable verification')
    out = build.OUT.parent
    with TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        textures, parts, meta = ring(folder)
        effect = folder / 'SkyColor.cgfx'
        effect.write_text(diagnostic_shader(), encoding='ascii')
        model = folder / 'Skyline_Color.tso'
        build.export(model, textures, parts, meta, effect)
        triangles = build.verify(model, textures, parts, meta, effect)
        assert 1000 < triangles < 150000
        image = Image.new('RGB', (128, 128), '#101928')
        draw = ImageDraw.Draw(image)
        for i, color in enumerate(('#00ffff', '#f7f7fa', '#85859a')):
            draw.rectangle((i * 43, 0, i * 43 + 42, 58), fill=color)
        draw.text((64, 92), 'RGB', anchor='mm', font=ImageFont.truetype('arialbd.ttf', 46), fill='white')
        png = folder / 'RGB.png'
        image.save(png)
        psd = folder / 'RGB.psd'
        psd.write_bytes(icon(png))
        tah = folder / 'SkylineCheck_RGB.tah'
        subprocess.run([packer.resolve(), model, tah, psd], check=True)
        print(tah.name, tah.stat().st_size, triangles)
        tah.replace(out / tah.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('packer', type=Path)
    main(parser.parse_args().packer)
