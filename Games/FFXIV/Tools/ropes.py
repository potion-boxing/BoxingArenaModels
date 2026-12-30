"""Static pose options in a rigid prop. Coordinates are in FFXIV model space."""

import runpy
from pathlib import Path

import numpy as np

_shapes = runpy.run_path(str(Path(__file__).resolve().parents[3] / "Common/Tools/rope_shapes.py"))
presets = _shapes["presets"]
bend = _shapes["bend"]


def oriented(v, faces):
    # Split only triangles with a conflicting or ambiguous mean shading normal.
    # Preserve source winding, UVs and all neighbouring normals.
    a, b, c = v[faces.T, :3].astype('f8')
    n = np.cross(b - a, c - a)
    length = np.linalg.norm(n, axis=1)
    assert length.min() > 0
    n /= length[:, None]
    bad = np.sum(n * v[faces, 3:6].mean(1), 1) <= 1e-6
    if not bad.any():
        return v, faces, 0
    corners = v[faces[bad].ravel()].copy()
    corners[:, 3:6] = np.repeat(n[bad], 3, axis=0)
    faces = faces.astype('i4')
    faces[bad] = len(v) + np.arange(len(corners)).reshape(-1, 3)
    return np.vstack((v, corners)), faces, int(bad.sum())


def posed(parts, spans, rings, side, pose):
    result = list(parts)
    for ring in rings:
        for tier in range(5):
            for i, start, end in spans[ring, side, tier]:
                v, faces, mid, colors = result[i]
                if v is parts[i][0]:
                    v = v.copy()
                v[start:end] = bend(v[start:end], ring, side, pose)
                result[i] = v, faces, mid, colors
    return result
