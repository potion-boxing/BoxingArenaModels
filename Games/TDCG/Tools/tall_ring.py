"""XP5 tall set. Keep the canvas and platform geometry untouched."""

import numpy as np

# Rope centre intervals from the supplied 16 + 12 + 12 + 12 inch diagram.
SOURCE = np.array([0.4, 0.7, 1.0, 1.3])
TARGET = 1.60 * np.array([16.0, 28.0, 40.0, 52.0]) / 52.0


def raise_hardware(title, points):
    if title not in ('Arena', 'Training'):
        return
    x, y, z = points.T
    # Focus-relative metres before TSO handedness conversion.
    for cx in (0.0, 11.30) if title == 'Training' else (0.0,):
        radial = np.maximum(abs(x - cx), abs(z))
        mask = (radial >= 2.70) & (radial <= 3.65) & (y > 0.15) & (y < 1.55)
        if not mask.any():
            continue
        # Translate each rope cross-section, buckle and collar rigidly.
        # Only the long vertical runs between levels stretch. The end caps
        # of the corner pads keep their original radius.
        tier = np.argmin(abs(y[mask, None] - SOURCE), axis=1)
        y[mask] += (TARGET - SOURCE)[tier]


def check_hardware(title, path, scale, tall=True):
    from grid_coverage import strip_points

    points = []
    for pts in strip_points(path):
        v = pts / scale
        points.append(v[(v[:, 1] > 0.2) & (v[:, 1] < 1.85)])
    x, y, z = np.concatenate(points).T
    for cx in (0.0, 11.30) if title == 'Training' else (0.0,):
        for dx, dz in ((x - cx, z), (z, x - cx)):
            for sign in (-1, 1):
                mask = (np.abs(dx * sign - 3.075) < 0.04) & (np.abs(dz) < 0.55)
                for centre in TARGET if tall else SOURCE:
                    h = y[mask & (abs(y - centre) < 0.1)]
                    assert len(h) and np.allclose(
                        [h.min(), h.max()], centre + np.array([-0.025, 0.025]), atol=0.0001
                    ), (title, cx, centre, h)
        for sx in (-1, 1):
            for sz in (-1, 1):
                X, Z = (x - cx) * sx, z * sz
                pad = y[(X > 2.74) & (X < 3.14) & (Z > 2.74) & (Z < 3.14)]
                post = y[(X > 3.4) & (X < 3.65) & (Z > 3.4) & (Z < 3.65)]
                assert (
                    abs(pad.max() - (1.67 if tall else 1.37)) < 0.001
                    and abs(post.max() - (1.78 if tall else 1.48)) < 0.001
                )
        print(title, cx, '16 ropes and four corners verified')
