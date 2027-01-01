"""Publish only the plugin from the reviewed Housing release, never a draft."""
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
REPO = "potion-boxing/BoxingArenaModels"
BASE = "https://potion-boxing.github.io/BoxingArenaModels/dalamud"


def build(archive, digest, published, output):
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError("Housing release hash mismatch")
    with ZipFile(archive) as z:
        dll = z.read("Boards/SkylineBoards.dll")
        raw = z.read("Boards/SkylineBoards.json")
        license_text = z.read("LICENSE.txt")
    entry = json.loads(raw.decode("utf-8-sig"))
    version = entry["AssemblyVersion"]
    if (entry["InternalName"] != "SkylineBoards" or not dll.startswith(b"MZ")
            or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){3}", version)
            or not isinstance(entry["DalamudApiLevel"], int)):
        raise ValueError("Invalid Skyline Boards release")
    output.mkdir(parents=True, exist_ok=True)
    package = f"SkylineBoards-{version}.zip"
    with ZipFile(output / package, "w") as z:
        for name, data in [("SkylineBoards.dll", dll), ("SkylineBoards.json", raw),
                           ("LICENSE.txt", license_text)]:
            z.writestr(ZipInfo(name), data)
    entry.update(RepoUrl=f"https://github.com/{REPO}", Tags=["Housing", "GPose"],
                 Punchline="Mirror your GPose view on Skyline Boxing arena screens.",
                 LastUpdate=int(datetime.fromisoformat(published).timestamp()),
                 DownloadLinkInstall=f"{BASE}/{package}", DownloadLinkUpdate=f"{BASE}/{package}",
                 IsHide=False, IsTestingExclusive=False)
    (output / "repo.json").write_text(json.dumps([entry], indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    lock = json.loads((ROOT / "Maps/SkylineBoxing/releases.json").read_text())["ffxiv"]
    (name, digest), = lock["assets"].items()
    releases = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    release = next(r for page in releases for r in page if r["tag_name"] == lock["tag"]
                   and not r["draft"] and not r["prerelease"])
    with TemporaryDirectory() as tmp:
        subprocess.run(["gh", "release", "download", lock["tag"], "--repo", REPO,
                        "--pattern", name, "--dir", tmp], check=True)
        build(Path(tmp) / name, digest, release["published_at"], Path(sys.argv[2]) / "dalamud")
