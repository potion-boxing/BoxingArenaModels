"""Allocate permanent map IDs and render isolated native exporter inputs."""

import os
import subprocess
from pathlib import Path

from .maps import DEFAULT, ROOT, folder, read, write


def slot(name, allocate=False):
    if name == DEFAULT:
        return 0
    path = folder(name) / "slot.json"
    used = {}
    keys = set()
    for entry in (ROOT / "Maps").glob("*/slot.json"):
        key = entry.parent.name.casefold()
        if key in keys:
            raise ValueError(f"Duplicate venue folder {entry.parent.name}")
        keys.add(key)
        value = read(entry)["slot"]
        if type(value) is not int or not 1 <= value <= 999 or value in used:
            raise ValueError(f"Duplicate or invalid venue slot in {entry}")
        used[value] = entry
    if allocate and not path.exists():
        free = next((i for i in range(1, 1000) if i not in used), None)
        if free is None:
            raise ValueError("No available venue slots")
        write(path, {"slot": free})
    return read(path)["slot"]


def render(stage, name, number):
    if stage.resolve() == ROOT or not number:
        raise ValueError("Only render isolated add-on builds")
    enable_catalog(stage)
    token = f"venue{number:03}"

    def edit(rel, changes):
        path = stage / rel
        source = path.read_text(encoding="utf-8")
        for old, new in changes.items():
            if old not in source:
                raise ValueError(f"Missing {old} in {rel}")
            source = source.replace(old, new)
        path.write_text(source, encoding="utf-8")

    kk = "Games/Koikatsu/Tools/Native/"
    first = str(58210 + number * 3)
    prefix = "Potion" + token
    common = {"58210": first, "potion_skyline": "potion_" + token}
    edit(kk + "StudioBundleBuilder.cs", {**common, 'Generated + "Skyline"': 'Generated + "' + prefix + '"'})
    edit(
        kk + "pack.py",
        {
            **common,
            "potion_boxing_skyline/Skyline/Map_Skyline": f"potion_boxing_{token}/{prefix}/Map_{prefix}",
            "potion.boxing.skyline</guid>": f"potion.boxing.{token}</guid>",
            "<name>Skyline Boxing": "<name>" + name,
            "'Skyline Boxing - '": f"'{name} - '",
            "'Skyline' + name": f"'{prefix}' + name",
        },
    )
    edit(
        "Common/Tools/Unity/VerifyStudioMaps.cs",
        {"potion_skyline": "potion_" + token, 'Substring("Skyline".Length)': f'Substring("{prefix}".Length)'},
    )
    hs = "Games/HoneySelect2/Tools/"
    slug = {"skyline_boxing": "potion_" + token}
    edit("Common/Tools/Unity/player.py", slug)
    for file in ["BuildHoneyMaps.cs", "VerifyMaps.cs"]:
        edit(hs + file, slug)
    edit(
        hs + "native_maps.py",
        {
            **slug,
            "potion.boxing.skyline.hs2.maps": f"potion.boxing.{token}.hs2.maps",
            "Skyline Boxing": name,
            ")), 851)": f")), {851 + number * 3})",
        },
    )
    edit("Games/TDCG/Tools/release.py", {"SKYR_Z00": f"{number:03}R_Z00"})
    edit("Games/TDCG/Tools/rope_presets.py", {"SKYR_Z00": f"{number:03}R_Z00"})
    edit(
        "Games/TDCG/Tools/PackBackground.cs",
        {
            "SKYBOX[ANTWPC]1|SKYRP0": f"PB{number:03}X[ANTWPC]1|PB{number:03}0",
            "string slot = slots[key];": f"""string slot = slots[key].Replace("SKY", "{number:03}");
        key = "PB{number:03}" + key.Substring(5);""",
        },
    )


def packer(stage, settings):
    sources = Path(settings["tdcg_sources"])
    files = ["TBNFile", "TAHWriter", "TAHFile", "TAHUtil", "TAHCryptStream", "mt19937", "LZSS"]
    output = stage / "PackBackground.exe"
    subprocess.run(
        [
            Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe",
            "/nologo",
            "/platform:x64",
            "/optimize+",
            f"/out:{output}",
            stage / "Games/TDCG/Tools/PackBackground.cs",
            *(sources / (f + ".cs") for f in files),
        ],
        check=True,
    )
    return str(output)


CATALOG_FILES = (
    "Common/Runtime/Unity/SkylineSet.cs",
    "Games/HoneySelect/Plugins/NeoStudio.cs",
    "Games/HoneySelect/Plugins/VenueSettingsPlugin.cs",
    "Games/HoneySelect/Plugins/ScenePlugin.cs",
    "Common/Runtime/Unity/COM3D2/PhotoStudio.cs",
    "Common/Runtime/Unity/COM3D2/PhotoHooks.cs",
    "Games/COM3D2/Tools/VerifyPhotoItems.cs",
    "Games/COM3D25/Tools/Check25.cs",
)


def enable_catalog(stage):
    if stage.resolve() == ROOT:
        raise ValueError("Expected a private build")
    for rel in CATALOG_FILES:
        (stage / rel).write_text(
            "#define VENUE_PACKS\n" + (ROOT / rel).read_text(encoding="utf8"), encoding="utf8"
        )
    with (stage / "Common/Runtime/Unity/SkylineSet.cs").open("a", encoding="utf8") as source:
        source.write("\n" + (ROOT / "Pipeline/NativeCatalog.cs").read_text(encoding="utf8"))
