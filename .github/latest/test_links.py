import unittest

from links import RELEASES, download, select


def item(tag, **kwargs):
    return dict({"tag_name": tag, "published_at": "2026-01-01",
                 "draft": False, "prerelease": False}, **kwargs)


class LinksTest(unittest.TestCase):
    def test_stable(self):
        stable = item("ffxiv-v1.10.0")
        housing = item("ffxiv-housing-v0.2.3")
        result = select([[item("ffxiv-v1.9.0"), housing],
                         [stable, item("ffxiv-v2.0.0", draft=True),
                          item("ffxiv-v3.0.0", prerelease=True),
                          item("ffxiv-v4.0.0-test"), item("ffxiv-v5.0.0", published_at=None)]])
        self.assertEqual(result, {"ffxiv": stable, "ffxiv-housing": housing})
        self.assertEqual(select([[]]), {})

    def test_variants(self):
        tag = "xp5-v1.2.0"
        files = [{"state": "uploaded", "name": name,
                  "browser_download_url": f"{RELEASES}/download/{tag}/{name}"}
                 for name in ["XP5-Tall-Live.zip", "XP5-Standard-Live.zip"]]
        release = item(tag, assets=files)
        self.assertEqual(download(release, "", "fallback"), "fallback")
        self.assertEqual(download(release, "standard", ""), files[1]["browser_download_url"])
        files[0]["state"] = "new"
        self.assertEqual(download(release, "tall", "fallback"), "fallback")


if __name__ == "__main__":
    unittest.main()
