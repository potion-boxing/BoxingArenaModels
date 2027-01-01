"""Export poseable Daz Studio sets from the shared NoLobby GLBs."""

import argparse
import io
import json
import runpy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from PIL import Image
from ropes import handles, record, repair

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME.parents[1]
OUT = GAME / "Builds"
FOCUS = {"Arena": (0, 1, 0), "Training": (-5.65, 1, 14.15), "WeighIn": (0, 0.20, 2.5)}
COUNTS = {"Arena": (1118, 619598), "Training": (71, 289723), "WeighIn": (25, 34616)}


def read_shared(title, source):
    # Use the common converter's in-memory batches before Unity packing.
    decode = runpy.run_path(str(ROOT / "Common/Tools/Unity/skymap.py"))["decode_map"]
    _, provenance, images, normals, batches, _, _, _ = decode(
        title, source_root=source, expected=COUNTS, rigged=True, split_arena=title == "Arena"
    )
    return provenance, images, normals, batches


def transform(title, points):
    # Undo the Unity reflection. Daz Studio is right-handed, Y up, in cm.
    xyz = (points - FOCUS[title]) * (100, 100, -100)
    if title != "WeighIn":
        # The original raised centre stripe and ink can bury toes.
        # Compress just the mark relief above the mat to 0.45–0.65 mm.
        local = xyz.copy()
        if title == "Training":
            local[:, 0] -= np.rint(local[:, 0] / 1130) * 1130
        marks = np.max(np.abs(local[:, [0, 2]]), axis=1) < 121
        marks &= np.any(np.isclose(local[:, 1:2], [0.7, 0.9, 1.3], atol=0.001), axis=1)
        xyz[marks, 1] *= 0.05
    return np.round(xyz, 4)


