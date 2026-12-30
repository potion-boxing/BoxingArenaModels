"""Extract the full Arena and the legacy night panels for D3D9 replay tests."""
from pathlib import Path
import struct
import sys

from mesh_keys import strips


def extract(path, out):
    with path.open('rb') as f:
        def number():
            return struct.unpack('<I', f.read(4))[0]

        def string():
            value = bytearray()
            while (b := f.read(1)) != b'\0':
                if not b:
                    raise EOFError(path)
                value.extend(b)
            return value.decode('ascii')

        f.seek(8)
        string()
        f.seek(68, 1)
        textures = {}
        for _ in range(number()):
            key = string()
            string()
            w, h, channels = number(), number(), number()
            assert channels == 4
            textures[key] = (w, h, f.read(w*h*4))
        for _ in range(number()):
            string()
            for _ in range(number()):
                string()
        colors = {}
        for _ in range(number()):
            name = string()
            string()
            lines = [string() for _ in range(number())]
            colors[name] = next(l.split(' = ')[1] for l in lines if 'texture ColorTex =' in l)
        keys = list(strips(path))
        full = path.stem == "Skyline_Arena"
        assert number() == len(keys)
        with out.open('wb') as dest:
            dest.write(struct.pack('<I', len(keys) if full else sum(k[2] for k in keys)))
            for count, _, panel, *_ in keys:
                name = string()
                f.seek(84, 1)
                assert number() == count
                vertices = f.read(count*44)
                if full or panel:
                    w, h, pixels = textures[colors[name]]
                    dest.write(struct.pack('<3I', count, w, h))
                    dest.write(pixels)
                    dest.write(b''.join(vertices[i:i+32] for i in range(0, len(vertices), 44)))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    for code, size in [(2,'Standard'),(3,'Tall')]:
        for night in ('', 'Night'):
            extract(root / ('Contact'+size) / ('Skyline_Arena'+night+'.tso'),
                    Path(sys.argv[2]) / f'panels{code}{night}.bin')
