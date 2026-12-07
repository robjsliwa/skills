"""Tests for the feature-map skill's scripts/feature_map_check.py."""

import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from helpers import RepoCase  # noqa: E402

FEATURES = "**Features:** discount-box\n"


def mapped(repo, since="all", **profile):
    repo.profile(since=since, **profile)
    repo.feature()
    repo.index()


class MapStructure(RepoCase):
    def test_Check_NoSince_PrintsNoticeAndExits0(self):
        self.repo.profile(since=None)
        self.repo.index(rows=(("Gone", "gone.md"),))
        code, out = self.repo.map_check()
        self.assertEqual(code, 0, out)
        self.assertIn("feature map not adopted", out)

    def test_Check_GoodMap_Exits0(self):
        mapped(self.repo)
        self.assertPasses(self.repo.map_check(), "checked 1 features, 0 stories covered, 0 failures")

    def test_Check_IndexRowToMissingFile_Fails(self):
        mapped(self.repo)
        self.repo.index(rows=(("Discount box", "discount-box.md"), ("Order total", "order-total.md")))
        self.assertFails(self.repo.map_check(), 'FAIL index: "Order total" points at a missing file: order-total.md')

    def test_Check_FeatureFileNotInIndex_Fails(self):
        mapped(self.repo)
        self.repo.feature(slug="order-total", name="Order total")
        self.assertFails(self.repo.map_check(), "FAIL order-total: not in the index")

    def test_Check_FeatureFilesWithoutIndex_Fails(self):
        self.repo.profile()
        self.repo.feature()
        self.assertFails(self.repo.map_check(), "FAIL index: docs/features/README.md is missing")

    def test_Check_EachMissingSection_Fails(self):
        all_sections = ("Where", "Code", "Setup", "What the user sees", "How to see it")
        for missing in all_sections:
            with self.subTest(missing=missing):
                mapped(self.repo)
                self.repo.feature(sections=tuple(s for s in all_sections if s != missing))
                self.assertFails(self.repo.map_check(), f'FAIL discount-box: missing section "{missing}"')

    def test_Check_SectionsOutOfOrder_Fails(self):
        mapped(self.repo)
        self.repo.feature(sections=("Code", "Where", "Setup", "What the user sees", "How to see it"))
        self.assertFails(self.repo.map_check(), "FAIL discount-box: sections out of order")

    def test_Check_BadStatusLine_Fails(self):
        for status in ("verified", "verified yesterday", "unverified", "works"):
            with self.subTest(status=status):
                mapped(self.repo)
                self.repo.feature(status=status)
                self.assertFails(self.repo.map_check(), "FAIL discount-box: bad status line")

    def test_Check_UnverifiedWithReason_Passes(self):
        mapped(self.repo)
        self.repo.feature(status="unverified: backfilled from 01-01, 01-03")
        self.assertPasses(self.repo.map_check())

    def test_Check_HowToSeeItWithoutNumberedStep_Fails(self):
        mapped(self.repo)
        self.repo.feature(how="Open the cart and look.")
        self.assertFails(self.repo.map_check(), "FAIL discount-box: How to see it has no numbered step")

    def test_Check_NoTitle_Fails(self):
        mapped(self.repo)
        rel = "docs/features/discount-box.md"
        self.repo.write(rel, self.repo.read(rel).replace("# Discount box\n", ""))
        self.assertFails(self.repo.map_check(), "FAIL discount-box: no title")

    def test_Check_CustomFeaturesPath_Honoured(self):
        self.repo.profile(extra_docs="Features: product/map\n")
        self.repo.feature(root="product/map")
        self.repo.index(rows=(("Gone", "gone.md"), ("Discount box", "discount-box.md")), root="product/map")
        self.assertFails(self.repo.map_check(), 'FAIL index: "Gone" points at a missing file: gone.md')

    def test_Check_NotGitRepo_StillRuns(self):
        mapped(self.repo)
        self.assertPasses(self.repo.map_check())


