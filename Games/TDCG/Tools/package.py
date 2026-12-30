"""Write background HSAVs and package local viewer files."""

import zlib
from hashlib import sha256
from struct import pack, unpack_from
from zipfile import ZIP_DEFLATED, ZipFile

from build import FOCUS, GAME, OUT, ROOT, STAGE
from gate import check


def chunk(tag, data, option=0):
    compressed = zlib.compress(data, 5)
    payload = b'taOb' + tag + pack('<4I', option, 0, len(data), len(compressed)) + compressed
    return pack('>I', len(payload) - 4) + payload + pack('>I', zlib.crc32(payload))


def save(title):
    base = OUT / ('Skyline_' + title)
    model = base.with_suffix('.tso').read_bytes()
    meta = check(title, base.with_suffix('.tso'), STAGE / 'preview')
    assert meta['tsoSHA256'] == sha256(model).hexdigest()
    # PngBack.WriteHsav layout. Preserve all existing preview chunks verbatim.
    png = (STAGE / 'preview' / (title + '.png')).read_bytes()
    assert png[:8] == b'\x89PNG\r\n\x1a\n' and png[-8:-4] == b'IEND'
    file = base.with_suffix('.png')
    with file.open('wb') as out:
        out.write(png[:-12])
        out.write(chunk(b'TDCG', b'$XP$'))
        out.write(chunk(b'HSAV', b'$XP$'))
        out.write(chunk(b'FTSO', model, 0x26F5B8FE))
        out.write(png[-12:])
    blob = file.read_bytes()
    pos = 8
    tags = []
    while pos < len(blob):
        (size,) = unpack_from('>I', blob, pos)
        data = blob[pos + 4 : pos + 8 + size]
        assert zlib.crc32(data) == unpack_from('>I', blob, pos + 8 + size)[0]
        if data[:4] == b'taOb':
            tag = data[4:8]
            tags.append(tag)
            opt, slot, length, compressed = unpack_from('<4I', data, 8)
            raw = zlib.decompress(data[24:])
            assert len(raw) == length and len(data) == 24 + compressed and slot == 0
            assert raw == (model if tag == b'FTSO' else b'$XP$')
            assert opt == (0x26F5B8FE if tag == b'FTSO' else 0)
        pos += size + 12
    assert pos == len(blob) and tags == [b'TDCG', b'HSAV', b'FTSO']
    print('HSAV PASS', title, len(blob))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    for title in FOCUS:
        save(title)
    for ext in ('png', 'tso'):
        archive = OUT.parent / ('SkylineBoxing-XP5-' + ('HSAV' if ext == 'png' else 'TSO') + '-preview.zip')
        with ZipFile(archive, 'w', compression=ZIP_DEFLATED, compresslevel=5) as z:
            for title in FOCUS:
                base = OUT / ('Skyline_' + title)
                for kind in ('.' + ext, '.json'):
                    src = base.with_suffix(kind)
                    z.write(src, src.name)
            z.write(ROOT / 'LICENSE', 'LICENSE')
            z.write(GAME / 'README.md', 'README.md')
        with ZipFile(archive) as z:
            assert not z.testzip() and len(z.namelist()) == 8
        print('PACKAGE PASS', archive, archive.stat().st_size)
