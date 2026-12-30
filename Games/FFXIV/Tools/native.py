"""Static FFXIV PC assets. All offsets in little endian, no game files required."""

from struct import pack

import numpy as np


def tex(rgba):
    h, w, c = rgba.shape
    assert c == 4 and rgba.dtype == np.uint8 and 0 < max(w, h) <= 16384
    # 2D BGRA8, one mip. No generated mip may blend adjacent palette cells.
    header = pack('<IIHHHBB3I13I', 0x800000, 0x1450, w, h, 1, 1, 0, 0, 0, 0, 80, *([0] * 12))
    return header + rgba[:, :, [2, 1, 0, 3]].tobytes()


def mtrl(paths, cut, clamp):
    strings = bytearray()

    def put(s):
        start = len(strings)
        strings.extend(s.encode('ascii') + b'\0')
        return start

    offsets = [put(p) for p in paths]
    uv = put('uv0')
    shader = put('bg.shpk')
    strings.extend(bytes(-len(strings) % 4))
    body = pack('<3IHH', *offsets, uv, 0) + strings
    # Texture 0 = colour, 1 = tangent-space normal, 2 = specular.
    body += pack('<6H', 16, 0, 2, 3, 0, 0)
    body += pack('<IHHIHH', 0x29AC0223, 0, 4, 0x2C2A34DD, 4, 12)
    for i, sampler in enumerate((0x1E6FEF9C, 0xAAB4D9E9, 0x1BBC2F12)):
        body += pack('<IIB3x', sampler, 0xF0000 | (0xA if clamp else 0), i)
    body += pack('<4f', 0.5 if cut else 0, 1, 1, 1)
    return pack('<I4H4B', 16973824, 16 + len(body), 0, len(strings), shader, 3, 1, 0, 0) + body


def frame(v, faces):
    # UV derivatives accumulated per vertex. Flat swatches have constant UVs.
    normal = v[:, 3:6]
    assert np.allclose(np.linalg.norm(normal, axis=1), 1, atol=0.002)
    a, b, c = v[faces.T]
    p, q = b - a, c - a
    det = p[:, 6] * q[:, 7] - p[:, 7] * q[:, 6]
    scale = np.divide(1.0, det, where=abs(det) > 1e-10, out=np.zeros_like(det))[:, None]
    du = (p[:, :3] * q[:, 7:] - q[:, :3] * p[:, 7:]) * scale
    dv = (q[:, :3] * p[:, 6:7] - p[:, :3] * q[:, 6:7]) * scale
    tangent, bitangent = np.zeros((2, len(v), 3))
    for idx in faces.T:
        np.add.at(tangent, idx, du)
        np.add.at(bitangent, idx, dv)
    tangent -= normal * (normal * tangent).sum(1, keepdims=True)
    bad = np.linalg.norm(tangent, axis=1) < 1e-6
    tangent[bad] = np.cross(normal[bad], np.eye(3)[np.abs(normal[bad]).argmin(1)])
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    axis = np.cross(normal, tangent)
    sign = np.where((axis * bitangent).sum(1) < 0, -1, 1)
    assert np.isfinite(axis).all() and np.allclose(np.linalg.norm(axis, axis=1), 1, atol=0.002)
    return np.rint((np.column_stack((axis * sign[:, None], sign)) + 1) * 127.5).clip(0, 255).astype('u1')


def mdl(parts, materials):
    count, nm = len(parts), len(materials)
    # Position, normal, packed binormal, colour, UV. One rigid stream.
    decl = b''.join(
        pack('<4B4x', 0, *e) for e in [(0, 2, 0), (12, 2, 3), (24, 8, 6), (28, 8, 7), (32, 14, 4)]
    )
    stack = (decl + b'\xff').ljust(136, b'\0') * count
    names, offsets = bytearray(), bytearray()
    for m in materials:
        offsets += pack('<I', len(names))
        # Furniture embeds full material paths. Weapon models use relative names.
        path = m if m.startswith('bgcommon/') else '/' + m
        names += (path + '\0').encode('ascii')
    names += bytes(-len(names) % 4)
    payload = bytearray(pack('<H2xI', nm, len(names))) + names
    vb, ib, meshes, subs = (bytearray() for _ in range(4))
    lo = np.full(3, np.inf)
    hi = -lo
    triangles = 0
    for i, (v, f, material, colors) in enumerate(parts):
        assert np.isfinite(v).all() and len(v) <= 65535 and f.max() < len(v)
        lo = np.minimum(lo, v[:, :3].min(0))
        hi = np.maximum(hi, v[:, :3].max(0))
        start = len(ib) // 2
        triangles += len(f)
        meshes += pack('<H2xI4H4I4B', len(v), f.size, material, i, 1, 255, start, len(vb), 0, 0, 40, 0, 0, 1)
        subs += pack('<IIIHH', start, f.size, 0, 0, 0)
        data = np.full((len(v), 40), 255, 'u1')
        data[:, :24] = np.ascontiguousarray(v[:, :6]).view('u1')
        data[:, 24:28] = frame(v, f)
        data[:, 28:32] = colors
        data[:, 32:36] = v[:, 6:].astype('<f2').view('u1')
        data[:, 36:] = data[:, 32:36]
        vb += data.tobytes()
        ib += f.astype('<u2').tobytes()
        ib += bytes(-len(ib) % 16)
    radius = np.linalg.norm(np.maximum(abs(lo), abs(hi)))
    payload += pack(
        '<f9HBBHBBffHH4B3H6x',
        radius,
        count,
        0,
        count,
        nm,
        0,
        0,
        0,
        0,
        0,
        1,
        0,
        0,
        0,
        0,
        1000.0,
        1000.0,
        0,
        0,
        0,
        255,
        255,
        0,
        0,
        0,
        0,
    )
    lodpos = len(payload)
    payload += bytes(60 * 3) + meshes + subs + offsets + bytes(4)
    pad = -(68 + len(stack) + len(payload) + 1) % 8
    payload += bytes([pad]) + bytes(pad)
    payload += pack('<8f', *lo, 1, *hi, 1) * 2 + bytes(64)
    vo = 68 + len(stack) + len(payload)
    io = vo + len(vb)
    payload[lodpos : lodpos + 60] = pack(
        '<HHff8H8I', 0, count, 0.0, 0.0, *([count, 0] * 4), 0, 0, triangles, 0, len(vb), len(ib), vo, io
    )
    header = pack(
        '<IIIHH12I4B',
        0x01000006,
        len(stack),
        len(payload),
        count,
        nm,
        vo,
        0,
        0,
        io,
        0,
        0,
        len(vb),
        0,
        0,
        len(ib),
        0,
        0,
        1,
        0,
        0,
        0,
    )
    return header + stack + payload + vb + ib
