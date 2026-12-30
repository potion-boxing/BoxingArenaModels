"""Native MMD monitor accessory and Arena-only MME controls."""

import math
from pathlib import Path

import numpy as np

BONES = [
    ('BlueLamp', (113.1, 59, -189.1)),
    ('BlueAim', (90, 13, -90)),
    ('RedLamp', (-113.1, 59, 189.1)),
    ('RedAim', (-90, 13, 90)),
]
CAMERA = [('FeedCamera', (0, 28, -51)), ('FeedAim', (0, 10, 0))]
SLIDERS = [side + key for side in ('Blue', 'Red') for key in ('Dim', 'Boost', 'Wide', 'CutR', 'CutG', 'CutB')]


def accessory():
    # Metres above the canvas -> left-handed MMD units. Keep panels on
    # the camera side of each bezel. Winding faces the intended audience.
    vertices, normals, uv, faces = [], [], [], []
    for wall in (False, True):
        radial, height, width = (272.9, 114.2, 126) if wall else (39.1, 77.5, 73.2)
        for corner in range(4):
            angle = math.radians(90 * corner + 45 * wall)
            direction = np.array([math.sin(angle), 0, math.cos(angle)])
            centre = radial * direction + [0, height, 0]
            normal = -direction if wall else direction
            right = np.array([-normal[2], 0, normal[0]])
            i = len(vertices)
            for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                vertices.append(centre + width * (u - 0.5) * right + [0, width * 9 / 16 * (0.5 - v), 0])
                normals.append(normal)
                uv.append((u, v))
            faces.extend(((i, i + 1, i + 2), (i, i + 2, i + 3)))

    def array(items, triangle=False):
        rows = [
            '3;' + ','.join(map(str, row)) if triangle else ';'.join('{:.6f}'.format(x) for x in row)
            for row in items
        ]
        return str(len(rows)) + ';\n' + ';,\n'.join(rows) + ';;\n'

    mesh = array(vertices) + array(faces, True)
    return (
        'xof 0303txt 0032\n// Skyline Boxing / potion-boxing\n'
        'Mesh SkylineScreens {\n' + mesh + 'MeshNormals {\n' + array(normals) + array(faces, True) + '}\n'
        'MeshTextureCoords {\n' + array(uv) + '}\n'
        'MeshMaterialList {\n1;16;' + ','.join(['0'] * 16) + ';\n'
        'Material {\n1.0;1.0;1.0;1.0;;\n1.0;\n0.0;0.0;0.0;;\n0.0;0.0;0.0;;\n'
        'TextureFilename { "screen.bmp"; }\n}\n}\n}\n'
    )


def files():
    # Retain the original accessory and AVI workflow. MME automatically loads
    # the matching .fx for the new accessory; the other shader runs offscreen.
    mesh = accessory()
    panel = mesh.replace('TextureFilename { "screen.bmp"; }', '')
    lights = Path(__file__).with_name('SkylineLights.fx').read_text('ascii')
    return {
        'SkylineScreens.x': mesh.encode('ascii'),
        'SkylineLights.fx': lights.encode('ascii'),
        'SkylineBroadcast.x': panel.encode('ascii'),
        'SkylineBroadcast.fx': Path(__file__).with_name('SkylineBroadcast.fx').read_bytes(),
        'SkylineFeed.fx': ('#define SKYLINE_FEED\n' + lights).encode('ascii'),
    }
