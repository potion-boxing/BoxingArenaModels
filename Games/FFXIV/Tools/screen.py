"""Create an alternative Arena PMP with one custom still. Requires Pillow."""

import argparse
from pathlib import Path
from struct import unpack_from
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageOps


def customize(photo, output):
    with Image.open(photo) as im:
        image = ImageOps.fit(
            ImageOps.exif_transpose(im).convert('RGB'), (768, 432), method=Image.Resampling.LANCZOS
        ).convert('RGBA')
    source = Path(__file__).with_name('SkylineBoxing-FFXIV-Arena.pmp')
    if not source.exists():
        source = source.with_name('SkylineBoxing-FFXIV-Housing-Arena.pmp')
    with ZipFile(source) as original:
        key = 'screens/3.tex'
        header = original.read(key)[:80]
        if unpack_from('<IHH', header, 4) != (0x1450, 768, 432):
            raise ValueError('Unexpected screen format')
        with ZipFile(output, 'x', ZIP_DEFLATED) as result:
            for name in original.namelist():
                data = header + image.tobytes('raw', 'BGRA') if name == key else original.read(name)
                result.writestr(name, data)
    print(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('photo', type=Path)
    parser.add_argument('output', type=Path, nargs='?', default=Path('Arena-Custom.pmp'))
    args = parser.parse_args()
    customize(args.photo, args.output)
