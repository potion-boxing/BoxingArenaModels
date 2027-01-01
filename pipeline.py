"""Build compatible boxing venue sets and audit the published Skyline packages."""

import argparse
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

from Pipeline import addons, ports, unity, venues
from Pipeline.maps import DEFAULT, ROOT, digest, folder, init, prepare, read, sources, write
from Pipeline.parity import compare

GAMES = {**unity.GAMES, **ports.GAMES}
WORK = ROOT / ".work"
LOCAL_NAMES = {"daz": "SkylineBoxing-DAZStudio-Show.zip", "mmd": "SkylineBoxing-MMD.zip"}


def baseline(target, entry, download=False):
    assets = entry["assets"]
    if entry["game"] != GAMES[target] or len(assets) != (2 if target == "xp5" else 1):
        raise ValueError(f"Invalid release entry for {target}")
    if target == "xp5" and not all(any(f"-{size}-" in a for a in assets) for size in ("Standard", "Tall")):
        raise ValueError("XP5 requires Standard and Tall")
    paths = []
    for name, sha in assets.items():
        if not re.fullmatch(r"SkylineBoxing-[\w.-]+\.zip", name) or not re.fullmatch("[0-9a-f]{64}", sha):
            raise ValueError(f"Invalid asset {name}")
        path = WORK / "baseline" / target / name
        if download and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=path.parent) as temp:
                subprocess.run(
                    [
                        "gh",
                        "release",
                        "download",
                        entry["tag"],
                        "-R",
                        "potion-boxing/BoxingArenaModels",
                        "-p",
                        name,
                        "-D",
                        temp,
                    ],
                    check=True,
                )
                candidate = Path(temp) / name
                if digest(candidate) != sha:
                    raise ValueError(f"Download hash mismatch for {name}")
                candidate.replace(path)
        if digest(path) != sha:
            raise ValueError(f"Baseline hash mismatch for {name}")
        paths.append(path)
    return paths


def audit(target, entry, directory, fresh=None):
    paths = baseline(target, entry)
    candidates = [directory / LOCAL_NAMES.get(target, p.name) for p in paths]
    if fresh is not None and set(candidates) != set(fresh):
        raise ValueError(f"Fresh outputs do not match pinned release for {target}")
    results = {}
    for ref, artifact in zip(paths, candidates, strict=True):
        sha = digest(artifact)
        result = compare(ref, artifact)
        if sha != digest(artifact):
            raise ValueError(f"File changed during comparison {artifact}")
        results[ref.name] = dict(result, baseline=entry["assets"][ref.name], candidate=sha)
    return results


def package(name, target, files):
    parent = WORK / "packages" / name / target
    parent.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="candidate-", dir=parent))
    for src in files:
        with ZipFile(src) as archive:
            if not archive.namelist() or archive.testzip() is not None:
                raise ValueError(f"Broken package {src}")
        shutil.copyfile(src, output / src.name)
    print(output)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["init", "pin", "prepare", "baseline", "build", "test", "run"])
    parser.add_argument("map", nargs="?", default=DEFAULT)
    parser.add_argument("--target", action="append", choices=GAMES)
    parser.add_argument("--config", type=Path, action="append")
    args = parser.parse_args()
    action, name = args.command, args.map
    folder(name)
    if action == "init":
        init(name)
        return
    if action in ("pin", "prepare"):
        prepare(name, action == "pin")
        return
    if name != DEFAULT and action != "build":
        parser.error(
            "Venue packs support init, pin, prepare and build. Skyline parity requires Skyline sources."
        )
    targets = list(dict.fromkeys(args.target or GAMES))
    lock = read(folder(DEFAULT) / "releases.json")
    if set(lock) != set(GAMES):
        raise ValueError("The release lock must cover all supported games")
    if action in ("baseline", "run"):
        for target in targets:
            baseline(target, lock[target], True)
        if action == "baseline":
            return
    config = {}
    stage = ROOT
    if action in ("run", "build"):
        for path in args.config or [WORK / "unity.json", WORK / "ports.json"]:
            if args.config or path.exists():
                config.update(read(path))
        stage = prepare(name)
    else:
        sources(name)
    report = {"map": name, "in_game_tested": False, "targets": {}}
    ok = True
    for target in targets:
        location = stage / "Games" / GAMES[target] / "Builds"
        files = None
        if action != "test":
            builder = unity if target in unity.GAMES else ports
            settings = config.get(target, {}).copy()
            if stage != ROOT:
                for key, value in settings.items():
                    if isinstance(value, str) and value and (ROOT / value).exists():
                        settings[key] = str((ROOT / value).resolve())
            if builder is unity:
                settings.setdefault("verify", True)
            if stage != ROOT and target == "xp5":
                settings["packer"] = venues.packer(stage, settings)
            files = builder.build(target, stage, settings)
            if stage != ROOT:
                number = venues.slot(name)
                packs = [addons.addon(src, target, name, number) for src in files]
                originals = baseline(target, lock[target], download=True)
                for pack in packs:
                    for original in originals:
                        addons.coexist(original, pack)
                if target in addons.CATALOG:
                    package("VenueCatalog", target, [addons.runtime(files[0], target)])
                files = packs
            if action == "build":
                package(name, target, files)
                continue
        result = audit(target, lock[target], location, files)
        passed = all(item["ok"] for item in result.values())
        print(target, "MATCH" if passed else "DIFF")
        report["targets"][target] = {"tag": lock[target]["tag"], "ok": passed, "assets": result}
        ok &= passed
        if passed and action == "run":
            package(name, target, files)
    if action != "build":
        report["ok"] = ok
        path = WORK / ("parity-" + ("-".join(targets) if args.target else "all") + ".json")
        write(path, report)
        print(path)
        return int(not ok)


if __name__ == "__main__":
    os.environ.pop("PYTHONOPTIMIZE", None)
    raise SystemExit(main())
