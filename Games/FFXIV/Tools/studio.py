"""Offline GPose prop editor. No game process or Penumbra installation required."""

import json
from pathlib import Path
from struct import unpack_from
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import native
import numpy as np
import show

LOOK = {
    'Default': (1, 1, 1),
    'Match': (1.16, 1.14, 1.1),
    'Entrance': (0.88, 0.81, 1.1),
    'Training': (1.26, 1.26, 1.26),
    'Cinematic': (1.04, 0.88, 0.75),
}
RINGS = {269: ['Main'], 268: ['West', 'East'], 267: []}
SIDES = ('+X', '-Z', '-X', '+Z')
POSE = 'group_001_rope_pose.json'


def decode(raw):
    stack, _, count, nm, vo, io = unpack_from('<IIHHI8xI', raw, 4)
    start = 76 + stack
    names = raw[start : start + unpack_from('<I', raw, start - 4)[0]]
    meshes = start + len(names) + 236
    materials = []
    for i in range(nm):
        (off,) = unpack_from('<I', raw, meshes + count * 52 + i * 4)
        materials.append(names[off + 1 : names.index(0, off)].decode('ascii'))
    parts = []
    for i in range(count):
        n, size, mid, first, off = unpack_from('<H2xIH6xII', raw, meshes + i * 36)
        b = np.frombuffer(raw, 'u1', n * 40, vo + off).reshape(n, 40)
        v = np.column_stack((b[:, :24].view('<f4'), b[:, 32:36].view('<f2')))
        faces = np.frombuffer(raw, '<u2', size, io + first * 2).reshape(-1, 3)
        parts.append((v, faces, mid, b[:, 28:32]))
    return parts, materials


def warp(v, ring, side, tier, controls):
    axis = 0 if side % 2 == 0 else 2
    along = 2 - axis
    sign = (1, -1, -1, 1)[side]
    s = v[:, along].astype(float) - (11.30 if ring == 'East' and along == 0 else 0)
    y = v[:, 1].astype(float)
    # Ties interpolate both neighbouring ropes at their own longitudinal position.
    d = np.zeros((len(s), 2))
    ds, dh = d.copy(), d.copy()
    for level, (center, out, up) in enumerate(controls):
        if tier != 4 and tier != level:
            continue
        half = np.where(s < center, 2.94 + center, 2.94 - center)
        q = (s - center) / half
        weight = np.maximum(0, 1 - abs(q))
        slope = -np.sign(q) / half
        if tier == 4:
            t = (y - 0.4) / 0.30
            a = np.clip(t, 0, 3) - level
            h = np.maximum(0, 1 - abs(a))
            derivative = np.where((abs(a) < 1) & (t > 0) & (t < 3), -np.sign(a) / 0.30, 0)
        else:
            h, derivative = 1, 0
        delta = np.array([sign * out, up])
        d += (weight * h)[:, None] * delta
        ds += (slope * h)[:, None] * delta
        dh += (weight * derivative)[:, None] * delta
    v[:, axis] += d[:, 0]
    v[:, 1] += d[:, 1]
    # Use transformed tangents even when a tie flips over in Free mode.
    nx, ny, nz = v[:, axis + 3].copy(), v[:, 4].copy(), v[:, along + 3].copy()
    det = 1 + dh[:, 1]
    v[:, axis + 3] = nx * det
    v[:, 4] = ny - nx * dh[:, 0]
    v[:, along + 3] = nz * det - v[:, axis + 3] * ds[:, 0] - v[:, 4] * ds[:, 1]
    length = np.linalg.norm(v[:, 3:6], axis=1)
    if length.min() < 1e-6:
        raise ValueError('Two ropes overlap exactly. Adjust their heights.')
    v[:, 3:6] /= length[:, None]


def validate(meta, state):
    if state['body'] != meta['body'] or state['look'] not in LOOK:
        raise ValueError('Choose a pose for this map.')
    for key, rows in state['ropes'].items():
        ring, side = key.split('/')
        if ring not in RINGS[meta['body']] or side not in SIDES:
            raise ValueError('Unknown ring or side')
        a = np.asarray(rows, float)
        if np.asarray(rows).dtype.kind not in 'if' or a.shape != (4, 3) or not np.all(abs(a) <= [2.75, 2, 2]):
            raise ValueError('Invalid rope positions')
    if state['aim'] is not None:
        a = np.asarray(state['aim'], float)
        if (
            np.asarray(state['aim']).dtype.kind not in 'if'
            or a.shape != (2,)
            or not np.all(abs(a) <= 3)
            or meta['body'] != 269
        ):
            raise ValueError('Aim outside ring')


