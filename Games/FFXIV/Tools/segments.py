"""Geometry for Housing automatic contact."""

import numpy as np


def cylinder():
    # Unit length along local Y, diameter 4 cm. Duplicate the UV seam.
    points, faces = [], []
    for i in range(13):
        a = i * np.pi / 6
        x, z = np.cos(a), np.sin(a)
        for y in (-0.5, 0.5):
            points.append((0.02 * x, y, 0.02 * z, x, 0, z, i / 12, y + 0.5))
        if i:
            j = i * 2 - 2
            faces.extend(((j, j + 1, j + 2), (j + 2, j + 1, j + 3)))
    return mdl_part(points, faces)


def mdl_part(points, faces):
    return (np.array(points, '<f4'), np.array(faces, '<u2'), 0, np.full((len(points), 4), 255, 'u1'))


def remove_ropes(parts, spans, ring):
    result = []
    for i, (v, f, mid, c) in enumerate(parts):
        keep = np.ones(len(v), bool)
        for name, _side, _tier, ranges in spans:
            if ring is None or name == ring:
                for mesh, a, b in ranges:
                    if mesh == i:
                        keep[a:b] = False
        if not keep.any():
            continue
        mask = keep[f]
        assert np.all(mask.any(axis=1) == mask.all(axis=1))
        indices = np.cumsum(keep) - 1
        result.append((v[keep], indices[f[mask.all(axis=1)]].astype('<u2'), mid, c[keep]))
    return result