def make_surface(folder, key, coords, normals, label, source):
    _, img, clamp, cut, tint, metal, smooth, _ = key
    lines = [
        "newmtl " + label,
        "Kd {:.6f} {:.6f} {:.6f}".format(*tint),
        "Ks " + " ".join([str(round(0.04 + metal * 0.35, 4))] * 3),
        "Ns %.3f" % (smooth * 180),
        "d 1",
        "illum 2",
    ]
    info = {"color": "", "opacity": "", "normal": ""}
    if img == -1:
        colors, ids = np.unique(coords, axis=0, return_inverse=True)
        ids = ids.ravel()
        if len(colors) == 1:
            lines[1] = "Kd {:.6f} {:.6f} {:.6f}".format(*tuple(colors[0] / 255))
            coords = np.full((len(ids), 2), 0.5)
        else:
            w = min(128, len(colors))
            h = (len(colors) + w - 1) // w
            table = np.zeros((h * w, 3), dtype="u1")
            table[: len(colors)] = colors
            info["color"] = label + ".png"
            Image.fromarray(table.reshape(h, w, 3)).resize((w * 16, h * 16), Image.Resampling.NEAREST).save(
                folder / info["color"]
            )
            coords = np.column_stack(((ids % w + 0.5) / w, 1 - (ids // w + 0.5) / h))
    else:
        filename = f"source{img:02d}.png"
        if img in normals:
            info["normal"] = filename
        else:
            info["color"] = filename
        if cut:
            info["opacity"] = f"alpha{img:02d}.png"
            with Image.open(io.BytesIO(source[img])) as png:
                png.convert("RGBA").getchannel("A").save(folder / info["opacity"])
        if clamp:
            coords = np.clip(coords, 0.00001, 0.99999)
    for name, field in (("map_Kd", "color"), ("map_d", "opacity")):
        if info[field]:
            lines.append(name + " " + info[field])
    return "\n".join(lines), coords, info


def export(title, root, source):
    meta, images, normals, batches = read_shared(title, source)
    folder = root / title
    folder.mkdir(parents=True, exist_ok=True)
    for i, image in enumerate(images):
        (folder / (f"source{i:02d}.png")).write_bytes(image)
    groups, fixes = {}, 0
    materials, maps, offset, total = [], {}, 0, 0
    basename = "Skyline_" + title
    path = folder / (basename + ".obj")
    with path.open("w", encoding="ascii", newline="\n") as f:
        f.write("# " + meta["project"] + " " + meta["sha256"] + "\nmtllib " + basename + ".mtl\n")
        for i, (key, chunks) in enumerate(batches.items()):
            name = f"{key[0]}_{i:03d}"
            chunks, changed = repair(chunks)
            fixes += changed
            points, normals3d, uv = [np.concatenate(c) for c in list(zip(*chunks))[:3]]
            material, tex, maps[name] = make_surface(folder, key, uv, normals, name, images)
            materials.append(material)
            f.write("g " + key[0] + "\nusemtl " + name + "\n")
            xyz = transform(title, points)
            record(groups, key[0], xyz, offset)
            np.savetxt(f, xyz, fmt="v %.4f %.4f %.4f")
            np.savetxt(f, tex, fmt="vt %.7f %.7f")
            np.savetxt(f, normals3d * (1, 1, -1), fmt="vn %.6f %.6f %.6f")
            for p, _, _, indices in chunks:
                faces = indices.astype(np.int64).reshape(-1, 3)[:, ::-1] + offset + 1
                np.savetxt(f, np.repeat(faces, 3, axis=1), fmt="f %d/%d/%d %d/%d/%d %d/%d/%d")
                total += len(faces)
                offset += len(p)
    assert total == COUNTS[title][1]
    (folder / (basename + ".mtl")).write_text("\n\n".join(materials), encoding="ascii")
    controls = handles(groups)
    assert len(controls) == {"Arena": 48, "Training": 96, "WeighIn": 0}[title]
    print(title, "corrected normals", fixes, "morphs", len(controls) * 2)
    if controls:
        (folder / "ropes.json").write_text(json.dumps(controls, separators=(",", ":")), encoding="ascii")
    meta.update(
        normalRepairs=fixes,
        ropeMorphs=len(controls) * 2,
        vertices=offset,
        triangles=total,
        focus=FOCUS[title],
        maps=maps,
        objSHA256=sha256(path.read_bytes()).hexdigest(),
    )
    (folder / "source.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
    template = (GAME / "Tools/load.dsa").read_text("utf-8-sig")
    (root / (basename + ".dsa")).write_text(
        template.replace("@VERTICES@", str(offset))
        .replace("@TITLE@", title)
        .replace("@MAPS@", json.dumps(maps)),
        encoding="ascii",
    )
    print(title, total, offset, len(maps), flush=True)


def studio_scripts(root):
    """Assemble standalone actions from the controls each action needs."""

    def read(name):
        return (GAME / "Tools" / (name + ".dsa")).read_text("ascii")

    def expand(template, marker, value):
        if template.count(marker) != 1:
            raise ValueError(f"Expected exactly one {marker}")
        return template.replace(marker, value)

    (root / "Ropes_Stop.dsa").write_text(read("stop"), encoding="ascii")
    studio = read("studio")
    live = read("live")
    handles = read("handles")
    contact = read("contact")
    combined = expand(live, "/* @HOOKS@ */", "active, contact")
    groups = (
        (("Scale_1x", "Scale_10x"), ""),
        (
            (
                "Photo_Default",
                "Photo_Training",
                "Photo_Cinematic",
                "Photo_Entrance",
                "Photo_Match",
                "Photo_Off",
                "Photo_Track",
            ),
            read("photo"),
        ),
        (("Ropes_Normal", "Ropes_Free", "Ropes_Save", "Ropes_Load", "Ropes_Reset"), handles + read("pose")),
        (("Ropes_Drag", "Ropes_Fit", "Ropes_Contact"), handles + expand(contact, "// @LIVE@", "")),
        (("Show_LiveContact",), handles + expand(contact, "// @LIVE@", combined)),
    )
    for actions, controls in groups:
        template = expand(studio, "    // @CONTROLS@", controls.rstrip())
        for action in actions:
            script = expand(template, "@ACTION@", action)
            (root / (action + ".dsa")).write_text(script, encoding="ascii")
    (root / "Show_Live.dsa").write_text(expand(live, "/* @HOOKS@ */", ""), encoding="ascii")


def add_guidance(root):
    # Wrap only the outer script so nested cleanup always runs before the dialog.
    wrapper = (GAME / "Tools/guidance.dsa").read_text("ascii")
    for path in root.glob("*.dsa"):
        script = path.read_text("ascii")
        path.write_text(wrapper.replace("@NAME@", path.stem).replace("// @SCRIPT@", script), "ascii")


def show(root):
    # The four fascia screens face out. The four diagonal boards face the ring.
    lines = ["mtllib Screens.mtl", "g Broadcast", "usemtl Feed", "vt 0 0", "vt 1 0", "vt 1 1", "vt 0 1"]
    for i in range(8):
        wall = i >= 4
        theta = (i % 4 + 0.5 * wall) * np.pi / 2
        radial = np.array([np.sin(theta), 0.0, -np.cos(theta)])
        normal = radial * (-1 if wall else 1)
        distance, height, width = (2729, 1142, 1260) if wall else (391, 775, 732)
        center = radial * distance + [0, height, 0] + normal * 2
        right = np.array([normal[2], 0.0, -normal[0]]) * width / 2
        up = np.array([0.0, width * 9 / 32, 0.0])
        for point in (center - right - up, center + right - up, center + right + up, center - right + up):
            lines.append("v {:.6f} {:.6f} {:.6f}".format(*tuple(point)))
        lines.append("f " + " ".join(f"{i * 4 + j}/{j}" for j in range(1, 5)))
    (root / "Arena/Screens.obj").write_text("\n".join(lines) + "\n", encoding="ascii")
    (root / "Arena/Screens.mtl").write_text(
        "newmtl Feed\nKd 1 1 1\nKa 1 1 1\nKs 0 0 0\nd 1\n", encoding="ascii"
    )
    blackout = (GAME / "Tools/ring_only.dsa").read_text("utf-8-sig")
    for label, enabled in (("On", "true"), ("Off", "false")):
        (root / ("RingOnly_" + label + ".dsa")).write_text(
            blackout.replace("@ENABLED@", enabled), encoding="ascii"
        )
    studio_scripts(root)
    template = (GAME / "Tools/show.dsa").read_text("utf-8-sig")
    for action in ("Setup", "Frame", "Animation", "Off"):
        (root / ("Show_" + action + ".dsa")).write_text(
            template.replace("@ACTION@", action), encoding="ascii"
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=ROOT, help="Root containing Common/Models/GLB")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as tmp:
        root = Path(tmp) / "SkylineBoxing"
        for title in FOCUS:
            export(title, root, args.source)
        show(root)
        add_guidance(root)
        package = Path(tmp) / "SkylineBoxing-DAZStudio-Show.zip"
        with ZipFile(package, "w", ZIP_DEFLATED, compresslevel=6) as z:
            z.write(ROOT / "LICENSE", "LICENSE")
            z.write(GAME / "README.md", "README.md")
            for path in sorted(root.rglob("*")):
                if path.is_file():
                    z.write(path, path.relative_to(tmp))
        package.replace(OUT / package.name)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    main()
