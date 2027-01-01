"""Inspect the delivered ZIP, including each OBJ's physical standing surface."""

import json
from hashlib import sha256
from zipfile import ZipFile

import numpy as np
from build import COUNTS, FOCUS, OUT


def controls(z, base, title, meta, xyz, section):
    if title == "WeighIn":
        assert not meta["ropeMorphs"] and base + "ropes.json" not in z.namelist()
        return
    rows = json.loads(z.read(base + "ropes.json"))
    wanted = ("Main",) if title == "Arena" else ("West", "East")
    keys = {
        (ring, side, tier, mark)
        for ring in wanted
        for side in range(4)
        for tier in range(1, 5)
        for mark in (-147, 0, 147)
    }
    assert len(rows) == len(keys) and len(rows) * 2 == meta["ropeMorphs"]
    for ring, side, tier, point, indices, weights in rows:
        keys.remove((ring, side, tier, point))
        ids, w = np.array(indices), np.array(weights)
        assert ids.min() >= 0 and ids.max() < len(xyz) and (np.diff(ids) > 0).all()
        assert w.min() > 0 and w.max() <= 1 and len(ids) == len(w)
        label = f"Rope_{ring}_{side}_"
        own = section[label + str(tier - 1)]
        ties = section[label + "4"]
        assert set(ids) <= own | ties
        delta = dict(zip(ids, w))
        run = xyz[:, 0] - (1130 if ring == "East" else 0) if side % 2 else xyz[:, 2]
        profile = {}
        for i in own:
            v = round(run[i], 2)
            weight = delta.get(i, 0)
            assert abs(profile.setdefault(v, weight) - weight) < 0.00001
        assert profile[point] > 0.999 and profile[-294] == profile[294] == 0
        ordered = sorted(profile)
        k = ordered.index(point)
        diff = np.diff([profile[x] for x in ordered])
        assert (diff[:k] > 0).all() and (diff[k:] < 0).all()
        for sign in (-1, 1):
            collar = [i for i in ties if run[i] * sign > 0 and abs(xyz[i, 1] - (10 + 30 * tier)) < 3]
            assert collar and all(delta.get(i, 0) > 0 for i in collar)
            # The collar follows the same continuous curve as the rope.
            path = np.interp(run[collar], ordered, [profile[x] for x in ordered])
            assert np.max(abs(path - [delta[i] for i in collar])) < 0.002
    assert not keys


def verify(z, title):
    base = "SkylineBoxing/" + title + "/"
    meta = json.loads(z.read(base + "source.json"))
    loader = z.read("SkylineBoxing/Skyline_" + title + ".dsa").decode("ascii")
    assert "potion-boxing/BoxingArenaModels" == meta["project"]
    assert meta["nodes"] and meta["meshes"] and list(FOCUS[title]) == meta["focus"]
    assert json.dumps(meta["maps"]) in loader
    obj = z.read(base + "Skyline_" + title + ".obj")
    assert sha256(obj).hexdigest() == meta["objSHA256"]
    assert obj.startswith(("# " + meta["project"] + " " + meta["sha256"]).encode())
    mtl = z.read(base + "Skyline_" + title + ".mtl").decode()
    if title == "Arena":
        groups = {m.split("_")[0] for m in meta["maps"]}
        assert groups == {"Ring", "Rope", "Crowd", "Backdrop", "Set", "Ceiling", "Walls"}
        for label, enabled in (("On", "true"), ("Off", "false")):
            script = z.read("SkylineBoxing/RingOnly_" + label + ".dsa").decode("ascii")
            assert "var enable = " + enabled + ";" in script and "@ENABLED@" not in script
    for name, files in meta["maps"].items():
        assert "newmtl " + name in mtl.splitlines()
        for file in files.values():
            if file:
                assert z.getinfo(base + file).file_size > 0
    xyz = np.empty((meta["vertices"], 3))
    faces = np.empty((meta["triangles"], 3), dtype=int)
    normals = np.empty_like(xyz)
    section = {}
    v = t = n = f = 0
    for line in obj.splitlines():
        if line.startswith(b"g "):
            label = line[2:].decode()
        elif line.startswith(b"v "):
            if label.startswith("Rope_"):
                section.setdefault(label, set()).add(v)
            xyz[v] = line.split()[1:]
            v += 1
        elif line.startswith(b"vt "):
            t += 1
        elif line.startswith(b"vn "):
            normals[n] = line.split()[1:]
            n += 1
        elif line.startswith(b"f "):
            idx = [item.split(b"/") for item in line.split()[1:]]
            assert all(a == b == c for a, b, c in idx)
            faces[f] = [a for a, _, _ in idx]
            f += 1
    assert v == t == n == len(xyz) and f == len(faces) == COUNTS[title][1]
    assert faces.min() >= 1 and faces.max() <= v and np.isfinite(xyz).all()
    triangles = xyz[faces - 1]
    a, b, c = triangles.transpose(1, 0, 2)
    axis = np.cross(b - a, c - a)
    lengths = np.linalg.norm(axis, axis=1)
    assert (lengths > 0).all() and np.isfinite(normals).all()
    assert np.allclose(np.linalg.norm(normals, axis=1), 1, atol=0.0001)
    dots = (axis * normals[faces - 1].mean(1)).sum(1) / lengths
    assert (dots >= -0.1).all(), (title, dots.min())
    assert meta["normalRepairs"] == {"Arena": 28, "Training": 38, "WeighIn": 90}[title]
    controls(z, base, title, meta, xyz, section)
    flat = triangles[(np.abs(triangles[:, :, 1]) < 0.001).all(1)]
    x, _, zpos = flat.transpose(2, 0, 1)
    for px in (-15, 0, 15):
        for pz in (-15, 0, 15):
            a, b = x - px, zpos - pz
            sides = a * np.roll(b, 1, 1) - b * np.roll(a, 1, 1)
            assert np.any((sides.min(1) >= -0.001) & (sides.sum(1) > 100))
    print(title, v, f, meta["ropeMorphs"], "morphs", "standing plane at 0 cm, maps and credits present")


