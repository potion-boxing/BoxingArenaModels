"""Check the scene QA gate and standalone archive writer."""

import json
import sys
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from backgrounds import icon
from build import FOCUS, OUT, STAGE
from gate import check
from PIL import Image


def test(packer):
    folder = STAGE / 'preview'
    with TemporaryDirectory() as scratch:
        root = Path(scratch)
        psd = root / 'menu.psd'
        for title in FOCUS:
            model = OUT / ('Skyline_' + title + '.tso')
            check(title, model, folder)
            report = root / (title + '-qa.json')
            d = json.loads((folder / report.name).read_text())
            report.write_text(json.dumps(dict(d, **{'pass': False})))
            try:
                check(title, model, root)
            except ValueError as e:
                assert 'Failed scene QA' in str(e)
            else:
                raise AssertionError('Accepted failing QA')
            psd.write_bytes(icon(folder / (title + '.png')))
            with Image.open(psd) as im:
                assert im.size == (128, 128) and len(im.layers) == 1
                assert im.layers[0][0] == 'background'
            target = root / (title + '.tah')
            run([packer, model, target, psd], check=True)
            assert target.stat().st_size > 0
            duplicate = run([packer, model, target, psd], capture_output=True, check=False)
            assert duplicate.returncode
            print('Verified standalone archive', title, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    test(Path(sys.argv[1]).resolve())
