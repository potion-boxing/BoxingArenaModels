"""Build and verify non-Unity release archives with the ports' own exporters."""

import os
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

GAMES = {"daz": "DAZStudio", "mmd": "MMD", "ffxiv": "FFXIV", "xp5": "TDCG"}


def build(target: str, root: Path, settings: dict) -> list[Path]:
    """Use one target's settings. Return only ZIPs written by this invocation."""
    root = root.resolve()
    game = root / "Games" / GAMES[target]
    out = game / "Builds"
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    if settings.get("pythonpath"):
        env["PYTHONPATH"] = os.pathsep.join(filter(None, [settings["pythonpath"], env.get("PYTHONPATH")]))

    def run(*cmd):
        subprocess.run(cmd, cwd=root, env=env, check=True)

    def script(name, *args):
        run(sys.executable, "-B", game / "Tools" / (name + ".py"), *args)

    def stamp(path):
        stat = path.stat()
        return stat.st_ino, stat.st_mtime_ns, stat.st_size

    before = {p: stamp(p) for p in out.glob("*.zip")}

    def archive(pattern):
        matches = [p for p in out.glob(pattern) if stamp(p) != before.get(p)]
        if len(matches) != 1:
            raise RuntimeError(f"Expected one fresh {pattern} in {out}, found {matches}")
        path = matches[0]
        with ZipFile(path) as z:
            if not z.namelist() or z.testzip() is not None:
                raise ValueError(f"Invalid archive {path}")
        return path

    if target == "daz":
        script("build")
        script("verify")
        return [archive("SkylineBoxing-DAZStudio-Show.zip")]
    if target == "mmd":
        script("build")
        script("verify")
        script("verify_photo")
        script("package")
        return [archive("SkylineBoxing-MMD.zip")]
    if target == "ffxiv":
        if settings.get("dalamud"):
            env["DalamudLibPath"] = str((root / settings["dalamud"]).resolve())
        boards = game / "Boards"
        run("dotnet", "build", boards / "SkylineBoards.csproj", "-c", "Release")
        script("housing")
        package = archive("SkylineBoxing-FFXIV-Housing-*.zip")
        arena = out / "SkylineBoxing-FFXIV-Housing-Arena.pmp"
        run("dotnet", "run", "--project", boards / "Test", "--", arena)
        run("dotnet", "run", "--project", game / "Tools/Verify", "--", "--housing")
        script("check_presets", package)
        return [package]

    packer = settings["packer"]
    run(sys.executable, "-B", game / "Runtime/maps.py", packer, settings["preview"])
    addon = _xp_native(root, settings, run)
    script("rope_presets", packer)
    script("release", addon)
    return [archive(f"SkylineBoxing-XP5-{size}-Live-Studio-*.zip") for size in ("Standard", "Tall")]


def _xp_native(root, settings, run):
    runtime = root / "Games/TDCG/Runtime"
    work = root / ".work"
    maps = work / "tdcg"
    build_dir = work / "port"
    build_dir.mkdir(exist_ok=True, parents=True)
    addon = build_dir / "SkylineContact.addon32"
    test = build_dir / "Test.exe"
    flags = [
        root / settings["zig"] if settings.get("zig") else "zig",
        "c++",
        "-target",
        "x86-windows-gnu",
        "-std=c++17",
        "-O2",
        "-I" + str(root / settings["sdk"]),
        "-I" + str(build_dir),
        "-fms-extensions",
        "-Wno-ignored-attributes",
    ]
    run(sys.executable, "-B", runtime / "mesh_keys.py", maps, build_dir / "MeshData.inc")
    run(*flags, "-shared", runtime / "Plugin.cpp", "-o", addon, "-luser32")
    # Test.cpp resolves the panels and generated shader paths relative to the checkout.
    run(sys.executable, "-B", runtime / "panel_fixture.py", maps, work)
    run(*flags, runtime / "Test.cpp", "-o", test, "-luser32", "-ld3d9")
    run(test)
    return addon
