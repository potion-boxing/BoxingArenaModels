import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from Pipeline import addons, maps, venues


class VenueTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.enterContext(patch.object(maps, "ROOT", self.root))
        self.enterContext(patch.object(venues, "ROOT", self.root))

    def test_ids(self):
        self.assertEqual(venues.slot("Harbor", True), 1)
        self.assertEqual(venues.slot("Hall", True), 2)
        self.assertEqual(venues.slot("Harbor"), 1)
        maps.write(maps.folder("Barn") / "slot.json", {"slot": 2})
        with self.assertRaises(ValueError):
            venues.slot("Barn")
        for name in ("Skyline", "PotionVenues", "VenueCatalog", "AUX", "Com3"):
            with self.assertRaises(ValueError):
                maps.folder(name)

    def test_catalog_packs(self):
        original = self.root / "SkylineBoxing-HS1.zip"
        with ZipFile(original, "w") as archive:
            for key in maps.SLOTS:
                archive.writestr("Plugins/SkylineBoxingHS1/" + key + ".skymap", key)
            archive.writestr("Plugins/SkylineBoxingHS1.dll", b"VenueCatalog")
        packs = [
            addons.addon(original, "hs1", name, index) for index, name in enumerate(("Harbor", "Night"), 1)
        ]
        addons.coexist(original, *packs)
        with self.assertRaisesRegex(ValueError, "venue slot"):
            addons.coexist(packs[0], addons.addon(original, "hs1", "Meadow", 1))
        for index, pack in enumerate(packs, 1):
            with ZipFile(pack) as arc:
                (marker,) = [key for key in arc.namelist() if key.endswith("/slot.txt")]
                self.assertEqual(int(arc.read(marker)), index)
                (guide,) = [arc.read(key) for key in arc.namelist() if key.endswith("INSTALL-hs1.txt")]
                self.assertIn(b"StudioNEO Map", guide)
                self.assertNotIn(b"PageDown", guide)
                self.assertFalse(any(file.endswith(".dll") for file in arc.namelist()))
        with self.assertRaises(ValueError):
            addons.coexist(original, addons.runtime(original, "hs1"))

    def test_penumbra(self):
        original = self.root / "SkylineBoxing-FFXIV.zip"
        with ZipFile(original, "w") as archive:
            for key in maps.SLOTS:
                data = io.BytesIO()
                with ZipFile(data, "w") as pmp:
                    pmp.writestr("meta.json", json.dumps({"Name": "Skyline Boxing - Housing " + key}))
                    pmp.writestr("default_mod.json", b"preserve redirect")
                archive.writestr("SkylineBoxing-" + key + ".pmp", data.getvalue())
        pack = addons.addon(original, "ffxiv", "Harbor", 1)
        addons.coexist(original, pack)
        with ZipFile(pack) as arc, ZipFile(io.BytesIO(arc.read("Harbor/Harbor-Arena.pmp"))) as pmp:
            self.assertEqual(pmp.read("default_mod.json"), b"preserve redirect")
            self.assertEqual(json.loads(pmp.read("meta.json"))["Name"], "Harbor - Housing Arena")

    def test_duplicate_studio_guid(self):
        files = []
        for i in range(2):
            path = self.root / f"{i}.zip"
            files.append(path)
            data = io.BytesIO()
            with ZipFile(data, "w") as mod:
                mod.writestr("manifest.xml", "<manifest><guid>duplicate</guid></manifest>")
            with ZipFile(path, "w") as outer:
                outer.writestr(f"mods/{i}.zipmod", data.getvalue())
        with self.assertRaisesRegex(ValueError, "Sideloader"):
            addons.coexist(*files)
