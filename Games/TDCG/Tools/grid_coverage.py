"""Check horizontal coverage above the XP5 grid in exported TSO files."""

import numpy as np
from build import OUT, RECORD, read, string

# Interior sample bounds in metres, relative to the posing origin (TSO X,Z).
BOUNDS = {
    'Arena': (-25.5, 25.75, -25.5, 25.75),
    'Training': (-6.25, 17.75, -6.75, 23.25),
    'WeighIn': (-7.75, 8, -2.25, 7.5),
}


def strip_points(path):
    with path.open('rb') as f:
        assert f.read(4) == b'TSO1'
        for _ in range(read(f, 'i')[0]):
            string(f)
        f.seek(64 * read(f, 'i')[0], 1)
        for _ in range(read(f, 'i')[0]):
            string(f)
            string(f)
            f.seek(int(np.prod(read(f, '3i'))), 1)
        for fields in (1, 2):
            for _ in range(read(f, 'i')[0]):
                for _ in range(fields):
                    string(f)
                for _ in range(read(f, 'i')[0]):
                    string(f)
        for _ in range(read(f, 'i')[0]):
            string(f)
            f.read(64)
            n = read(f, '6i')[-1]
            pts = np.frombuffer(f.read(n * RECORD.itemsize), RECORD)['data'][:, :3]
            yield pts
        assert not f.read(1)


def surfaces(path):
    for pts in strip_points(path):
        a, b, c = pts[:-2], pts[1:-1], pts[2:]
        area = np.abs(np.cross(b - a, c - a)[:, 1])
        horizontal = (np.abs(a[:, 1] - b[:, 1]) < 0.001) & (np.abs(a[:, 1] - c[:, 1]) < 0.001)
        mask = horizontal & (area > 0.01)
        yield from np.stack([a[mask], b[mask], c[mask]], axis=1)


def coverage(title, path, scale):
    left, right, front, back = BOUNDS[title]
    x, z = np.meshgrid(np.arange(left, right, 0.25), np.arange(front, back, 0.25))
    covered = np.zeros(x.shape, bool)
    for tri in surfaces(path):
        u, y, v = tri.T / scale
        if not 0.001 < y[0] < 0.02 or max(u) < left or min(u) > right or max(v) < front or min(v) > back:
            continue
        sides = np.array([(x - u[k]) * (v[k - 1] - v[k]) - (z - v[k]) * (u[k - 1] - u[k]) for k in range(3)])
        covered |= (sides.min(0) >= -1e-5) | (sides.max(0) <= 1e-5)
    # The arena perimeter has diagonal corners outside the seating bowl.
    if title == 'Arena':
        interior = abs(x) + abs(z) <= 39
        covered, x, z = covered[interior], x[interior], z[interior]
    if not covered.all():
        raise ValueError(
            f'{title}: {np.sum(~covered)} uncovered samples near {x[~covered][0]}, {z[~covered][0]}'
        )
    print(title, 'grid samples covered', covered.size)


if __name__ == '__main__':
    for name in BOUNDS:
        coverage(name, OUT / f'Skyline_{name}.tso', 10)


def check_standing(title, path, scale):
    # Intersect the finished TSO strips, including the print above the canvas.
    for cx in (0, 11.3) if title == 'Training' else (0,):
        x, z = np.meshgrid(cx + np.array([-0.25, -0.12, 0, 0.12, 0.25]), [-0.15, 0, 0.15])
        if title == 'WeighIn':
            # Include the four coloured markers in front of the photo wall.
            x = np.r_[x.ravel(), -0.55, -0.55, 0.55, 0.55]
            z = np.r_[z.ravel(), 0.10, 0.40, 0.10, 0.40]
        base = np.zeros(x.shape, bool)
        top = np.full(x.shape, -np.inf)
        for tri in surfaces(path):
            u, y, v = tri.T / scale
            if abs(y[0]) > 0.3 or max(u) < cx - 0.6 or min(u) > cx + 0.6 or max(v) < -0.15 or min(v) > 0.45:
                continue
            sides = np.array(
                [(x - u[k]) * (v[k - 1] - v[k]) - (z - v[k]) * (u[k - 1] - u[k]) for k in range(3)]
            )
            hit = (sides.min(0) >= -1e-5) | (sides.max(0) <= 1e-5)
            if abs(y[0]) < 1e-5:
                base |= hit
            top[hit] = np.maximum(top[hit], y[0])
        if not base.all() or (np.abs(top) > 0.001).any():
            raise ValueError(f'{title} at {cx}: missing ground or raised surface {top}')
        print(title, cx, 'standing probes', top.size, 'max relief (m)', top.max())
