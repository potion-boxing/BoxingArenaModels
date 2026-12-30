"""Align photo sets in the shared decoder's Y-up metre space."""

import numpy as np

FOCUS = {'Arena': (0, 1, 0), 'Training': (-5.65, 1, 14.15), 'WeighIn': (0, 0.20, 2.50)}


def place(title, xyz):
    """Keep the canvas at zero. Compress only the separate central print layers."""
    points = xyz - FOCUS[title]
    if title == 'WeighIn':
        return points
    x, y, z = points.T
    centres = (0, 11.30) if title == 'Training' else (0,)
    for centre in centres:
        inside = (abs(x - centre) < 1.20) & (abs(z) < 1.20)
        # Preserve the ordering of the stripe underside, lettering and stripe top.
        for before, after in ((0.007, 0.0002), (0.009, 0.0005), (0.013, 0.0009)):
            y[inside & np.isclose(y, before, atol=1e-6)] = after
    return points


def reduce_print(title, xyz):
    """Retain world coordinates when the studio shifts the whole set at runtime."""
    if title == 'WeighIn':
        return xyz
    points = xyz.copy()
    points[:, 1] = place(title, xyz)[:, 1] + FOCUS[title][1]
    return points
