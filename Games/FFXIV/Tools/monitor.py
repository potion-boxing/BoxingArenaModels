"""Orbit an offline feed around the exported Arena. The game receives one still."""

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from check_feed import renderer, view
from native import tex
from PIL import Image, ImageTk
from preview import decode


def freeze(src, dest, image):
    with ZipFile(src) as z, ZipFile(dest, 'x', ZIP_DEFLATED, compresslevel=2) as out:
        for key in z.namelist():
            out.writestr(
                key, tex(np.asarray(image.convert('RGBA'))) if key == 'screens/3.tex' else z.read(key)
            )


def monitor(src, dim):
    import tkinter as tk
    from tkinter import filedialog

    with ZipFile(src) as z:
        draw, read, feed, main, ctx, _panels, _vertices = renderer(
            *decode(z, 'Arena', dim), marker_enabled=False
        )
    root = tk.Tk()
    root.title('Skyline   /   Offline Arena monitor')
    root.configure(bg='#111b29')
    panel = tk.Label(root, bg='#111b29')
    panel.pack()
    orbit = tk.BooleanVar(value=True)
    knobs = []
    for name, lo, hi, start in [
        ('Angle', -180, 180, 35),
        ('Distance', 1, 24, 6),
        ('Height', 0.3, 12, 2.25),
        ('Field of view', 15, 95, 45),
    ]:
        bar = tk.Scale(
            root,
            from_=lo,
            to=hi,
            resolution=0.1,
            orient='horizontal',
            label=name,
            bg='#111b29',
            fg='white',
            troughcolor='#344964',
            highlightthickness=0,
        )
        bar.set(start)
        bar.pack(fill='x')
        knobs.append(bar)

    def save():
        name = filedialog.asksaveasfilename(defaultextension='.pmp', initialfile='Skyline-Monitor.pmp')
        if name:
            try:
                if Path(name).suffix.lower() != '.pmp':
                    raise ValueError('Use .pmp')
                freeze(src, name, panel.feed)
                status.set('Saved. Select Custom under Screens and respawn.')
            except Exception as exc:  # noqa: BLE001 - surface Tk callback failures in the status line.
                status.set(str(exc))

    status = tk.StringVar(value='Top: separate camera   /   Bottom: board in the offline preview')
    tk.Label(root, textvariable=status, bg='#111b29', fg='#89e7f3').pack()
    tk.Checkbutton(root, text='Orbit', variable=orbit).pack(side='left')
    tk.Button(root, text='Save still to new PMP', command=save).pack(side='right')
    observer = view((0, 6, 11), (0, 7.75, 3.91), 39)

    def tick():
        angle, r, h, fov = [b.get() for b in knobs]
        t = np.radians(angle)
        draw(feed, view((r * np.sin(t), h, r * np.cos(t)), (0, 1, 0), fov), 0, False)
        draw(main, observer, 0, True)
        panel.feed = Image.fromarray(read(feed))
        frame = Image.fromarray(np.vstack((read(feed), read(main)))).resize((480, 540))
        panel.photo = ImageTk.PhotoImage(frame)
        panel.configure(image=panel.photo)
        if orbit.get():
            knobs[0].set(angle + 0.6 if angle < 179.4 else -180)
        root.after(50, tick)

    tick()
    root.mainloop()
    ctx.release()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        'pmp', type=Path, nargs='?', default=Path(__file__).with_name('SkylineBoxing-FFXIV-Arena.pmp')
    )
    parser.add_argument('--dim', action='store_true')
    args = parser.parse_args()
    monitor(args.pmp, args.dim)
