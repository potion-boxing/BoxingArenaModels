"""Generate private build inputs from the exact live TSO meshes and effects."""
import csv
import ctypes as c
from pathlib import Path
import struct
import sys


def strips(path):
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

        if f.read(4) != b'TSO1' or number() != 1:
            raise ValueError(path)
        string()
        f.seek(68, 1)
        for _ in range(number()):
            string()
            string()
            f.seek(number() * number() * number(), 1)
        for names in (1, 2):
            for _ in range(number()):
                for _ in range(names):
                    string()
                for _ in range(number()):
                    string()
        for _ in range(number()):
            name = string()
            f.seek(84, 1)
            count = number()
            data = f.read(count * 44)
            x, y, z, u, v = struct.unpack_from('<3f12x2f', data)
            panel = False
            if path.stem.startswith('Skyline_Arena'):
                for px, py, pz in struct.iter_unpack('<3f32x', data):
                    a, b = abs(px), abs(pz)
                    if ((57 <= py <= 98 and abs(max(a, b) - 38.5) < .31 and min(a, b) <= 36.1)
                            or (79 <= py <= 149 and abs((a+b)*.70710678 - 274.68) < .27
                                and abs(a-b)*.70710678 < 61.1)):
                        panel = True
                        break
            # Classify large horizontal surfaces crossing the posing origin.
            # Use geometry rather than export order or hard-coded strip IDs.
            surface = 0
            if path.stem.startswith('Skyline_Arena'):
                prev = None
                for current in struct.iter_unpack('<3f32x', data):
                    if prev is not None:
                        ax, ay, az = prev
                        bx, by, bz = current
                        if ax * bx < 0 and az * bz < 0 and abs(ay - by) < .001:
                            span = min(abs(ax - bx), abs(az - bz))
                            if span > 200 and ay < -8:
                                surface = 2
                                break
                            if span > 55 and abs(ay) < .02:
                                surface = 1
                    prev = current
            yield count, name.startswith('Sky_Rope_'), panel, x, y, z, u, v, surface
        if f.read(1):
            raise ValueError(path)


def compile_shader(source, entry, target):
    dll = c.WinDLL('d3dcompiler_47.dll', winmode=0x800)
    blob = c.c_void_p()
    errors = c.c_void_p()

    def data(ptr):
        table = c.cast(ptr, c.POINTER(c.POINTER(c.c_void_p)))[0]
        address = c.WINFUNCTYPE(c.c_void_p, c.c_void_p)(table[3])(ptr)
        size = c.WINFUNCTYPE(c.c_size_t, c.c_void_p)(table[4])(ptr)
        result = c.string_at(address, size)
        c.WINFUNCTYPE(c.c_ulong, c.c_void_p)(table[2])(ptr)
        return result

    hr = dll.D3DCompile(source, c.c_size_t(len(source)), None, None, None, entry, target,
                        0, 0, c.byref(blob), c.byref(errors))
    detail = data(errors) if errors else b''
    if hr:
        raise RuntimeError(detail)
    return ','.join(hex(n) for n, in struct.iter_unpack('<I', data(blob)))


def legacy_arena_keys():
    # Pre-entrance-wall exports have different strip boundaries. Preserve only
    # the extra signatures from strips() for Arena and ArenaNight, both sizes.
    with Path(__file__).with_name('legacy_arena.csv').open(encoding='ascii', newline='') as f:
        rows = csv.reader(f)
        next(rows)
        for size, count, rope, panel, x, y, z, u, v, surface in rows:
            yield {'Standard': 2, 'Tall': 3}[size], (
                int(count), int(rope), int(panel), *map(float, (x, y, z, u, v)), int(surface))


def generate(root):
    keys = {}
    for size in ('Standard', 'Tall'):
        folder = root / ('Contact' + size)
        for scene, base in [('Arena', 2), ('ArenaNight', 2), ('Training', 4), ('WeighIn', 6)]:
            code = base + int(size == 'Tall' and base != 6)
            for key in strips(folder / f'Skyline_{scene}.tso'):
                keys[key] = keys.get(key, 0) | (1 << code)
    for code, key in legacy_arena_keys():
        keys[key] = keys.get(key, 0) | (1 << code)
    yield 'constexpr MeshKey meshes[] = {'
    for (count, rope, panel, *values, surface), mask in sorted(keys.items()):
        coords = ','.join(f'{v:.9e}f' for v in values)
        yield f'{{{count},{mask},{int(rope)},{int(panel)},{{{coords}}},{surface}}},'
    yield '};'
    for size in ('Standard', 'Tall'):
        path = root / ('Contact' + size) / 'SkylineLiveArena.cgfx'
        fx = path.read_bytes().split(b'technique ShadowOff_InkOff')[0]
        fx = fx[:fx.index(b'texture ColorTex_texture')] + fx[fx.index(b'float4 SkylineStudio'):]
        fx = fx.split(b'float4 SkylinePS')[0]
        fx = fx.replace(b'n*Thickness', b'n*0.0')
        # The canvas and its support share one strip. Offset only the two
        # horizontal support faces in clip depth, never the visible canvas.
        marker = b'    o.uv = uv;'
        assert fx.count(marker) == 1
        fx = fx.replace(marker, b'''
    float2 edge = abs(abs(o.xyz.xz) - 38.85);
    float support = step(max(edge.x, edge.y), 0.001) * step(0.999, abs(n.y)) *
        step(min(abs(o.xyz.y + 0.2), abs(o.xyz.y + 1.6)), 0.001);
    o.clipPosition.z += support * o.house.w * o.clipPosition.w;
''' + marker)
        vs = compile_shader(fx, b'SkylineVS', b'vs_3_0')
        yield f'constexpr DWORD vs{size}[] = {{{vs}}};'
    paint = fx + b"""
sampler2D paint : register(s0);
float4 display(Surface i) : COLOR {
    float4 color = tex2D(paint, i.uv);
    clip(color.a - 0.5);
    return float4(color.rgb * lighting(i.xyz,i.show,i.pool,i.house), 1);
}
"""
    ps = compile_shader(paint, b'display', b'ps_3_0')
    yield f'constexpr DWORD psLive[] = {{{ps}}};'
    panel = paint + Path(__file__).with_name('Panels.hlsl').read_bytes()
    ps = compile_shader(panel, b'displayPanel', b'ps_3_0')
    yield f'constexpr DWORD psPanel[] = {{{ps}}};'


if __name__ == '__main__':
    Path(sys.argv[2]).write_text('\n'.join(generate(Path(sys.argv[1]))) + '\n', 'ascii')
