import unittest

from links import GAMES, RELEASES, download, select


def item(tag, **kwargs):
    return dict({"tag_name": tag, "published_at": "2026-01-01",
                 "draft": False, "prerelease": False}, **kwargs)


class LinksTest(unittest.TestCase):
    def test_stable(self):
        stable = item("hs1-v1.10.0")
        housing = item("ffxiv-housing-v0.2.3")
        result = select([[item("hs1-v1.9.0"), housing],
                         [stable, item("hs1-v2.0.0", draft=True),
                          item("hs1-v3.0.0", prerelease=True),
                          item("hs1-v4.0.0-test"), item("hs1-v5.0.0", published_at=None)]])
        self.assertEqual(result, {"hs1": stable, "ffxiv-housing": housing})
        self.assertEqual(select([[]]), {})

    def test_housing_only(self):
        self.assertEqual([prefix for prefix, _ in GAMES.values() if prefix.startswith("ffxiv")],
                         ["ffxiv-housing"])

    def test_variants(self):
        tag = "xp5-v1.2.0"
        files = [{"state": "uploaded", "name": name,
                  "browser_download_url": f"{RELEASES}/download/{tag}/{name}"}
                 for name in ["XP5-Tall-Live.zip", "XP5-Standard-Live.zip"]]
        release = item(tag, assets=files)
        self.assertEqual(download(release, "", "fallback"), "fallback")
        self.assertEqual(download(release, "standard", ""), files[1]["browser_download_url"])
        for size in ["Standard", "Tall"]:
            name = f"XP5-{size}-NativeDX9-Live.zip"
            url = f"{RELEASES}/download/{tag}/{name}"
            files.append(dict(state="uploaded", name=name, browser_download_url=url))
            self.assertEqual(download(release, size.lower() + "-native", ""), url)
        self.assertEqual(download(release, "standard", ""), files[1]["browser_download_url"])
        self.assertEqual(download(release, "tall", ""), files[0]["browser_download_url"])
        files[0]["state"] = "new"
        self.assertEqual(download(release, "tall", "fallback"), "fallback")


if __name__ == "__main__":
    unittest.main()