def export(src, dest, state):
    with ZipFile(src) as z, TemporaryDirectory(dir=dest.parent) as tmp:
        path = Path(tmp) / 'Custom.pmp'
        meta = json.loads(z.read('SkylineSource.json'))
        validate(meta, state)
        changes = {}
        info = json.loads(z.read('meta.json'))
        info['Name'] += ' (Studio)'
        changes['meta.json'] = info
        if meta['ropeSpans']:
            group = json.loads(z.read(POSE))
            target, base = next(iter(group['Options'][0]['Files'].items()))
            parts, mats = decode(z.read(base))
            for ring, side, tier, ranges in meta['ropeSpans']:
                controls = state['ropes'].get(ring + '/' + SIDES[side])
                if controls:
                    for i, start, end in ranges:
                        warp(parts[i][0][start:end], ring, side, tier, controls)
            if state['aim'] is not None:
                parts[-2] = show.beams(state['aim']).part(parts[-2][2])
            custom = 'poses/studio/' + Path(base).name
            changes[custom] = native.mdl(parts, mats)
            group['DefaultSettings'] = len(group['Options'])
            group['Options'].append(dict(group['Options'][0], Name='Studio', Files={target: custom}))
            changes[POSE] = group
            meta['ropeOptions'].append('Studio')
        meta['studio'] = state
        changes['SkylineSource.json'] = meta
        if state['look'] != 'Default':
            for gamepath in meta['diffusePaths']:
                for prefix in ('files/', 'blackout/'):
                    key = prefix + Path(gamepath).name
                    if key in z.namelist():
                        raw = bytearray(z.read(key))
                        rgb = np.frombuffer(raw, 'u1', offset=80).reshape(-1, 4)[:, :3]
                        for ch, factor in enumerate(reversed(LOOK[state['look']])):
                            lut = np.rint(np.arange(256) * factor).clip(0, 255).astype('u1')
                            rgb[:, ch] = lut[rgb[:, ch]]
                        changes[key] = raw
        with ZipFile(path, 'w', ZIP_DEFLATED, compresslevel=2) as out:
            for name in z.namelist():
                if name not in changes:
                    out.writestr(name, z.read(name))
            for name, data in changes.items():
                out.writestr(name, json.dumps(data, indent=2).encode() if isinstance(data, dict) else data)
        with ZipFile(path) as check:
            if check.testzip():
                raise ValueError('Archive failed CRC')
        # Publish only a complete archive and never overwrite the input.
        import shutil

        with dest.open('xb') as output, path.open('rb') as source:
            shutil.copyfileobj(source, output)


def contact(height, position, distance, radius):
    """Fit the four rows to a spherical pose marker at a known signed depth."""
    rows = []
    for y in (0.4, 0.7, 1.0, 1.3):
        reach = (radius + 0.022) ** 2 - (height - y) ** 2
        push = max(0, np.sqrt(reach) - distance) if reach > 0 else 0
        rows.append([position, float(min(2, push)), 0])
    return rows


