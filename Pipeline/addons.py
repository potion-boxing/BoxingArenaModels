"""Turn private native builds into installable maps sharing one runtime per game."""

import io
import json
import struct
from pathlib import PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile

CATALOG = {"hs1", "cm3d2", "com3d2", "com3d25"}
STUDIO = {"kk", "kks", "hs2"}


def housing(data, name):
    output = io.BytesIO()
    with ZipFile(io.BytesIO(data)) as archive, ZipFile(output, "w", ZIP_DEFLATED) as result:
        for key in archive.namelist():
            body = archive.read(key)
            if key == "meta.json":
                meta = json.loads(body)
                if not meta["Name"].startswith("Skyline Boxing - Housing "):
                    raise ValueError("Unrecognized housing pack")
                meta["Name"] = meta["Name"].replace("Skyline Boxing", name)
                body = json.dumps(meta, ensure_ascii=False, indent=2).encode()
            result.writestr(key, body)
    return output.getvalue()


def guide(target, name):
    if target in CATALOG:
        return (
            f"Install the shared Venue Catalog update once for {target}. Back up the original plugin "
            "outside the game first. Extract this map ZIP into the game root. Keep the original Skyline maps. "
            "Restart and choose the venue and layout in StudioNEO Map (HS1) or Photo Mode Background (Maid). "
            "HS1 requires a loaded Harmony 1 or 2. Legacy item anchors refer to Skyline."
        )
    if target in STUDIO:
        return (
            f"Extract into the game root alongside Skyline. Keep one copy of the original Skyline plugins. "
            f"Open the Studio map list and select {name}. Use that list to switch venues."
        )
    if target == "xp5":
        return (
            "Use the same height as the installed Skyline Live edition. Keep its ReShade add-on. "
            "Extract into the game root and select the extra backgrounds in the background picker."
        )
    if target == "ffxiv":
        return (
            f"Keep Skyline Boards installed once. Import {name} PMPs separately in Penumbra. "
            "In the active collection disable the previous mod for the same furnishing, enable "
            "the new one, then reload the furnishing. Only one replacement per furnishing can be active."
        )
    return (
        f"Extract to a permanent folder. Open the files inside {name} using the enclosed host guide. "
        "Keep each venue folder intact. Select a stage from its own directory in the application."
    )


def addon(source, target, name, number):
    output = source.with_name(f"Potion-{number:03}-{name}-{source.name.removeprefix('SkylineBoxing-')}")
    label = f"PotionVenues/{name}"
    with ZipFile(source) as old, ZipFile(output, "w", ZIP_DEFLATED) as new:
        for key in old.namelist():
            path = PurePosixPath(key)
            dest = None
            if target in STUDIO and key.endswith(".zipmod"):
                dest = f"mods/Potion-{number:03}-{name}-{target}.zipmod"
            elif target in CATALOG and key.endswith(".skymap"):
                dest = f"{path.parent}/Venues/{name}/{path.name}"
                if path.name == "Arena.skymap":
                    new.writestr(f"{path.parent}/Venues/{name}/slot.txt", str(number))
            elif target == "xp5" and key.endswith(".tah"):
                dest = f"arcs/Potion{number:03}_{name}_{path.name.removeprefix('SkylineBoxing_')}"
            elif target == "ffxiv" and key.endswith(".pmp"):
                dest = f"{name}/{name}-{path.name.removeprefix('SkylineBoxing-')}"
            elif target in {"daz", "mmd"}:
                dest = f"{name}/{key}"
            elif "LICENSE" in key or key.startswith("SkylineBoxing-XP5-Sources/"):
                dest = f"{label}/{key}"
            if not dest:
                continue
            data = old.read(key)
            if key.endswith(".pmp"):
                data = housing(data, name)
            if target == "daz" and key.endswith(".dsa"):
                data = data.replace(b"Skyline ", name.encode() + b" ").replace(
                    b"SkylineLive_", name.encode() + b"Live_"
                )
            new.writestr(dest, data)
        new.writestr(f"{label}/INSTALL-{target}.txt", guide(target, name))
    with ZipFile(output) as check:
        names = check.namelist()
        suffix = (
            ".zipmod"
            if target in STUDIO
            else ".skymap"
            if target in CATALOG
            else ".tah"
            if target == "xp5"
            else ".pmp"
        )
        expected = {".zipmod": 1, ".skymap": 3, ".tah": 20, ".pmp": 3}
        if target not in {"daz", "mmd"} and sum(k.endswith(suffix) for k in names) != expected[suffix]:
            raise ValueError("Incomplete venue archive")
        if len({k.casefold() for k in names}) != len(names) or check.testzip():
            raise ValueError("Invalid venue archive")
    return output


