"""Resize an extracted Skyline PMX set and its accessories. Python 3, no extra modules."""

import json
import re
import shutil
import struct
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory


def rescale(raw, factor, meta):
    data = bytearray(raw)
    if not data.startswith(b'PMX ' + struct.pack('<f9B', 2.0, 8, 0, 0, 4, 4, 4, 4, 4, 4)):
        raise ValueError('Unsupported PMX layout')
    cursor = 17

    def count():
        nonlocal cursor
        (value,) = struct.unpack_from('<I', data, cursor)
        cursor += 4
        if value > len(data) - cursor:
            raise ValueError('Invalid length')
        return value

    def text():
        nonlocal cursor
        size = count()
        cursor += size
        return data[cursor - size : cursor].decode('utf-16-le')

    def scale_at(i):
        xyz = struct.unpack_from('<3f', data, i)
        struct.pack_into('<3f', data, i, *(x * factor for x in xyz))

    title, _, credit, _ = [text() for i in range(4)]
    if title not in ('Skyline_Arena', 'Skyline_Training', 'Skyline_WeighIn') or meta['sha256'] not in credit:
        raise ValueError('Expected the original Skyline stage')
    vertices = count()
    if vertices != meta['vertices']:
        raise ValueError('Vertex count mismatch')
    for _ in range(vertices):
        scale_at(cursor)
        cursor += {0: 41, 1: 49}[data[cursor + 32]]
    indices = count()
    cursor += indices * 4
    for _ in range(count()):
        text()
    for _ in range(count()):
        text()
        text()
        cursor += struct.calcsize('<11fB5fii3B')
        text()
        cursor += 4
    for _ in range(count()):
        text()
        text()
        if struct.unpack_from('<H', data, cursor + 20)[0] not in (28, 30):
            raise ValueError('Unsupported bone flags')
        scale_at(cursor)
        scale_at(cursor + 22)
        cursor += 34
    # Current effects use only zero vertex offsets and multiplicative material morphs.
    if cursor >= len(data):
        raise ValueError('Missing morph block')
    return data


def panels(s, factor):
    lines = s.splitlines(keepends=True)
    i = lines.index('Mesh SkylineScreens {\n') + 1
    if int(lines[i].strip(';\n')) != 32:
        raise ValueError('Unexpected panel mesh')
    for j in range(i + 1, i + 33):
        line = lines[j]
        xyz = line.split(';')[:3]
        lines[j] = ';'.join(f'{float(v) * factor:.7f}' for v in xyz) + line[len(';'.join(xyz)) :]
    return ''.join(lines)


def effect(raw, factor):
    # MME joint names can be CP932. Keep both the names and line endings verbatim.
    marker = rb'(?m)^#define SKYLINE_STAGE_SCALE 1\.0(?=\r?$)'
    data, count = re.subn(marker, f'#define SKYLINE_STAGE_SCALE {factor:.9f}'.encode('ascii'), raw)
    if count > 1 or (not count and b'SKYLINE_STAGE_SCALE' in raw):
        raise ValueError('Expected a single original SKYLINE_STAGE_SCALE definition')
    return data


def resize(root, factor):
    if not 0.1 <= factor <= 20:
        raise ValueError('Use a scale from 0.1 to 20')
    target = root / f'Skyline-{factor:g}x'
    if target.exists():
        raise FileExistsError(target)
    with TemporaryDirectory(dir=root) as temp:
        out = Path(temp)
        for name in ('Skyline_Arena', 'Skyline_Training', 'Skyline_WeighIn'):
            src = root / name
            meta = json.loads((src / 'source.json').read_text('utf8'))
            raw = (src / (name + '.pmx')).read_bytes()
            if sha256(raw).hexdigest() != meta['pmxSHA256'] or 'stageScale' in meta:
                raise ValueError('Run next to the original extracted stages')
            folder = out / name
            folder.mkdir()
            data = rescale(raw, factor, meta)
            (folder / (name + '.pmx')).write_bytes(data)
            meta.update(stageScale=factor, pmxSHA256=sha256(data).hexdigest())
            (folder / 'source.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), 'utf8')
            for file in src.iterdir():
                dest = folder / file.name
                if file.suffix.lower() == '.x':
                    dest.write_text(panels(file.read_text('ascii'), factor), 'ascii')
                elif file.suffix.lower() == '.fx':
                    dest.write_bytes(effect(file.read_bytes(), factor))
                elif file.suffix.lower() in ('.png', '.fxsub', '.bmp', '.jpg', '.txt', '.md'):
                    shutil.copyfile(file, dest)
        for doc in ('README.md', 'Scale.md', 'LICENSE'):
            if (root / doc).is_file():
                shutil.copyfile(root / doc, out / doc)
        out.rename(target)
    return target


if __name__ == '__main__':
    value = sys.argv[1] if len(sys.argv) == 2 else input('Stage scale (0.1 to 20): ')
    print(resize(Path(__file__).resolve().parent, float(value)))