class StoriesAndTheMap(RepoCase):
    def test_Check_CoveredStoryWithoutFeaturesLine_Fails(self):
        mapped(self.repo)
        self.repo.story(status="ready")
        self.assertFails(self.repo.map_check(), "FAIL 01-01: no Features line")

    def test_Check_StoryNamingItsFeature_Passes(self):
        mapped(self.repo)
        self.repo.story(status="done", headers=FEATURES)
        self.assertPasses(self.repo.map_check(), "checked 1 features, 1 stories covered, 0 failures")

    def test_Check_NonReadyStoryNamingMissingFeature_Fails(self):
        mapped(self.repo)
        self.repo.story(status="in-progress", headers="**Features:** discount-box, gift-cards\n")
        self.assertFails(self.repo.map_check(), "FAIL 01-01: names a missing feature: gift-cards")

    def test_Check_ReadyStoryNamingMissingFeature_Passes(self):
        mapped(self.repo)
        self.repo.story(status="ready", headers="**Features:** gift-cards\n")
        self.assertPasses(self.repo.map_check())

    def test_Check_FeaturesNoneWithReason_Passes(self):
        mapped(self.repo)
        self.repo.story(status="done", headers="**Features:** none (spike, nothing to see)\n")
        self.assertPasses(self.repo.map_check())

    def test_Check_FeaturesNoneWithoutReason_Fails(self):
        mapped(self.repo)
        self.repo.story(status="done", headers="**Features:** none\n")
        self.assertFails(self.repo.map_check(), "FAIL 01-01: Features none needs a reason")

    def test_Check_StoryBeforeBaseline_Ignored(self):
        mapped(self.repo, since="shop/01-02")
        self.repo.story(sid="01-01", status="done")
        self.repo.story(sid="01-02", status="ready", headers=FEATURES)
        self.assertPasses(self.repo.map_check(), "1 stories covered")

    def test_Check_ExemptStory_Ignored(self):
        mapped(self.repo, since="shop/01-01", exempt="shop/01-01")
        self.repo.story(sid="01-01", status="done")
        self.assertPasses(self.repo.map_check(), "0 stories covered")

    def test_Check_SliceWithoutFeaturesKey_Fails(self):
        mapped(self.repo)
        self.repo.slice(status="building")
        self.assertFails(self.repo.map_check(), "FAIL 0001: no Features line")

    def test_Check_SliceNamingItsFeature_Passes(self):
        mapped(self.repo)
        self.repo.slice(status="shipping", front="features: discount-box\n")
        self.assertPasses(self.repo.map_check())

    def test_Check_BuildingSliceNamingMissingFeature_Passes(self):
        mapped(self.repo)
        self.repo.slice(status="building", front="features: gift-cards\n")
        self.assertPasses(self.repo.map_check())

    def test_Check_ShippingSliceNamingMissingFeature_Fails(self):
        mapped(self.repo)
        self.repo.slice(status="shipping", front="features: gift-cards\n")
        self.assertFails(self.repo.map_check(), "FAIL 0001: names a missing feature: gift-cards")

    def test_Check_200Stories_UnderTwoSeconds(self):
        mapped(self.repo)
        for i in range(200):
            self.repo.story(sid=f"{i // 50 + 1:02d}-{i % 50 + 1:02d}", status="done", headers=FEATURES)
        start = time.time()
        code, out = self.repo.map_check()
        elapsed = time.time() - start
        self.assertEqual(code, 0, out)
        self.assertIn("200 stories covered", out)
        self.assertLess(elapsed, 2.0, f"took {elapsed:.2f}s")


class Touching(RepoCase):
    def setUp(self):
        super().setUp()
        self.repo.profile()
        self.repo.feature(code="- `src/shop/discount.py` (`apply_code`)\n- `web/templates/` (the cart pages)")
        self.repo.feature(slug="order-total", name="Order total", code="- `src/shop/total.py`\n- `web/static/*.css`")
        self.repo.index(rows=(("Discount box", "discount-box.md"), ("Order total", "order-total.md")))

    def test_Touching_FileListedByAFeature_NamesIt(self):
        code, out = self.repo.map_check("touching", "src/shop/discount.py")
        self.assertEqual(code, 0, out)
        self.assertIn("discount-box", out)
        self.assertNotIn("order-total", out)

    def test_Touching_FileUnderAListedFolderOrGlob_NamesIt(self):
        code, out = self.repo.map_check("touching", "web/templates/cart.html", "web/static/site.css")
        self.assertIn("discount-box", out)
        self.assertIn("order-total", out)

    def test_Touching_NoFeatureListsTheFile_SaysSo(self):
        code, out = self.repo.map_check("touching", "README.md")
        self.assertEqual(code, 0, out)
        self.assertIn("no feature lists these files", out)

    def test_Touching_Record_ReadsItsFilesTable(self):
        self.repo.write("src/shop/total.py", "x = 1\n")
        rel = self.repo.record("docs/planning/shop/proof/01-01.md", [], files=("src/shop/total.py",))
        code, out = self.repo.map_check("touching", "--record", self.repo.path(rel))
        self.assertEqual(code, 0, out)
        self.assertIn("order-total", out)
        self.assertNotIn("discount-box", out)


class NoGit(RepoCase):
    git = False

    def test_Check_OutsideGit_StillRuns(self):
        mapped(self.repo)
        self.assertPasses(self.repo.map_check())


if __name__ == "__main__":
    unittest.main()