def runtime(source, target):
    if target not in CATALOG:
        raise ValueError(target)
    output = source.with_name(f"VenueCatalog-{target}.zip")
    dll = "SkylineBoxingHS1.dll" if target == "hs1" else "SkylineCore.dll"
    with ZipFile(source) as old, ZipFile(output, "w", ZIP_DEFLATED) as new:
        (key,) = [n for n in old.namelist() if n.endswith("/" + dll)]
        body = old.read(key)
        if b"VenueCatalog" not in body:
            raise ValueError("Missing multi-venue loader")
        new.writestr(key, body)
        new.writestr(
            f"PotionVenues/Catalog-{target}.txt",
            "One-time Skyline plugin update. Back up the original DLL outside the game, close the host, "
            "then extract to the game root and replace just this DLL. Keep all other Skyline files. "
            "Restore your backup to uninstall the catalog. " + guide(target, "Skyline"),
        )
    return output


def registrations(path):
    """Return installation paths and host-visible IDs used by a trusted native ZIP."""
    import csv
    import xml.etree.ElementTree as ET

    result = set()

    def register(kind, value):
        item = (kind, value.casefold())
        if item in result:
            raise ValueError(f"Duplicate registration: {item}")
        result.add(item)

    with ZipFile(path) as outer:
        for key in outer.namelist():
            register("file", key)
            if key.endswith("/slot.txt") and "/Venues/" in key:
                number = int(outer.read(key))
                if not 1 <= number <= 999:
                    raise ValueError(f"Invalid venue slot in {path}")
                register("venue slot", str(number))
            if key.endswith(".pmp"):
                with ZipFile(io.BytesIO(outer.read(key))) as mod:
                    register("Penumbra", json.loads(mod.read("meta.json"))["Name"])
            elif key.endswith(".zipmod"):
                with ZipFile(io.BytesIO(outer.read(key))) as mod:
                    register("Sideloader", ET.fromstring(mod.read("manifest.xml")).findtext("guid"))
                    for member in mod.namelist():
                        if not member.startswith("abdata/"):
                            continue
                        register("resource", member)
                        if member.endswith(".csv"):
                            rows = list(csv.reader(mod.read(member).decode("utf-8-sig").splitlines()[2:]))
                            if len(rows) != 3:
                                raise ValueError("Expected three studio maps")
                            for row in rows:
                                for kind, field in zip(
                                    ("id", "name", "bundle", "scene"), row[:4], strict=True
                                ):
                                    register(kind, field)
            elif key.endswith(".tah"):
                with outer.open(key) as tah:
                    magic, count, _, _ = struct.unpack("<4sIII", tah.read(16))
                    if magic != b"TAH2" or count != 3:
                        raise ValueError(f"Unexpected background archive {key}")
                    for _ in range(count):
                        identifier, _offset = struct.unpack("<II", tah.read(8))
                        register("TAH resource", str(identifier))
            elif key.endswith(".json") and "XP5-Sources/" in key:
                menu = json.loads(outer.read(key)).get("menuSlot")
                if menu:
                    register("background", menu)
    return result


def coexist(*paths):
    seen = set()
    for path in paths:
        added = registrations(path)
        conflict = seen.intersection(added)
        if conflict:
            raise ValueError(f"Installation conflict in {path}: {sorted(conflict)[:5]}")
        seen.update(added)
    return len(seen)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Audit trusted ZIPs for one game and one XP5 height.")
    parser.add_argument("archives", nargs="+")
    args = parser.parse_args()
    if len(args.archives) < 2:
        parser.error("Supply at least two installation ZIPs")
    print("Distinct paths and registrations:", coexist(*args.archives))
