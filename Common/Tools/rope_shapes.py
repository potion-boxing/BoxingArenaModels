"""Static rope pose names and deformation shared by XP5 and GPose."""

import numpy as np


def presets(title):
    yield 'Straight', (), 0, 'rest'
    if title == 'WeighIn':
        return
    rings = ('Main',) if title == 'Arena' else ('West', 'East')
    for ring in rings:
        label = '' if ring == 'Main' else ring + ' - '
        for side, direction in enumerate(('+X', '-Z', '-X', '+Z')):
            yield label + 'Lean ' + direction, (ring,), side, 'lean'
        yield label + 'Press down +Z', (ring,), 3, 'press'
    if len(rings) == 2:
        yield 'Both - Lean +Z', rings, 3, 'lean'
        yield 'Both - Press down +Z', rings, 3, 'press'


def bend(v, ring, side, pose, heights=(0.40, 1.30)):
    # All ropes and their vertical ties undergo the same differentiable warp.
    # Clip at the fixed attachments. Smooth the peak of a tensioned tent curve.
    out = v.copy()
    normal = 0 if side % 2 == 0 else 2
    along = 2 - normal
    sign = (1, -1, -1, 1)[side]
    s = v[:, along].astype('f8') - (11.30 if ring == 'East' and along == 0 else 0)
    assert abs(s).max() < 2.941
    y = v[:, 1].astype('f8')
    a = 0.34
    d = np.hypot(s, a)
    span = np.hypot(2.94, a) - a
    weight = np.maximum(1 - (d - a) / span, 0)
    slope = -s / (d * span)
    bottom, top = heights
    t = np.clip((y - bottom) / (top - bottom), 0, 1)
    # Top ropes move furthest. Compress height only in the press preset.
    t0, dt = (0.18, 0.82) if pose == 'lean' else (0.06, 0.94)
    f = t0 + dt * t * t * (3 - 2 * t)
    df = dt * 6 * t * (1 - t) / (top - bottom)
    dx, dy = (0.43 * sign, -0.045) if pose == 'lean' else (0.11 * sign, -0.24)
    out[:, normal] += dx * weight * f
    out[:, 1] += dy * weight * f
    # Inverse-transpose of I + displacement * gradient(weight*f)^T.
    det = 1 + dy * weight * df
    assert det.min() > 0.60
    correction = (dx * v[:, normal + 3] + dy * v[:, 4]) / det
    out[:, along + 3] -= correction * slope * f
    out[:, 4] -= correction * weight * df
    out[:, 3:6] /= np.linalg.norm(out[:, 3:6], axis=1, keepdims=True)
    anchors = abs(s) >= 2.93999
    assert np.allclose(out[anchors, :3], v[anchors, :3], atol=1e-6)
    return out