def studio_actions(z):
    stop = z.read("SkylineBoxing/Ropes_Stop.dsa").decode("ascii")
    assert "SkylineRopeSession" in stop and "cancelBackgroundProgress(" not in stop
    for path in z.namelist():
        if path.endswith(".dsa"):
            body = z.read(path)
            assert body.count(b"MessageBox.warning(") == 1 and b"@SCRIPT@" not in body

    names = (
        "Scale_1x Scale_10x Photo_Default Photo_Training Photo_Cinematic Photo_Entrance "
        "Photo_Match Photo_Off Photo_Track Ropes_Normal Ropes_Free Ropes_Save Ropes_Load "
        "Ropes_Reset Ropes_Drag Ropes_Fit Ropes_Contact Show_LiveContact"
    ).split()
    for name in names:
        script = z.read("SkylineBoxing/" + name + ".dsa").decode("ascii")
        assert f'var action="{name}"' in script
        for marker in ("@ACTION@", "@CONTROLS@", "@LIVE@", "@HOOKS@"):
            assert marker not in script, (name, marker)
        assert ("new DzSpotLight()" in script) == name.startswith("Photo_")
        assert ("function register(" in script) == (name.startswith("Ropes_") or name == "Show_LiveContact")
        assert ("feed.captureImage()" in script) == (name == "Show_LiveContact")
        assert ("active, contact" in script) == (name == "Show_LiveContact")
    print(len(names), "standalone studio actions")


def broadcast(z):
    base = "SkylineBoxing/"
    for action in ("Setup", "Frame", "Animation", "Off"):
        script = z.read(base + "Show_" + action + ".dsa").decode("ascii")
        assert '@ACTION@' not in script and f'var action = "{action}";' in script
    live = z.read(base + "Show_Live.dsa").decode("ascii")
    assert all(
        token in live
        for token in (
            "getViewport(1)",
            "feed.captureImage()",
            "texture.refresh()",
            "surface.setColorMap(original)",
            "finishBackgroundProgress()",
        )
    )
    assert "setCamera(" not in live and "setLayout(" not in live
    lines = z.read(base + "Arena/Screens.obj").decode().splitlines()
    assert z.read(base + "Arena/Screens.mtl").startswith(b"newmtl Feed")
    points = np.array([line.split()[1:] for line in lines if line.startswith("v ")], float)
    faces = [line.split()[1:] for line in lines if line.startswith("f ")]
    assert len(faces) == 8 and points.shape == (32, 3)
    for i, face in enumerate(faces):
        assert face == [f"{4 * i + j}/{j}" for j in range(1, 5)]
        a, b, c, d = points[4 * i : 4 * i + 4]
        assert np.allclose(d - a, c - b)
        center = (a + c) / 2
        outward = np.dot(np.cross(b - a, d - a), center) > 0
        assert outward == (i < 4)
        expected = (393, 775, 732) if i < 4 else (2727, 1142, 1260)
        assert np.allclose([np.linalg.norm(center[[0, 2]]), center[1], np.linalg.norm(b - a)], expected)
        assert np.isclose(np.linalg.norm(d - a) * 16 / 9, expected[2])
    print("8 aligned 16:9 displays, 5 show scripts")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    with ZipFile(OUT / "SkylineBoxing-DAZStudio-Show.zip") as archive:
        assert archive.testzip() is None
        studio_actions(archive)
        broadcast(archive)
        for stage in FOCUS:
            verify(archive, stage)
