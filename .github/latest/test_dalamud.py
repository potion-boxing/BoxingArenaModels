import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from dalamud import BASE, ROOT, build


class RepositoryTest(unittest.TestCase):
    def test_housing_to_plugin(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "housing.zip"
            output = Path(tmp) / "dalamud"
            raw = (ROOT / "Games/FFXIV/Boards/SkylineBoards.json").read_bytes()
            with ZipFile(archive, "w") as z:
                z.writestr("Boards/SkylineBoards.dll", b"MZtest")
                z.writestr("Boards/SkylineBoards.json", raw)
                z.writestr("LICENSE.txt", b"terms")
                z.writestr("Arena.pmp", b"map")
            date = "2027-01-01T11:30:41Z"
            with self.assertRaises(ValueError):
                build(archive, "0"*64, date, output)
            self.assertFalse(output.exists())
            build(archive, hashlib.sha256(archive.read_bytes()).hexdigest(), date, output)
            entry, = json.loads((output / "repo.json").read_text())
            url = entry["DownloadLinkInstall"]
            self.assertEqual(url, entry["DownloadLinkUpdate"])
            self.assertEqual(url, BASE + "/SkylineBoards-" + entry["AssemblyVersion"] + ".zip")
            with ZipFile(output / url.split("/")[-1]) as z:
                self.assertEqual(set(z.namelist()), {"SkylineBoards.dll", "SkylineBoards.json", "LICENSE.txt"})
                self.assertEqual(z.read("SkylineBoards.json"), raw)
                self.assertEqual(z.read("SkylineBoards.dll"), b"MZtest")
