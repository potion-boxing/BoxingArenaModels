"""Sparse DAZ morph weights in centimetres. Levels run from bottom to top."""

import numpy as np


def repair(chunks):
    # Split only affected corners. Keep source positions, UVs, original winding
    # and smooth normals on adjacent faces using the same input vertices.
    count = 0
    fixed = []
    for p, n, uv, f in chunks:
        tri = f.astype(np.int64).reshape(-1, 3)
        a, b, c = p[tri].transpose(1, 0, 2)
        face = np.cross(b - a, c - a)
        face /= np.linalg.norm(face, axis=1)[:, None]
        bad = (face * n[tri].mean(1)).sum(1) < -0.1
        if bad.any():
            ids = tri[bad].ravel()
            tri[bad] = len(p) + np.arange(len(ids)).reshape(-1, 3)
            used, index = np.unique(tri.ravel(), return_inverse=True)
            p = np.concatenate((p, p[ids]))[used]
            uv = np.concatenate((uv, uv[ids]))[used]
            n = np.concatenate((n, face[bad].repeat(3, axis=0)))[used]
            f = index.ravel()
            count += int(bad.sum())
        fixed.append((p, n, uv, f))
    return fixed, count


def record(groups, label, xyz, first):
    if not label.startswith('Rope_'):
        return
    _, ring, side, tier = label.split('_')
    side, tier = int(side), int(tier)
    # OBJ space. East training ring is 11.3 m from the west origin.
    x = xyz[:, 0] - (1130 if ring == 'East' else 0)
    run = x if side % 2 else xyz[:, 2]
    # The strap collars follow their own rope. The strip between collars
    # interpolates between adjacent heights so a single slider moves both ends.
    if tier == 4:
        span = (xyz[:, 1] - 40) / 30
        blend = np.floor(span) + np.clip((span % 1 - 0.1) / 0.8, 0, 1)
        level = blend.clip(0, 3)
    else:
        level = np.full(len(xyz), tier)
    groups.setdefault((ring, side), []).append((np.arange(len(xyz)) + first, run, level))


def handles(groups):
    result = []
    for (ring, side), parts in sorted(groups.items()):
        ids, run, level = [np.concatenate(c) for c in zip(*parts)]
        # A tension profile extends to each post. Round the peak over 12 cm.
        for height in range(4):
            vertical = np.maximum(0, 1 - np.abs(level - height))
            for point in (-147, 0, 147):
                d = run - point
                width = np.where(d < 0, 294 + point, 294 - point)
                profile = 1 - (np.hypot(d, 12) - 12) / (np.hypot(width, 12) - 12)
                w = np.round(np.clip(profile, 0, 1) * vertical, 6)
                w[np.abs(run) > 293.99] = 0
                nz = np.flatnonzero(w > 0)
                assert len(nz) > 0 and w.max() > 0.999 and (np.diff(ids) > 0).all()
                result.append([ring, side, height + 1, point, ids[nz].tolist(), w[nz].tolist()])
    return result