class Studio:
    def __init__(self, root):
        import tkinter as tk
        from tkinter import ttk

        self.root = root
        self.history = []
        self.drag = None
        self.src = None
        self.state = None
        root.title('Skyline Boxing   /   GPose Studio')
        root.configure(bg='#111b29')
        self.status = tk.StringVar(value='Open an original Skyline PMP to begin.')
        self.free = tk.BooleanVar()
        bar = tk.Frame(root, bg='#111b29')
        bar.pack(fill='x', padx=14, pady=12)
        for label, fn in [
            ('Open PMP', self.open),
            ('Load pose', self.load),
            ('Save pose', self.save),
            ('Undo', self.undo),
            ('Reset side', self.reset),
            ('Export new PMP', self.write),
        ]:
            ttk.Button(bar, text=label, command=lambda f=fn: self.run(f)).pack(side='left', padx=3)
        opts = tk.Frame(root, bg='#111b29')
        opts.pack(fill='x', padx=14)

        def choice(label, options):
            tk.Label(opts, text=label, bg='#111b29', fg='white').pack(side='left', padx=6)
            box = ttk.Combobox(opts, width=11, values=options, state='readonly')
            box.current(0)
            box.pack(side='left')
            box.bind('<<ComboboxSelected>>', self.update)
            return box

        self.ring = choice('Ring', ['—'])
        self.side = choice('Side', SIDES)
        self.look = choice('Look', list(LOOK))
        tk.Checkbutton(
            opts, text='Free', variable=self.free, bg='#111b29', fg='white', selectcolor='#111b29'
        ).pack(side='left', padx=12)
        self.view = tk.Canvas(root, width=680, height=340, bg='#192a40', highlightthickness=0)
        self.view.pack(padx=16, pady=12)
        self.view.bind('<ButtonPress-1>', self.start)
        self.view.bind('<B1-Motion>', self.move)
        self.view.bind('<ButtonRelease-1>', self.finish)
        line = tk.Frame(root, bg='#111b29')
        line.pack(padx=14)
        for label, fn in [
            ('Fit contact marker', self.fit),
            ('Aim arena lights', self.aim),
            ('Restore lights', self.clear),
        ]:
            ttk.Button(line, text=label, command=lambda f=fn: self.run(f)).pack(side='left', padx=6)
        tk.Label(root, textvariable=self.status, wraplength=665, bg='#111b29', fg='#7ee8ee').pack(pady=10)
        self.draw()

    def run(self, fn):
        try:
            if fn != self.open and not self.src:
                raise ValueError('Open an original PMP first.')
            fn()
        except Exception as e:  # noqa: BLE001 - surface Tk callback failures in the status line.
            self.status.set('Error — ' + str(e))

    def open(self):
        from tkinter.filedialog import askopenfilename

        path = askopenfilename(filetypes=[('Skyline PMP', '*.pmp')])
        if not path:
            return
        with ZipFile(path) as z:
            meta = json.loads(z.read('SkylineSource.json'))
        if 'studio' in meta or 'ropeSpans' not in meta or 'diffusePaths' not in meta:
            raise ValueError('Use the original PMP included with this editor.')
        body = meta['body']
        self.ring.configure(values=RINGS[body] or ['—'])
        self.ring.current(0)
        self.look.current(0)
        self.side.current(0)
        self.state = {'body': body, 'look': 'Default', 'ropes': {}, 'aim': None}
        self.drag = None
        self.history.clear()
        self.meta, self.src = meta, Path(path)
        self.status.set(self.src.name + '   /   Static export only')
        self.draw()

    def push(self):
        self.history.append(json.dumps(self.state))
        self.history = self.history[-50:]

    def undo(self):
        if self.history:
            self.state = json.loads(self.history.pop())
            self.look.set(self.state['look'])
            self.draw()

    def update(self, event):
        if self.src and self.state['look'] != self.look.get():
            self.push()
            self.state['look'] = self.look.get()
        self.draw()

    def key(self):
        return self.ring.get() + '/' + self.side.get()

    def rows(self):
        return self.state['ropes'].get(self.key(), [[0.0, 0.0, 0.0] for _ in range(4)])

    def reset(self):
        self.push()
        self.state['ropes'].pop(self.key(), None)
        self.draw()

    def draw(self):
        c = self.view
        c.delete('all')
        if not self.src or not RINGS[self.state['body']]:
            c.create_text(340, 170, fill='white', text='Weigh-In  /  Look only' if self.src else 'Open PMP')
            return
        c.create_text(
            340,
            18,
            fill='#a2c5df',
            text='Drag up / down for height     •     Left pulls in, right pushes out',
        )
        for x in (46, 634):
            c.create_line(x, 48, x, 292, width=8, fill='#708798')
        for i, (s, out, up) in enumerate(self.rows()):
            y = 240 - i * 50
            x = 340 + s * 100
            yy = np.clip(y - up * 125, 36, 286)
            color = ('white', '#579cff', 'white', '#ff6666')[i]
            c.create_line(46, y, x, yy, 634, y, fill=color, width=4)
            c.create_oval(x - 6, yy - 6, x + 6, yy + 6, fill='#ffc04b')
            c.create_text(90 + i * 166, 312, text=f'{i + 1}   {out:+.2f} / {up:+.2f} m', fill=color)
        aim = self.state['aim']
        c.create_text(
            340,
            331,
            fill='#7ee8ee',
            text=f'Aim X/Z   {aim}' if aim else 'Outward / height   •   Preview clips at panel edges',
        )

    def start(self, e):
        if not self.src or not RINGS[self.state['body']] or not 46 < e.x < 634:
            return
        hit = []
        for i, (s, _out, up) in enumerate(self.rows()):
            mid = 340 + s * 100
            y = 240 - i * 50
            weight = min((e.x - 46) / (mid - 46), (634 - e.x) / (634 - mid))
            hit.append(abs(e.y - (y + weight * (np.clip(y - up * 125, 36, 286) - y))))
        if min(hit) < 14:
            self.drag = (e.x, e.y, hit.index(min(hit)), self.rows())

    def move(self, e):
        if self.drag is None:
            return
        x, y, i, initial = self.drag
        if initial is not None:
            self.push()
            self.state['ropes'][self.key()] = [r[:] for r in initial]
            self.origin = initial[i]
            self.drag = x, y, i, None
        _s, out, up = self.origin
        horizontal, vertical = (2, 2) if self.free.get() else (0.48, 0.13)
        self.rows()[i] = [
            max(-2.75, min(2.75, (x - 340) / 100)),
            max(-horizontal, min(horizontal, out + (e.x - x) / 125)),
            max(-vertical, min(vertical, up + (y - e.y) / 125)),
        ]
        self.draw()

    def finish(self, e):
        self.drag = None

    def ask(self, question, ranges):
        from tkinter.simpledialog import askstring

        value = askstring('Metres', question, parent=self.root)
        if value is None:
            return
        a = list(map(float, value.replace(',', ' ').split()))
        if len(a) != len(ranges) or not all(lo <= v <= hi for v, (lo, hi) in zip(a, ranges)):
            raise ValueError('Expected values within ' + str(ranges))
        self.push()
        return a

    def fit(self):
        if not RINGS[self.state['body']]:
            raise ValueError('This map has no ropes.')
        a = self.ask(
            'Height, along rope, distance inside ring, radius (m)\nExample: 1.2  0  0.08  0.30',
            [(0, 3), (-2.75, 2.75), (0, 3), (0.01, 1)],
        )
        if a:
            self.state['ropes'][self.key()] = contact(*a)
            self.draw()

    def aim(self):
        if self.state['body'] != 269:
            raise ValueError('Arena only')
        a = self.ask('Championship lights — enter X and Z (-3 to 3 m)', [(-3, 3)] * 2)
        if a:
            self.state['aim'] = a
            self.draw()

    def clear(self):
        self.push()
        self.state['aim'] = None
        self.draw()

    def save(self):
        from tkinter.filedialog import asksaveasfilename

        name = asksaveasfilename(defaultextension='.json', filetypes=[('Studio pose', '*.json')])
        if name:
            if Path(name).suffix.lower() != '.json':
                raise ValueError('Use .json')
            Path(name).write_text(json.dumps(self.state, indent=2), encoding='utf8')
            self.status.set('Saved ' + name)

    def load(self):
        from tkinter.filedialog import askopenfilename

        name = askopenfilename(filetypes=[('Studio pose', '*.json')])
        if name:
            state = json.loads(Path(name).read_text('utf8'))
            validate(self.meta, state)
            self.push()
            self.state = state
            self.look.set(state['look'])
            self.draw()

    def write(self):
        from tkinter.filedialog import asksaveasfilename

        name = asksaveasfilename(defaultextension='.pmp', initialfile=self.src.stem + '-Studio.pmp')
        if name:
            if Path(name).exists() or Path(name).suffix.lower() != '.pmp':
                raise ValueError('Choose a new .pmp name.')
            self.status.set('Exporting…')
            self.root.update_idletasks()
            export(self.src, Path(name), self.state)
            self.status.set('Saved ' + name)


if __name__ == '__main__':
    import tkinter as tk

    window = tk.Tk()
    Studio(window)
    window.mainloop()
