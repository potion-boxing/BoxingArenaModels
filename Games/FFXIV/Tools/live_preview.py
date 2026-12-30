"""Offline proof: C# solver output, actual PMP stage and unit rods, synthetic contacts."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import studio
from check_feed import renderer, view
from PIL import Image, ImageDraw, ImageFont
from preview import decode


def run(pmp, source, out):
    with ZipFile(pmp) as z:
        draw, read, _feed, main, ctx, _, _ = renderer(*decode(z, 'Arena', False), marker_enabled=False)
        rods = {}
        for i in (263, 264, 265):
            ((v, faces, _, _),) = studio.decode(z.read(f'live/w9001b{i:04d}.mdl'))[0]
            color = np.frombuffer(z.read(f'live/w9001b{i:04d}_skyrod_d.tex'), 'u1', 3, 80)[::-1] / 255.0
            rods[i] = v[faces.ravel(), :6], color
    program = ctx.program(
        vertex_shader="""#version 330
    uniform mat4 camera;
    in vec3 p;
    in vec3 n;
    in vec3 rgb;
    out vec3 c;
    void main(){
        gl_Position=camera*vec4(p,1);
        c=rgb*(0.60+0.56*max(dot(normalize(n),normalize(vec3(-1,0.7,0.25))),0.));
    }""",
        fragment_shader="""#version 330
    in vec3 c;
    out vec4 pixel;
    void main(){pixel=vec4(c,1);}
    """,
    )
    vbo = ctx.buffer(reserve=2000000, dynamic=True)
    obj = ctx.vertex_array(program, [(vbo, '3f 3f 3f', 'p', 'n', 'rgb')])
    vp = view((2.32, 2.37, 2.75), (3.08, 0.84, 0.32), 39)
    program['camera'].write(vp)
    u, v = np.mgrid[0 : np.pi : 15j, 0 : 2 * np.pi : 25j]
    unit = np.stack((np.sin(u) * np.cos(v), np.cos(u), np.sin(u) * np.sin(v)), axis=2)
    sphere = np.stack(
        [unit[:-1, :-1], unit[1:, :-1], unit[1:, 1:], unit[1:, 1:], unit[:-1, 1:], unit[:-1, :-1]], axis=2
    ).reshape(-1, 3)
    result = []
    for frame, rods_for_frame in enumerate(json.loads(source.read_text())):
        if frame % 2:
            continue
        draw(main, vp, 0, False)
        chunks = []
        for code, *row in rods_for_frame:
            a, b, w = np.array(row[:3]), np.array(row[3:6]), row[-1]
            v, color = rods[code]
            length = np.linalg.norm(b - a)
            axis = (b - a) / length
            tangent = np.cross([1, 0, 0] if abs(axis[0]) < 0.95 else [0, 0, 1], axis)
            tangent /= np.linalg.norm(tangent)
            rot = np.stack((tangent, axis, np.cross(tangent, axis)))
            pos = (v[:, :3] * [w, length + 0.009 * w, w]) @ rot + (a + b) / 2
            chunks.append(np.column_stack((pos, v[:, 3:] @ rot, np.tile(color, (len(v), 1)))))
        if frame < 70:
            for y, z, r in [(0.4, 0.5, 0.07), (0.7, 0.4, 0.1), (1, 0.35, 0.14), (1.3, 0.3, 0.16)]:
                pos = sphere * r + [2.78 + 0.36 * min(1, frame / 40), y, z]
                chunks.append(np.column_stack((pos, sphere, np.tile([0.1, 0.92, 0.86], (len(pos), 1)))))
        data = np.vstack(chunks).astype('f4')
        vbo.write(data.tobytes())
        obj.render(vertices=len(data))
        im = Image.fromarray(read(main))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 768, 32), fill='#0f1826')
        d.text(
            (14, 8), 'SKYLINE   /   OFFLINE CONTACT TEST', fill='white', font=ImageFont.load_default(size=15)
        )
        phase = 'APPROACH' if frame < 16 else 'CONTACT' if frame < 70 else 'RELEASE'
        d.text((653, 8), phase, fill='#32efdc', font=ImageFont.load_default(size=15))
        result.append(im)
    assert np.mean(np.asarray(result[22]) != np.asarray(result[-1])) > 0.005
    result[22].save(out.with_suffix('.png'))
    result[0].save(out, save_all=True, append_images=result[1:], duration=70, loop=0, disposal=2)
    ctx.release()


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
