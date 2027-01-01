"""Build static GitHub Pages redirects from gh api --paginate --slurp output."""
import json
import re
import sys
from html import escape
from pathlib import Path

RELEASES = "https://github.com/potion-boxing/BoxingArenaModels/releases"
GAMES = {
    "kk": ("koikatsu", "Koikatsu Studio"),
    "kks": ("kks", "Koikatsu Sunshine Studio"),
    "hs1": ("hs1", "Honey Select StudioNEO"),
    "hs2": ("hs2", "Honey Select 2 StudioNEOV2"),
    "cm3d2": ("cm3d2", "Custom Maid 3D 2"),
    "com3d2": ("com3d2", "Custom Order Maid 3D 2"),
    "com3d25": ("com3d25", "Custom Order Maid 3D 2.5"),
    "mmd": ("mmd", "MikuMikuDance"),
    "daz": ("dazstudio", "DAZ Studio"),
    "ffxiv": ("ffxiv-housing", "FFXIV Housing"),
    "xp5": ("xp5", "3D Custom Girl XP5"),
}


def select(pages):
    latest = {}
    for page in pages:
        for release in page:
            if release["draft"] or release["prerelease"] or not release["published_at"]:
                continue
            match = re.fullmatch(r"(.+)-v([0-9]+)\.([0-9]+)\.([0-9]+)", release["tag_name"])
            if match:
                prefix, *parts = match.groups()
                version = tuple(map(int, parts))
                if prefix not in latest or version > latest[prefix][0]:
                    latest[prefix] = version, release
    return {prefix: release for prefix, (_, release) in latest.items()}


def download(release, variant, fallback):
    size, _, host = variant.partition("-")
    urls = [a["browser_download_url"] for a in release.get("assets", [])
            if a["state"] == "uploaded" and a["name"].lower().endswith(".zip")
            and (not variant or f"-{size}-" in a["name"].lower()
                 and ("-nativedx9-" in a["name"].lower()) == (host == "native"))
            and a["browser_download_url"].startswith(f"{RELEASES}/download/{release['tag_name']}/")]
    return urls[0] if len(urls) == 1 else fallback


def write(folder, body, target=None):
    folder.mkdir(parents=True, exist_ok=True)
    redirect = f'<meta http-equiv="refresh" content="0;url={escape(target)}">' if target else ""
    (folder / "index.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>Skyline Boxing downloads</title>{redirect}<body>{body}</body></html>\n',
        encoding="utf-8")


def build(pages, root):
    latest = select(pages)
    rows = []
    for slug, (prefix, name) in GAMES.items():
        release = latest.get(prefix, {})
        tag = release.get("tag_name")
        target = f"{RELEASES}/tag/{tag}" if tag else RELEASES
        title = f"{name} {tag.split('-v')[-1] if tag else '(browse releases)'}"
        print(slug, target)
        folder = root / "latest" / slug
        write(folder, f'<a href="{target}">{title}</a>', target)
        links = [f'<a href="{slug}/">{title}</a>']
        for variant in (["standard", "tall", "standard-native", "tall-native"] if slug == "xp5" else [""]):
            path = variant or "download"
            url = download(release, variant, target)
            label = "ZIP"
            if variant:
                size, _, host = variant.partition("-")
                label = size.title() + (" Native DX9 ZIP" if host else " ReShade ZIP")
            write(folder / path, f'<a href="{escape(url)}">Continue to GitHub</a>', url)
            if url != target:
                links.append(f'<a href="{slug}/{path}/">{label}</a>')
        rows.append("<li>" + " · ".join(links) + "</li>")
    write(root / "latest", '<h1>Skyline Boxing</h1><h2>Latest stable releases</h2><ul>'
          + "\n".join(rows) + "</ul>")
    write(root, '<a href="latest/">Skyline Boxing downloads</a>', "latest/")


if __name__ == "__main__":
    build(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig")), Path(sys.argv[2]))
