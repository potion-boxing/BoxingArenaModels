"""Build independent XP5 slots with one generated Skyline script per map."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from struct import pack
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile

from build import CREDIT, FOCUS, GAME, OUT, ROOT, STAGE
from gate import check
from PIL import Image, ImageOps


def icon(png):
    with Image.open(png) as image:
        rgb = ImageOps.fit(image.convert('RGB'), (128, 128), Image.Resampling.LANCZOS)

    # PSD v1. The menu expects one named layer and an opaque alpha plane.
    def section(payload):
        return pack('>I', len(payload)) + payload

    planes = [ch.tobytes() for ch in rgb.split()] + [bytes([255]) * (128 * 128)]
    header = pack('>4sH6xHIIHHII', b'8BPS', 1, 4, 128, 128, 8, 3, 0, 0)
    bounds = pack('>4iH', 0, 0, 128, 128, 4)
    channels = b''.join(pack('>hI', i, len(plane) + 2) for i, plane in zip((0, 1, 2, -1), planes))
    blend = pack('>4s4s4B', b'8BIM', b'norm', 255, 0, 0, 0)
    extra = section(pack('>II', 0, 0) + b'\x0abackground\0')
    raw = pack('>H', 0)
    # A negative layer count identifies the merged transparency channel.
    layer = pack('>h', -1) + bounds + channels + blend + extra + b''.join(raw + x for x in planes)
    masks = section(section(layer) + section(b''))
    data = header + masks + raw + b''.join(planes)
    with Image.open(BytesIO(data)) as check_image:
        assert check_image.format == 'PSD' and check_image.convert('RGB').tobytes() == rgb.tobytes()
    return data


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser()
    parser.add_argument('packer', type=Path, help='Local PackBackground.exe')
    parser.add_argument('--tall', action='store_true', help='Package the alternate ring heights')
    args = parser.parse_args()
    names = (*FOCUS, 'ArenaNight')
    size = 'Tall' if args.tall else 'Standard'
    folder = STAGE / 'preview'
    records = {name: check(name, OUT / ('Skyline_' + name + '.tso'), folder) for name in names}
    if len({m['scale'] for m in records.values()}) != 1:
        raise ValueError('Mixed scales')
    for field in ('triangles', 'focus', 'sha256', 'scale'):
        if records['Arena'][field] != records['ArenaNight'][field]:
            raise ValueError('Arena lighting variants disagree on ' + field)
    from grid_coverage import check_standing

    for variant, m in records.items():
        name = 'Arena' if variant == 'ArenaNight' else variant
        if m['scale'] != 10 or m.get('mapLiftXP5', 0) != 0 or tuple(m['focus']) != FOCUS[name]:
            raise ValueError('Rebuild all sets without --grid-cover at the default scale.')
        check_standing(name, OUT / ('Skyline_' + variant + '.tso'), m['scale'])
        if name in ('Arena', 'Training'):
            from tall_ring import check_hardware

            if m.get('ringTopMetres', 1.30) != (1.60 if args.tall else 1.30):
                raise ValueError('Ring height does not match the selected ZIP')
            check_hardware(name, OUT / ('Skyline_' + variant + '.tso'), m['scale'], args.tall)
        elif 'ringTopMetres' in m:
            raise ValueError('Expected the shared weigh-in platform')
    directory = STAGE / 'Static'
    directory.mkdir(exist_ok=True, parents=True)
    target = directory / f'SkylineBoxing-XP5-{size}-1.1.0.zip'
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        readme = Path(tmp) / 'README.md'
        guide = (GAME / 'Standalone.md').read_text(encoding='utf8')
        readme.write_text(guide.replace('XP5 1.1.0', 'XP5 1.1.0 · ' + size, 1), encoding='utf8')
        files = {'SkylineBoxing-XP5-README.md': readme, 'SkylineBoxing-XP5-LICENSE.txt': ROOT / 'LICENSE'}
        for name in names:
            model = OUT / ('Skyline_' + name + '.tso')
            sidecar = model.with_suffix('.json')
            meta = records[name]
            src = ROOT / 'Common/Models/GLB' / ('Skyline_' + meta['source'] + '.glb')
            assert meta['project'] == CREDIT and meta['sha256'] == sha256(src.read_bytes()).hexdigest()
            assert meta['tsoSHA256'] == sha256(model.read_bytes()).hexdigest()
            tah = Path(tmp) / ('SkylineBoxing_' + name + '.tah')
            psd = Path(tmp) / (name + '.psd')
            psd.write_bytes(icon(folder / (name + '.png')))
            run([args.packer.resolve(), model, tah, psd], check=True)
            files['arcs/' + tah.name] = tah
            files['SkylineBoxing-XP5-Sources/' + sidecar.name] = sidecar
        partial = Path(tmp) / 'backgrounds.zip'
        with ZipFile(partial, 'w', compression=ZIP_STORED) as archive:
            for key, path in files.items():
                archive.write(path, key)
        with ZipFile(partial) as archive:
            assert len(archive.namelist()) == 2 + 2 * len(names) and archive.testzip() is None
            for key, path in files.items():
                assert archive.read(key) == path.read_bytes()
        partial.replace(target)
    print('XP5 background ZIP verified', target, sha256(target.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
