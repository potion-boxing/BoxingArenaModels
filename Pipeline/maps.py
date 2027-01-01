"""Stage alternate venue sets without modifying the original models or exporters."""

import hashlib
import json
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = "SkylineBoxing"
SLOTS = ("Arena", "Training", "WeighIn")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def folder(name):
    if (
        not re.fullmatch(r"[A-Z][A-Za-z0-9_]{0,47}", name)
        or name.upper() in {"CON", "PRN", "AUX", "NUL", "SKYLINE", "VENUES", "POTIONVENUES", "VENUECATALOG"}
        or re.fullmatch(r"(COM|LPT)[0-9]", name.upper())
        or name.lower() == DEFAULT.lower()
        and name != DEFAULT
    ):
        raise ValueError("Use a unique PascalCase map identifier")
    return ROOT / "Maps" / name


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def init(name):
    destination = folder(name)
    destination.mkdir(parents=True, exist_ok=False)
    template = read(folder(DEFAULT) / "manifest.json")
    for role, spec in template.items():
        spec.update(source=f"Maps/{name}/{role}.glb", sha256="")
    write(destination / "manifest.json", template)


def geometry_counts(path):
    with path.open("rb") as stream:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", stream.read(20))
        if (magic, version, size, kind) != (b"glTF", 2, path.stat().st_size, b"JSON") or length > size - 20:
            raise ValueError(f"Invalid GLB header in {path}")
        doc = json.loads(stream.read(length))
    pending = list(doc["scenes"][doc.get("scene", 0)]["nodes"])
    visited = set()
    objects = triangles = 0
    while pending:
        index = pending.pop()
        if index in visited:
            raise ValueError(f"Repeated scene node {index} in {path}")
        visited.add(index)
        node = doc["nodes"][index]
        pending.extend(node.get("children", []))
        if "mesh" in node:
            objects += 1
            for part in doc["meshes"][node["mesh"]]["primitives"]:
                count = doc["accessors"][part["indices"]]["count"]
                if part.get("mode", 4) != 4 or count % 3:
                    raise ValueError(f"Expected indexed triangles in {path}")
                triangles += count // 3
    return objects, triangles


def sources(name, pin=False):
    manifest = folder(name) / "manifest.json"
    data = read(manifest)
    if set(data) != set(SLOTS):
        raise ValueError(f"Expected exactly {SLOTS}")
    paths = {}
    for role, spec in data.items():
        path = (ROOT / spec["source"]).resolve(strict=True)
        if not path.is_relative_to(ROOT) or path.suffix.lower() != ".glb":
            raise ValueError(f"Invalid model path {path}")
        if pin and name != DEFAULT:
            spec['objects'], spec['triangles'] = geometry_counts(path)
        if not all(type(spec[k]) is int and spec[k] > 0 for k in ("objects", "triangles")):
            raise ValueError(f"Invalid geometry counts for {role}")
        actual = digest(path)
        if pin:
            spec["sha256"] = actual
        elif actual != spec["sha256"]:
            raise ValueError(f"Source hash mismatch for {role}")
        paths[role] = path
    return data, paths


def prepare(name, pin=False):
    from Common.Tools.Unity import skymap

    if not __debug__:
        raise RuntimeError("The model validators require Python assertions")
    data, paths = sources(name, pin)
    output = ROOT / ".work" / "maps" / name
    output.mkdir(parents=True, exist_ok=True)
    stage = ROOT
    expected = {k: (v["objects"], v["triangles"]) for k, v in data.items()}
    if name != DEFAULT:
        stage = Path(tempfile.mkdtemp(prefix="build-", dir=output))
        files = subprocess.check_output(
            ["git", "ls-files", "-z", "Common", "Games", "LICENSE", "README.md"], cwd=ROOT
        )
        for rel in files.decode().split("\0"):
            if not rel or rel.endswith((".blend", ".glb")):
                continue
            (stage / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, stage / rel)
        from .venues import render, slot

        adapt_counts(stage, skymap.SETS, expected)
        render(stage, name, slot(name, allocate=pin))
    elif expected != skymap.SETS:
        raise ValueError("Update the canonical Skyline contract before changing its counts")
    for role, src in paths.items():
        dst = stage / f"Common/Models/GLB/Skyline_{role}.glb"
        if stage != ROOT:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        elif dst.resolve() != src:
            raise ValueError("Use a separate map identifier for replacement sets")
        info = skymap.pack_map(
            role,
            rigged=True,
            split_arena=role == "Arena",
            output=output,
            source_root=stage,
            expected=expected,
        )
        if info["sourceSHA256"] != data[role]["sha256"]:
            raise ValueError(f"Model changed while preparing {role}")
    if pin:
        write(folder(name) / "manifest.json", data)
    return stage


def adapt_counts(stage, original, expected):
    # Legacy ports assert literal triangle counts. Only render known assertions in the isolated copy.
    if original == expected:
        return
    for file in (
        "Common/Tools/Unity/skymap.py",
        "Games/COM3D25/Tools/build.py",
        "Games/DAZStudio/Tools/build.py",
        "Games/HoneySelect/Tools/build.py",
        "Games/TDCG/Runtime/maps.py",
        "Games/TDCG/Tools/rope_presets.py",
        "Games/Koikatsu/Tools/TestSkyline.cs",
    ):
        path = stage / file
        text = path.read_text(encoding="utf-8")
        pairs = "TDCG" not in file and file.endswith(".py")

        def literal(count, pairs=pairs):
            return str(count if pairs else count[1])

        roles = SLOTS[:2] if file.endswith("rope_presets.py") else SLOTS
        replacements = {literal(original[k]): literal(expected[k]) for k in roles}
        if any(text.count(key) != 1 for key in replacements):
            raise ValueError(f"Review changed geometry checks in {file}")
        pattern = "|".join(map(re.escape, replacements))
        path.write_text(
            re.sub(pattern, lambda m, mapping=replacements: mapping[m[0]], text), encoding="utf-8"
        )
