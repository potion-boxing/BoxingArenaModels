"""Translation-only PMX rig. Control names fit the 15-byte VMD bone field."""

from struct import pack

import numpy as np
import show

ROPE_VERTEX = np.dtype(
    [('data', '<f4', 8), ('skin', 'u1'), ('bones', '<i4', 2), ('weight', '<f4'), ('edge', '<f4')]
)
KNOTS = np.array([-2.94, -2.05, -1.025, 0.0, 1.025, 2.05, 2.94])
RINGS = {'Arena': {'Main': 0.0}, 'Training': {'West': 0.0, 'East': 11.3}, 'WeighIn': {}}
SIDES = ('+X', '+Z', '-X', '-Z')


class RopeRig:
    def __init__(self, title):
        self.rings = RINGS[title]
        self.bones = [('Root', (0, 0, 0))]
        self.frames = [('Root', [0]), ('Expression', [])]
        self.spans = {}
        for ring, cx in self.rings.items():
            for side, axis in enumerate(SIDES):
                ids = []
                for level in range(4):
                    span = []
                    for point, distance in enumerate(KNOTS[1:-1], 1):
                        fixed = 3.075 if side < 2 else -3.075
                        x, z = (fixed, distance) if side % 2 == 0 else (distance, fixed)
                        pos = (10 * (x + cx), 4 + 3 * level, 10 * z)
                        name = f'{ring}{axis}_{level + 1}_{point}'
                        span.append(len(self.bones))
                        self.bones.append((name, pos))
                    ids.extend(span)
                    self.spans[ring, side, level] = [0, *span, 0]
                self.frames.append((ring + axis, ids))

        self.sliders = []
        if title == 'Arena':
            first = len(self.bones)
            self.bones.extend(show.BONES)
            self.frames.append(('EntranceLights', range(first, len(self.bones))))
            first = len(self.bones)
            self.bones.extend(show.CAMERA)
            self.frames.append(('Broadcast', range(first, len(self.bones))))
            self.sliders = show.SLIDERS
            self.frames[1] = ('Expression', range(len(self.sliders) + 1))

    def bind(self, group, vertices):
        _, ring, side, tier = group.split('_')
        side, tier = int(side), int(tier)
        x, y, z = vertices['data'][:, :3].astype(float).T / 10
        along = z if side % 2 == 0 else x - self.rings[ring]
        if tier < 4:
            # Adjacent handles share a smooth falloff. Posts always follow Root.
            indices = np.array(self.spans[ring, side, tier])
            u = np.interp(np.round(along, 5), KNOTS, np.arange(len(KNOTS)))
            i = np.minimum(u.astype(int), len(KNOTS) - 2)
            frac = u - i
            vertices['bones'] = np.column_stack((indices[i], indices[i + 1]))
            frac = frac * frac * (3 - 2 * frac)
        else:
            # Each wrap follows the matching strand. Stretch only the webbing
            # between the four wraps, without detaching it on large pulls.
            ties = np.array([self.spans[ring, side, k] for k in range(4)])
            h = np.clip((y - 0.4) / 0.3, 0, 3)
            i = np.minimum(h.astype(int), 2)
            frac = np.clip((h - i - 0.18) / 0.64, 0, 1)
            point = np.where(along < 0, 2, 4)
            vertices['bones'] = np.column_stack((ties[i, point], ties[i + 1, point]))
        vertices['weight'] = 1 - frac
        vertices['skin'] = 1  # BDEF2

    def write(self, w, text, groups):
        w(pack('<i', len(self.bones)))
        for i, (name, pos) in enumerate(self.bones):
            # Visible, selectable and translatable. Only Root rotates.
            w(text(name) * 2 + pack('<3fiiH3f', *pos, 0 if i else -1, 0, 28 if i else 30, 0, 1, 0))
        w(pack('<i', len(self.sliders) + int(bool(self.sliders))))
        for name in self.sliders:
            # MME reads the value. A zero vertex delta keeps the base PMX
            # geometry unchanged when the optional effect is absent.
            w(text(name) * 2 + pack('<BBiifff', 4, 1, 1, 0, 0, 0, 0))
        if self.sliders:
            # PMX type 8, multiplicative offsets. Every value interpolates
            # from identity. Keep texture, opacity and outline intact.
            house = [
                (i, 0.018 if g == 'Crowd' else 0.055)
                for i, g in enumerate(groups)
                if g in ('Crowd', 'Set', 'Backdrop', 'Ceiling', 'Walls')
            ]
            assert house and 'Ring' in groups and 'Crowd' in groups
            w(text('RingOnly') * 2 + pack('<BBi', 4, 8, len(house)))
            for i, level in house:
                rgb = (level,) * 3
                w(pack('<iB28f', i, 0, *rgb, 1, *rgb, 1, *rgb, *([1] * 17)))
        w(pack('<i', len(self.frames)))
        for frame, (name, indices) in enumerate(self.frames):
            w(text(name) * 2 + pack('<Bi', int(frame < 2), len(indices)))
            for index in indices:
                w(pack('<Bi', int(frame == 1), index))
        w(pack('<ii', 0, 0))
