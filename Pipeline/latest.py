"""Propose a new release lock using the same stable-tag policy as GitHub Pages."""

import json
import re
import runpy
import subprocess

from Pipeline.maps import ROOT, write


def select(pages):
    from pipeline import GAMES

    links = runpy.run_path(str(ROOT / ".github/latest/links.py"))
    releases = links["select"](pages)
    lock = {}
    for game, (prefix, _) in links["GAMES"].items():
        release = releases[prefix]
        assets = {}
        for asset in release["assets"]:
            if asset["state"] != "uploaded" or not asset["name"].endswith(".zip"):
                continue
            # Pipeline.ports builds the two ReShade editions. Native DX9
            # shares the release tag but has a separate packaging workflow.
            if game == "xp5" and "-NativeDX9-" in asset["name"]:
                continue
            checksum = asset.get("digest") or ""
            if not re.fullmatch("sha256:[0-9a-f]{64}", checksum):
                raise ValueError(f"Missing digest for {asset['name']}")
            assets[asset["name"]] = checksum[7:]
        if len(assets) != (2 if game == "xp5" else 1):
            raise ValueError(f"Unexpected release assets for {game}")
        lock[game] = {"game": GAMES[game], "tag": release["tag_name"], "assets": assets}
    if set(lock) != set(GAMES):
        raise ValueError("Release coverage differs from the port matrix")
    return lock


if __name__ == "__main__":
    pages = subprocess.check_output(
        ["gh", "api", "--paginate", "--slurp", "repos/potion-boxing/BoxingArenaModels/releases?per_page=100"]
    )
    write(ROOT / ".work/releases.proposed.json", select(json.loads(pages)))
