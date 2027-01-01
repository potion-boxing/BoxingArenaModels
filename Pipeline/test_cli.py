"""Offline checks for the map manifest and release gates."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import pipeline
from Pipeline import latest, maps


class Contract(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.enterContext(patch.object(pipeline, "WORK", self.root))

    def test_matrix(self):
        lock = maps.read(maps.folder(maps.DEFAULT) / "releases.json")
        self.assertEqual(set(lock), set(pipeline.GAMES))
        self.assertEqual(len(lock), 11)
        self.assertEqual(sum(len(v["assets"]) for v in lock.values()), 12)

    def test_dual_host_release(self):
        lock = maps.read(maps.folder(maps.DEFAULT) / "releases.json")
        page = []
        for game, entry in lock.items():
            assets = [{"name": name, "state": "uploaded", "digest": "sha256:" + digest}
                      for name, digest in entry["assets"].items()]
            if game == "xp5":
                assets += [dict(a, name=a["name"].replace("-Live-", "-NativeDX9-Live-"))
                           for a in assets]
            page.append(dict(tag_name=entry["tag"], assets=assets, draft=False,
                             prerelease=False, published_at="2027-01-01"))
        self.assertEqual(latest.select([page]), lock)

    def test_template_and_invalid_source(self):
        template = maps.read(maps.folder(maps.DEFAULT) / "manifest.json")
        with patch.object(maps, "ROOT", self.root):
            maps.write(maps.folder(maps.DEFAULT) / "manifest.json", template)
            maps.init("Sample")
            with self.assertRaises(FileExistsError):
                maps.init("Sample")
            with self.assertRaises(FileNotFoundError):
                maps.sources("Sample")
            for name in ("../Venue", "Sample/../X", "SKYLINEBOXING", "C:"):
                with self.assertRaises(ValueError):
                    maps.folder(name)

    def test_missing_size(self):
        with self.assertRaises(ValueError):
            pipeline.baseline("xp5", {"game": "TDCG", "assets": {"SkylineBoxing-Standard.zip": "0" * 64}})

    def test_stale_or_modified_package(self):
        name = "SkylineBoxing-Test.zip"
        original = self.root / "baseline/kk" / name
        original.parent.mkdir(parents=True)
        with ZipFile(original, "w") as archive:
            archive.writestr("module", b"one")
        entry = {"game": "Koikatsu", "assets": {name: maps.digest(original)}}
        with self.assertRaises(ValueError):
            pipeline.audit("kk", entry, self.root, [])
        with ZipFile(self.root / name, "w") as archive:
            archive.writestr("module", b"two")
        self.assertFalse(pipeline.audit("kk", entry, self.root)[name]["ok"])
        original.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            pipeline.baseline("kk", entry)

    def test_skyline_geometry_matches_manifest(self):
        data, paths = maps.sources(maps.DEFAULT)
        for name, path in paths.items():
            with self.subTest(slot=name):
                self.assertEqual(maps.geometry_counts(path), (data[name]["objects"], data[name]["triangles"]))

    def test_invalid_geometry(self):
        path = self.root / "invalid.glb"
        path.write_bytes(bytes(32))
        with self.assertRaises(ValueError):
            maps.geometry_counts(path)
