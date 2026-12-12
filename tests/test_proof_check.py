"""Tests for the prove skill's scripts/proof_check.py.

Names follow Subject_Condition_Outcome. Most drive the script as CI would:
a subprocess, read by exit code and output.
"""

import os
import subprocess
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from helpers import PROOF_CHECK, Repo, RepoCase, acceptance_hash, load_module  # noqa: E402

pc = load_module(PROOF_CHECK, "proof_check")

ACC = ["Total reads 90.00.", "Unknown code shows a message."]
GOOD_ROWS = [
    ("A1", "`cart total SAVE10`", "`90.00`", "`90.00`", "[a1.txt](01-01/a1.txt)"),
    ("A2", "`cart total NOPE`", "That code isn't valid", "That code isn't valid", "[a2.txt](01-01/a2.txt)"),
]
GOOD_ARTIFACTS = {"a1.txt": "total: 90.00\n", "a2.txt": "error: That code isn't valid\n"}
RECORD = "docs/planning/shop/proof/01-01.md"


def proven(repo, rows=None, artifacts=None, acceptance=ACC, status="done", files=()):
    repo.profile()
    repo.story(acceptance=acceptance, status=status)
    repo.record(RECORD, rows if rows is not None else GOOD_ROWS, acceptance=acceptance,
                artifacts=GOOD_ARTIFACTS if artifacts is None else artifacts, files=files)


class ParserAndCli(RepoCase):
    def test_ParseProfile_SectionsAndComments_ReturnsValues(self):
        prof = pc.parse_profile(
            "# Agent profile\n\n## Docs\nPlanning: plans   # where plans live\n\n"
            "## Proof\nSince: shop/02-04, pairing/0007\n"
        )
        self.assertEqual(prof["docs"]["planning"], "plans")
        self.assertEqual(prof["proof"]["since"], "shop/02-04, pairing/0007")

    def test_Check_NoSince_PrintsNoticeAndExits0(self):
        self.repo.profile(since=None)
        self.repo.story()
        code, out = self.repo.proof_check()
        self.assertEqual(code, 0, out)
        self.assertIn("proof not adopted", out)

    def test_Check_NoProfile_PrintsNoticeAndExits0(self):
        self.repo.story()
        code, out = self.repo.proof_check()
        self.assertEqual(code, 0, out)
        self.assertIn("proof not adopted", out)

    def test_AcceptanceLines_Story_NumbersInOrder(self):
        text = "# 01-01: T\n\n## Acceptance\n\n- [ ] First. (R1)\n- [x] Second.\n\n## Out of scope\n- [ ] not one\n"
        self.assertEqual(pc.acceptance_lines(text), [("A1", "First. (R1)"), ("A2", "Second.")])

    def test_AcceptanceLines_ContinuationLines_JoinedToItem(self):
        text = "## Acceptance\n\n- [ ] A story finished with tdd\n  has a record. (R9)\n- [ ] Next.\n"
        self.assertEqual(pc.acceptance_lines(text)[0], ("A1", "A story finished with tdd has a record. (R9)"))


class NotAGitRepo(RepoCase):
    git = False

    def test_Check_NotAGitRepo_Exits2(self):
        self.repo.profile()
        code, out = self.repo.proof_check()
        self.assertEqual(code, 2, out)
        self.assertIn("not a git work tree", out)


class RowChecks(RepoCase):
    def test_Check_DoneStoryWithoutRecord_FailsNamingStory(self):
        self.repo.profile()
        self.repo.story(status="done")
        self.assertFails(self.repo.proof_check(),
                         "FAIL 01-01: no proof record (expected docs/planning/shop/proof/01-01.md)")

    def test_Check_ReadyStoryWithoutRecord_Passes(self):
        self.repo.profile()
        self.repo.story(status="ready")
        self.assertPasses(self.repo.proof_check())

    def test_Check_StoryWithoutAcceptance_FailsNamingStory(self):
        self.repo.profile()
        self.repo.story(status="done", acceptance=())
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: no acceptance lines")

    def test_Check_AcceptanceLineWithoutRow_Fails(self):
        proven(self.repo, rows=GOOD_ROWS[:1])
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: A2 has no row")

    def test_Check_RowWithoutObserved_Fails(self):
        rows = [GOOD_ROWS[0], ("A2", "", "", "", "")]
        proven(self.repo, rows=rows)
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: A2 has no observed value")

    def test_Check_ArtifactMissing_Fails(self):
        proven(self.repo, artifacts={"a1.txt": "total: 90.00\n"})
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: A2 artifact missing: 01-01/a2.txt")

    def test_Check_ValueRowWithoutArtifactLink_Fails(self):
        rows = [GOOD_ROWS[0], ("A2", "`x`", "ok", "ok", "-")]
        proven(self.repo, rows=rows)
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: A2 has no artifact")

    def test_Check_ArtifactOutsideProofFolder_Fails(self):
        self.repo.write("docs/planning/shop/secret.txt", "That code isn't valid\n")
        rows = [GOOD_ROWS[0],
                ("A2", "`x`", "That code isn't valid", "That code isn't valid", "[s](../secret.txt)")]
        proven(self.repo, rows=rows)
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: A2 artifact escapes proof folder")

    def test_Check_ObservedNotInArtifact_Fails(self):
        proven(self.repo, artifacts={"a1.txt": "total: 100.00\n", "a2.txt": GOOD_ARTIFACTS["a2.txt"]})
        self.assertFails(self.repo.proof_check(),
                         "FAIL 01-01: A1 observed value not found in 01-01/a1.txt")

    def test_Check_ObservedDiffersFromExpected_Fails(self):
        rows = [("A1", "`cart total SAVE10`", "`90.00`", "`100.00`", "[a1.txt](01-01/a1.txt)"), GOOD_ROWS[1]]
        proven(self.repo, rows=rows, artifacts={"a1.txt": "total: 100.00\n", "a2.txt": GOOD_ARTIFACTS["a2.txt"]})
        self.assertFails(self.repo.proof_check(), 'FAIL 01-01: A1 expected "90.00", observed "100.00"')

    def test_Check_WhitespaceAndBackticks_IgnoredWhenComparing(self):
        rows = [("A1", "`x`", "`total:   90.00`", "total: 90.00", "[a1.txt](01-01/a1.txt)"), GOOD_ROWS[1]]
        proven(self.repo, rows=rows, artifacts={"a1.txt": "total:\t90.00\n", "a2.txt": GOOD_ARTIFACTS["a2.txt"]})
        self.assertPasses(self.repo.proof_check())

    def test_Check_NotRunRow_PassesAndIsCounted(self):
        rows = [GOOD_ROWS[0],
                ("A2", "Apply on a phone", "90.00", "not run: needs a phone. Step: open /cart, expect 90.00", "-")]
        proven(self.repo, rows=rows)
        self.assertPasses(self.repo.proof_check(), "1 not run rows, 0 failures")

    def test_Check_NotRunWithoutReason_Fails(self):
        rows = [GOOD_ROWS[0], ("A2", "Apply on a phone", "90.00", "not run:", "-")]
        proven(self.repo, rows=rows)
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: A2 not run needs a reason")

    def test_Check_ExtraRowBeyondAcceptance_HeldToTheSameRules(self):
        rows = GOOD_ROWS + [("F1", "order-total: How to see it", "`190.00`", "`180.00`", "[f1.txt](01-01/f1.txt)")]
        arts = dict(GOOD_ARTIFACTS, **{"f1.txt": "180.00\n"})
        proven(self.repo, rows=rows, artifacts=arts)
        self.assertFails(self.repo.proof_check(), 'FAIL 01-01: F1 expected "190.00", observed "180.00"')

    def test_Check_ProvenStory_Exits0(self):
        proven(self.repo)
        self.assertPasses(self.repo.proof_check(), "checked 1 stories, 1 covered, 0 not run rows, 0 failures")

    def test_Check_SubcommandCheck_SameAsDefault(self):
        proven(self.repo)
        self.assertPasses(self.repo.proof_check("check"))

    def test_Check_SameIdInTwoSlugs_FailNamesTheSlug(self):
        self.repo.profile()
        self.repo.story(slug="shop", status="done")
        self.repo.story(slug="billing", status="done")
        self.assertFails(self.repo.proof_check(), "FAIL billing/01-01: no proof record")


def stamped_story(repo, status="in-progress", acceptance=ACC):
    """A committed base, a story, then one changed and one new file."""
    repo.profile()
    repo.write("src/discount.py", "RATE = 10\n")
    base = repo.commit("base")
    rel = repo.story(acceptance=acceptance, status=status, headers=f"**Base:** {base}\n")
    repo.write("src/discount.py", "RATE = 15\n")
    repo.write("web/cart.html", "<p>total</p>\n")
    return rel, base


class Stamp(RepoCase):
    def stamp(self, *args):
        return self.repo.proof_check("stamp", *args)

    def test_Stamp_ChangedAndUntrackedFiles_ListedWithBlobs(self):
        rel, base = stamped_story(self.repo)
        code, out = self.stamp(rel)
        self.assertEqual(code, 0, out)
        record = self.repo.read(RECORD)
        blob = self.repo.git("hash-object", "src/discount.py")[:10]
        self.assertIn(f"| src/discount.py | {blob} |", record)
        self.assertIn("| web/cart.html | ", record)
        self.assertIn(f"**Base:** {base}", record)

    def test_Stamp_DocsRootsExcluded(self):
        rel, _ = stamped_story(self.repo)
        self.repo.write("docs/features/discount-box.md", "# Discount box\n")
        self.repo.write("docs/pairing/STATE.md", "# state\n")
        self.repo.write("docs/adr/0007-rates.md", "# 7. Rates\n")
        self.stamp(rel)
        files = self.repo.read(RECORD).split("## Files")[1].split("## Checks")[0]
        self.assertNotIn("docs/planning", files)
        self.assertNotIn("docs/features", files)
        self.assertNotIn("docs/pairing", files)
        self.assertIn("docs/adr/0007-rates.md", files)

    def test_Stamp_DirtyTree_CommitMarkedDirty(self):
        rel, base = stamped_story(self.repo)
        self.stamp(rel)
        self.assertIn(f"**Commit:** {base}+dirty", self.repo.read(RECORD))

    def test_Stamp_CleanTree_CommitNotMarkedDirty(self):
        rel, _ = stamped_story(self.repo)
        head = self.repo.commit("work")
        self.stamp(rel)
        self.assertIn(f"**Commit:** {head}\n", self.repo.read(RECORD))

    def test_Stamp_NewRecord_PrefillsOneRowPerAcceptanceLine(self):
        rel, _ = stamped_story(self.repo)
        self.stamp(rel)
        record = self.repo.read(RECORD)
        self.assertIn("| A1 |", record)
        self.assertIn("| A2 |", record)
        self.assertIn("## Would not catch", record)
        self.assertIn("|\n\n## Checks", record)
        self.assertIn(f"**Acceptance:** 2 lines, hash {acceptance_hash(ACC)}", record)

    def test_Stamp_ExistingRecord_KeepsChecksRows(self):
        rel, _ = stamped_story(self.repo)
        self.repo.record(RECORD, GOOD_ROWS, acceptance=ACC, artifacts=GOOD_ARTIFACTS, commit="0000000")
        self.stamp(rel)
        record = self.repo.read(RECORD)
        self.assertIn("[a2.txt](01-01/a2.txt)", record)
        self.assertNotIn("0000000", record)
        self.assertEqual(record.count("## Checks"), 1)
        self.assertEqual(record.count("## Files"), 1)

    def test_Stamp_StoryWithoutProofLine_GainsIt(self):
        rel, base = stamped_story(self.repo)
        self.stamp(rel)
        story = self.repo.read(rel)
        self.assertIn(f"**Base:** {base}\n**Proof:** ../proof/01-01.md\n", story)
        self.stamp(rel)
        self.assertEqual(self.repo.read(rel).count("**Proof:**"), 1)

    def test_Stamp_BySlugAndId_FindsTheStory(self):
        stamped_story(self.repo)
        code, out = self.stamp("shop/01-01")
        self.assertEqual(code, 0, out)
        self.assertTrue(os.path.isfile(self.repo.path(RECORD)))

    def test_Stamp_BaseFlag_OverridesTheStory(self):
        rel, _ = stamped_story(self.repo)
        head = self.repo.commit("work")
        self.repo.write("late.txt", "x\n")
        self.stamp(rel, "--base", head)
        files = self.repo.read(RECORD).split("## Files")[1].split("## Checks")[0]
        self.assertIn("late.txt", files)
        self.assertNotIn("src/discount.py", files)

    def test_Stamp_NoBase_Exits2(self):
        self.repo.profile()
        rel = self.repo.story(status="in-progress")
        self.repo.commit("only commit")
        self.repo.git("branch", "-m", "trunk")
        code, out = self.stamp(rel)
        self.assertEqual(code, 2, out)
        self.assertIn("no base: pass --base or add **Base:** to the story", out)

    def test_Stamp_UnknownStory_Exits2(self):
        self.repo.profile()
        code, out = self.stamp("shop/09-09")
        self.assertEqual(code, 2, out)
        self.assertIn("no story", out)

    def test_Stamp_ThenFilledRows_CheckPasses(self):
        rel, _ = stamped_story(self.repo)
        self.stamp(rel)
        record = self.repo.read(RECORD)
        head, _, _ = record.partition("## Checks")
        self.repo.record("tmp/x.md", GOOD_ROWS, stamped=False)
        rows = self.repo.read("tmp/x.md").partition("## Checks")[2]
        os.remove(self.repo.path("tmp/x.md"))
        self.repo.write(RECORD, head + "## Checks" + rows)
        for name, text in GOOD_ARTIFACTS.items():
            self.repo.write(f"docs/planning/shop/proof/01-01/{name}", text)
        self.assertPasses(self.repo.proof_check())


class Staleness(RepoCase):
    FILES = ("src/discount.py", "web/cart.html")

    def proven_open(self, status="in-progress"):
        rel, base = stamped_story(self.repo, status=status)
        self.repo.record(RECORD, GOOD_ROWS, acceptance=ACC, artifacts=GOOD_ARTIFACTS,
                         files=self.FILES, commit="9c41e07")
        return rel

    def test_Check_FreshStamp_Passes(self):
        self.proven_open()
        self.assertPasses(self.repo.proof_check())

    def test_Check_StampedFileEdited_FailsNamingSha(self):
        self.proven_open()
        self.repo.write("web/cart.html", "<p>total</p>\n<!-- fix -->\n")
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: stale since 9c41e07: web/cart.html changed")

    def test_Check_StampedFileDeleted_FailsAsStale(self):
        self.proven_open()
        os.remove(self.repo.path("web/cart.html"))
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: stale since 9c41e07: web/cart.html changed")

    def test_Check_DoneStoryOnABranch_StillCheckedForStaleness(self):
        self.proven_open(status="done")
        self.repo.git("checkout", "-q", "-b", "feat/discount")
        self.repo.commit("story and proof")
        self.repo.write("web/cart.html", "<p>changed after proof</p>\n")
        self.assertFails(self.repo.proof_check(), "stale since 9c41e07: web/cart.html changed")

    def test_Check_MergedStoryWithEditedFile_NotStale(self):
        self.proven_open(status="done")
        self.repo.commit("story and proof, on main")
        self.repo.write("web/cart.html", "<p>a later story changed this</p>\n")
        self.assertPasses(self.repo.proof_check())

    def test_Check_AcceptanceEditedAfterStamp_Fails(self):
        rel = self.proven_open(status="done")
        self.repo.commit("merged")
        text = self.repo.read(rel).replace("Total reads 90.00.", "Total reads 80.00.")
        self.repo.write(rel, text)
        self.assertFails(self.repo.proof_check(),
                         "FAIL 01-01: acceptance changed since stamp (2 lines now, 2 stamped)")

    def test_Check_TickingAcceptanceBoxes_DoesNotChangeTheHash(self):
        rel = self.proven_open()
        self.repo.write(rel, self.repo.read(rel).replace("- [ ]", "- [x]"))
        self.assertPasses(self.repo.proof_check())

    def test_Check_RecordWithoutStamp_Fails(self):
        self.repo.profile()
        self.repo.story(acceptance=ACC, status="done")
        self.repo.record(RECORD, GOOD_ROWS, artifacts=GOOD_ARTIFACTS, stamped=False)
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: record not stamped")

    def test_Check_DefaultBranchFlag_DecidesWhatIsOpen(self):
        self.proven_open(status="done")
        self.repo.commit("story and proof")
        self.repo.git("branch", "release")
        self.repo.write("extra.txt", "x\n")
        self.repo.commit("one more on main")
        self.repo.write("web/cart.html", "<p>edited</p>\n")
        self.assertPasses(self.repo.proof_check())
        self.assertPasses(self.repo.proof_check("--default-branch", "release"))
        self.repo.git("checkout", "-q", "-b", "feat/x", "HEAD~1")
        self.repo.write(RECORD, self.repo.read(RECORD) + "\nre-recorded\n")
        self.repo.write("web/cart.html", "<p>edited</p>\n")
        self.assertFails(self.repo.proof_check("--default-branch", "release"), "stale since 9c41e07")


SLICE_RECORD = "docs/pairing/proof/0001.md"
SLICE_ACC = ["Totals add up. Check: `make t`", "Halves round to even. Check: the table test"]
SLICE_ITEMS = ("A1. Totals add up.\n      Check: `make t`", "A2. Halves round to even. Check: the table test")
SLICE_ROWS = [
    ("A1", "`make t`", "ok", "ok", "[a1.txt](0001/a1.txt)"),
    ("A2", "table test", "6 cases pass", "performed by Dana: 6 cases pass", "-"),
]


class SlicesAndOlderStories(RepoCase):
    def test_AcceptanceLines_Slice_KeepsANumbers(self):
        text = "## Acceptance\n- [ ] A1. Totals add up.\n      Check: `make t`\n- [ ] A3. Halves round.\n"
        self.assertEqual(pc.acceptance_lines(text),
                         [("A1", "Totals add up. Check: `make t`"), ("A3", "Halves round.")])

    def test_AcceptanceLines_V1AcceptanceCriteriaHeading_Parsed(self):
        text = "# 01-01: Old\n\n## Acceptance criteria\n\n- [ ] It works.\n\n## TDD plan\n"
        self.assertEqual(pc.acceptance_lines(text), [("A1", "It works.")])

    def test_AcceptanceLines_HeadingInsideAFence_Ignored(self):
        text = "## Notes\n```markdown\n## Acceptance\n- [ ] not real\n```\n\n## Acceptance\n- [ ] Real.\n"
        self.assertEqual(pc.acceptance_lines(text), [("A1", "Real.")])

    def test_Check_V1StoryWithoutTasks_CheckedLikeAnyOther(self):
        self.repo.profile()
        self.repo.story(status="done", heading="## Acceptance criteria", tasks=False)
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: no proof record")

    def test_Check_ShippingSliceWithoutRecord_Fails(self):
        self.repo.profile()
        self.repo.slice(status="shipping")
        self.assertFails(self.repo.proof_check(),
                         "FAIL 0001: no proof record (expected docs/pairing/proof/0001.md)")

    def test_Check_BuildingSliceWithoutRecord_Passes(self):
        self.repo.profile()
        self.repo.slice(status="building")
        self.assertPasses(self.repo.proof_check())

    def test_Check_ProvenSlice_Passes(self):
        self.repo.profile()
        self.repo.slice(status="shipping", acceptance=SLICE_ITEMS)
        self.repo.record(SLICE_RECORD, SLICE_ROWS, acceptance=SLICE_ACC, artifacts={"a1.txt": "ok\n"})
        self.assertPasses(self.repo.proof_check())

    def test_Check_MergedSliceWithEditedFile_NotStale(self):
        self.repo.profile()
        self.repo.write("total.go", "package x\n")
        self.repo.slice(status="merged", acceptance=SLICE_ITEMS)
        self.repo.record(SLICE_RECORD, SLICE_ROWS, acceptance=SLICE_ACC, artifacts={"a1.txt": "ok\n"},
                         files=("total.go",))
        self.repo.commit("merged")
        self.repo.write("total.go", "package y\n")
        self.assertPasses(self.repo.proof_check())

    def test_Check_ShippingSliceWithEditedFile_Stale(self):
        self.repo.profile()
        self.repo.write("total.go", "package x\n")
        self.repo.slice(status="shipping", acceptance=SLICE_ITEMS)
        self.repo.record(SLICE_RECORD, SLICE_ROWS, acceptance=SLICE_ACC, artifacts={"a1.txt": "ok\n"},
                         files=("total.go",))
        self.repo.commit("committed on main, still shipping")
        self.repo.write("total.go", "package y\n")
        self.assertFails(self.repo.proof_check(), "FAIL 0001: stale since abc1234: total.go changed")

    def test_Stamp_Slice_UsesFrontMatterBaseAndWritesProofKey(self):
        self.repo.profile()
        self.repo.write("total.go", "package x\n")
        base = self.repo.commit("base")
        rel = self.repo.slice(status="building", base=base, acceptance=SLICE_ITEMS)
        self.repo.write("total.go", "package y\n")
        code, out = self.repo.proof_check("stamp", "pairing/0001")
        self.assertEqual(code, 0, out)
        record = self.repo.read(SLICE_RECORD)
        self.assertIn(f"**Base:** {base}", record)
        self.assertIn("| total.go |", record)
        self.assertIn("| A2 |", record)
        self.assertIn("\nproof: ../proof/0001.md\n---\n", self.repo.read(rel))


TRACKER_RECORD = "docs/planning/shop/proof/142.md"
ISSUE_BODY = ("# Owner applies a discount\n\n**Serves:** R1\n\n## Scenario\n\nMaya has a voucher.\n\n"
              "## Acceptance\n\n- [ ] Total reads 90.00.\n\n## Tasks\n\n- [ ] T1: secret design detail\n")
ISSUE_ACCEPTANCE = "## Acceptance\n\n- [ ] Total reads 90.00.\n"
TRACKER_ROWS = [("A1", "`cart total SAVE10`", "`90.00`", "`90.00`", "[a1.txt](142/a1.txt)")]


class TrackerAndPerformedBy(RepoCase):
    def test_Check_TrackerRecord_UsesItsSavedAcceptanceLines(self):
        self.repo.profile()
        self.repo.record(TRACKER_RECORD, TRACKER_ROWS, acceptance=["Total reads 90.00."],
                         artifacts={"a1.txt": "90.00\n", "acceptance.md": ISSUE_ACCEPTANCE})
        self.assertPasses(self.repo.proof_check(),
                          "checked 1 stories, 1 covered, 1 tracker records, 0 not run rows, 0 failures")
        self.repo.write("docs/planning/shop/proof/142/acceptance.md", ISSUE_ACCEPTANCE + "- [ ] A second line.\n")
        self.assertFails(self.repo.proof_check(), "FAIL 142: A2 has no row")

    def test_Check_TrackerRecordWithoutSavedAcceptance_Fails(self):
        self.repo.profile()
        self.repo.record(TRACKER_RECORD, TRACKER_ROWS, acceptance=["Total reads 90.00."],
                         artifacts={"a1.txt": "90.00\n"})
        self.assertFails(self.repo.proof_check(), "FAIL 142: no saved acceptance lines (expected docs/planning/shop/proof/142/acceptance.md)")

    def test_Stamp_AcceptanceFrom_SavesOnlyTheAcceptanceLines(self):
        self.repo.profile()
        self.repo.write("app.py", "x = 1\n")
        base = self.repo.commit("base")
        self.repo.write("app.py", "x = 2\n")
        self.repo.write("/".join(["tmp", "issue.md"]), ISSUE_BODY)
        issue = self.repo.path("tmp/issue.md")
        code, out = self.repo.proof_check("stamp", "shop/142", "--acceptance-from", issue, "--base", base)
        self.assertEqual(code, 0, out)
        saved = self.repo.read("docs/planning/shop/proof/142/acceptance.md")
        self.assertEqual(saved, "## Acceptance\n\n- [ ] Total reads 90.00.\n")
        self.assertFalse(os.path.exists(self.repo.path("docs/planning/shop/proof/142/story.md")))
        record = self.repo.read(TRACKER_RECORD)
        self.assertIn("# Proof 142: Owner applies a discount\n", record)
        self.assertNotIn("secret design detail", saved + record)
        self.assertIn("**Acceptance:** 1 lines", record)
        self.assertIn("| app.py |", record)
        self.assertIn("| A1 |", record)

    def test_Stamp_TrackerStoryAgain_ReusesSavedAcceptance(self):
        self.repo.profile()
        base = self.repo.commit("base")
        self.repo.record(TRACKER_RECORD, TRACKER_ROWS, acceptance=["Total reads 90.00."],
                         artifacts={"a1.txt": "90.00\n", "acceptance.md": ISSUE_ACCEPTANCE})
        code, out = self.repo.proof_check("stamp", "shop/142", "--base", base)
        self.assertEqual(code, 0, out)
        self.assertIn("[a1.txt](142/a1.txt)", self.repo.read(TRACKER_RECORD))

    def test_Check_PerformedByRow_PassesWithoutArtifact(self):
        rows = [GOOD_ROWS[0], ("A2", "Apply on a phone", "That code isn't valid",
                               "performed by Dana: That code isn't valid", "-")]
        proven(self.repo, rows=rows)
        self.assertPasses(self.repo.proof_check())

    def test_Check_PerformedByRowThatDisagrees_Fails(self):
        rows = [GOOD_ROWS[0], ("A2", "Apply on a phone", "That code isn't valid",
                               "performed by Dana: a blank page", "-")]
        proven(self.repo, rows=rows)
        self.assertFails(self.repo.proof_check(),
                         'FAIL 01-01: A2 expected "That code isn\'t valid", observed "a blank page"')

    def test_Check_EscapedPipeInCell_ParsedAsOneCell(self):
        rows = [("A1", r"`cart total \| grep total`", "`90.00`", "`90.00`", "[a1.txt](01-01/a1.txt)"),
                GOOD_ROWS[1]]
        proven(self.repo, rows=rows)
        self.assertPasses(self.repo.proof_check())


class BaselineAndSpeed(RepoCase):
    def test_Check_StoryBeforeBaseline_Skipped(self):
        self.repo.profile(since="shop/01-03")
        self.repo.story(sid="01-01", status="done")
        self.repo.story(sid="01-02", status="done")
        self.assertPasses(self.repo.proof_check(), "checked 2 stories, 0 covered")

    def test_Check_StoryAtOrAfterBaseline_Covered(self):
        self.repo.profile(since="shop/01-03")
        self.repo.story(sid="01-03", status="done")
        self.repo.story(sid="02-01", status="done")
        code, out = self.repo.proof_check()
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL 01-03: no proof record", out)
        self.assertIn("FAIL 02-01: no proof record", out)

    def test_Check_ExemptStory_Skipped(self):
        self.repo.profile(since="shop/01-01", exempt="shop/01-02")
        self.repo.story(sid="01-01", status="ready")
        self.repo.story(sid="01-02", status="done")
        self.assertPasses(self.repo.proof_check(), "checked 2 stories, 1 covered")

    def test_Check_SlugWithoutBaselineEntry_Covered(self):
        self.repo.profile(since="shop/01-03")
        self.repo.story(slug="billing", sid="01-01", status="done")
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: no proof record")

    def test_Check_SliceBeforePairingBaseline_Skipped(self):
        self.repo.profile(since="shop/01-01, pairing/0002")
        self.repo.slice(num="0001", status="merged")
        self.assertPasses(self.repo.proof_check(), "checked 1 stories, 0 covered")

    def test_Check_200Stories_UnderTwoSeconds(self):
        self.repo.profile()
        self.repo.write("src/app.py", "x = 1\n")
        for i in range(200):
            sid = f"{i // 50 + 1:02d}-{i % 50 + 1:02d}"
            self.repo.story(sid=sid, acceptance=ACC, status="in-progress" if i % 2 else "done")
            arts = {k.replace("01-01", sid): v for k, v in GOOD_ARTIFACTS.items()}
            rows = [tuple(c.replace("01-01", sid) for c in r) for r in GOOD_ROWS]
            self.repo.record(f"docs/planning/shop/proof/{sid}.md", rows, acceptance=ACC,
                             artifacts=arts, files=("src/app.py",))
        start = time.time()
        code, out = self.repo.proof_check()
        elapsed = time.time() - start
        self.assertEqual(code, 0, out)
        self.assertIn("checked 200 stories, 200 covered", out)
        self.assertLess(elapsed, 2.0, f"took {elapsed:.2f}s")


class ReviewFindings(RepoCase):
    """Each of these was a finding in the review of the change that added the script."""

    FILES = ("src/discount.py", "web/cart.html")

    def proven_open(self, **kw):
        stamped_story(self.repo)
        self.repo.record(RECORD, GOOD_ROWS, acceptance=ACC, artifacts=GOOD_ARTIFACTS,
                         files=kw.pop("files", self.FILES), commit="9c41e07", **kw)

    def test_Stamp_ProofLinkOutsideTheRepo_RefusesToWrite(self):
        self.repo.profile()
        outside = os.path.join(os.path.dirname(self.repo.root), "victim-" + os.path.basename(self.repo.root) + ".md")
        self.addCleanup(lambda: os.path.exists(outside) and os.remove(outside))
        link = os.path.relpath(outside, self.repo.path("docs/planning/shop/stories"))
        rel = self.repo.story(status="in-progress", headers=f"**Proof:** [p]({link})\n")
        code, out = self.repo.proof_check("stamp", rel, "--base", "HEAD")
        self.assertEqual(code, 2, out)
        self.assertIn("escapes the repo", out)
        self.assertFalse(os.path.exists(outside))

    def test_Check_ProofLinkOutsideTheRepo_Fails(self):
        self.repo.profile()
        self.repo.story(status="done", headers="**Proof:** ../../../../../elsewhere/p.md\n")
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: proof link escapes the repo")

    def test_Check_StampedPathOutsideTheRepo_FailsWithoutHashingIt(self):
        secret = os.path.join(os.path.dirname(self.repo.root), "secret-" + os.path.basename(self.repo.root))
        with open(secret, "w") as fh:
            fh.write("token\n")
        self.addCleanup(os.remove, secret)
        self.proven_open()
        text = self.repo.read(RECORD).replace("| web/cart.html |", f"| ../{os.path.basename(secret)} | 0000000000 |\n| web/cart.html |")
        self.repo.write(RECORD, text)
        code, out = self.repo.proof_check()
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL 01-01: stamped path escapes the repo", out)
        self.assertNotIn("->", out)

    def test_Check_BlankBlob_Fails(self):
        self.proven_open()
        text = self.repo.read(RECORD)
        import re
        self.repo.write(RECORD, re.sub(r"\| web/cart.html \| \w+ \|", "| web/cart.html |  |", text))
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: bad blob for web/cart.html")

    def test_Check_ChangedFileMissingFromTheStamp_Fails(self):
        self.proven_open(files=("src/discount.py",))
        self.assertFails(self.repo.proof_check(),
                         "FAIL 01-01: stale since 9c41e07: web/cart.html changed and is not in the stamp")

    def test_Check_NewFileAfterTheStamp_Fails(self):
        self.proven_open()
        self.repo.write("src/late.py", "x = 1\n")
        self.assertFails(self.repo.proof_check(), "src/late.py changed and is not in the stamp")

    def test_Check_BaseNotInThisClone_Fails(self):
        self.proven_open(base="0123456")
        self.assertFails(self.repo.proof_check(), "FAIL 01-01: base 0123456 is not a commit in this clone")

    def test_Check_NoDefaultBranch_FailsInsteadOfSkippingStaleness(self):
        proven(self.repo)
        self.repo.commit("story and proof")
        self.repo.git("branch", "-m", "feat-only")
        code, out = self.repo.proof_check()
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL repo: no default branch found", out)
        self.assertPasses(self.repo.proof_check("--default-branch", "feat-only"))

    def test_Check_PerformedByRows_AreCountedInANote(self):
        rows = [GOOD_ROWS[0], ("A2", "on a phone", "That code isn't valid", "performed by Dana: That code isn't valid", "-")]
        proven(self.repo, rows=rows)
        code, out = self.repo.proof_check()
        self.assertEqual(code, 0, out)
        self.assertIn("note: 1 rows were performed by a person, with no saved output", out)


class ReviewRoundTwo(RepoCase):
    FILES = ("src/discount.py", "web/cart.html")

    def test_Stamp_AcceptanceFileIsASymlinkOutOfTheRepo_RefusesToWrite(self):
        self.repo.profile()
        victim = os.path.join(os.path.dirname(self.repo.root), "victim2-" + os.path.basename(self.repo.root))
        with open(victim, "w") as fh:
            fh.write("keep me\n")
        self.addCleanup(os.remove, victim)
        os.makedirs(self.repo.path("docs/planning/shop/proof/142"))
        os.symlink(victim, self.repo.path("docs/planning/shop/proof/142/acceptance.md"))
        self.repo.write("tmp/issue.md", ISSUE_BODY)
        code, out = self.repo.proof_check("stamp", "shop/142", "--acceptance-from", self.repo.path("tmp/issue.md"),
                                          "--base", "HEAD")
        self.assertEqual(code, 2, out)
        self.assertIn("escapes the repo", out)
        with open(victim) as fh:
            self.assertEqual(fh.read(), "keep me\n")

    def test_Check_RecordBaseDiffersFromTheStorysBase_Fails(self):
        rel, base = stamped_story(self.repo)
        self.repo.commit("work")
        self.repo.record(RECORD, GOOD_ROWS, acceptance=ACC, artifacts=GOOD_ARTIFACTS, files=(), commit="9c41e07",
                         base=self.repo.git("rev-parse", "--short", "HEAD"))
        self.assertFails(self.repo.proof_check(), f"FAIL 01-01: record base differs from the story's Base ({base})")

    def test_Check_ProofLinkThroughASymlinkedFolder_StillOpen(self):
        stamped_story(self.repo, status="done")
        self.repo.record(RECORD, GOOD_ROWS, acceptance=ACC, artifacts=GOOD_ARTIFACTS, files=self.FILES, commit="9c41e07")
        os.symlink("proof", self.repo.path("docs/planning/shop/p2"))
        story = "docs/planning/shop/stories/01-01-a-story.md"
        self.repo.write(story, self.repo.read(story).replace("**Serves:** R1\n", "**Serves:** R1\n**Proof:** ../p2/01-01.md\n"))
        self.repo.write("web/cart.html", "<p>changed after proof</p>\n")
        self.assertFails(self.repo.proof_check(), "stale since 9c41e07: web/cart.html changed")

    def test_Stamp_NonAsciiFileName_StampedAndWatched(self):
        rel, _ = stamped_story(self.repo)
        self.repo.write("src/café.py", "x = 1\n")
        code, out = self.repo.proof_check("stamp", rel)
        self.assertEqual(code, 0, out)
        record = self.repo.read(RECORD)
        self.assertIn("| src/café.py | ", record)
        self.assertNotIn("| src/café.py | - |", record)
        self.repo.write("src/café.py", "x = 2\n")
        code, out = self.repo.proof_check()
        self.assertIn("src/café.py changed", out)

    def test_Check_StampedPathUnderDotGit_Refused(self):
        stamped_story(self.repo)
        self.repo.record(RECORD, GOOD_ROWS, acceptance=ACC, artifacts=GOOD_ARTIFACTS, files=self.FILES, commit="9c41e07")
        text = self.repo.read(RECORD).replace("| web/cart.html |", "| .git/config | 0000000000 |\n| web/cart.html |")
        self.repo.write(RECORD, text)
        code, out = self.repo.proof_check()
        self.assertIn("FAIL 01-01: stamped path escapes the repo: .git/config", out)
        self.assertNotIn("0000000000 ->", out)


class ReviewRoundThree(RepoCase):
    FILES = ("src/discount.py", "web/cart.html")

    def test_Stamp_FileNameWithAQuoteOrPipe_StampedAndWatched(self):
        rel, _ = stamped_story(self.repo)
        for name in ('src/q"x.py', "src/a|b.py"):
            self.repo.write(name, "x = 1\n")
        code, out = self.repo.proof_check("stamp", rel)
        self.assertEqual(code, 0, out)
        self.assertPassesStaleness()
        for name in ('src/q"x.py', "src/a|b.py"):
            self.repo.write(name, "x = 2\n")
            code, out = self.repo.proof_check()
            self.assertIn(f"{name} changed (", out)
            self.repo.write(name, "x = 1\n")

    def assertPassesStaleness(self):
        code, out = self.repo.proof_check()
        self.assertNotIn("stale since", out, out)
        self.assertNotIn("bad blob", out, out)

    def test_Check_StampedPathUnderDotGitInAnotherCase_NeverHashed(self):
        stamped_story(self.repo)
        self.repo.record(RECORD, GOOD_ROWS, acceptance=ACC, artifacts=GOOD_ARTIFACTS, files=self.FILES, commit="9c41e07")
        text = self.repo.read(RECORD).replace("| web/cart.html |", "| .GIT/config | 0000000000 |\n| web/cart.html |")
        self.repo.write(RECORD, text)
        code, out = self.repo.proof_check()
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL 01-01: stamped path escapes the repo: .GIT/config", out)

    def test_Stamp_AcceptanceFileIsASymlinkInsideTheRepo_RefusesToWrite(self):
        self.repo.profile()
        self.repo.write("Makefile", "all:\n")
        os.makedirs(self.repo.path("docs/planning/shop/proof/142"))
        os.symlink(self.repo.path("Makefile"), self.repo.path("docs/planning/shop/proof/142/acceptance.md"))
        self.repo.write("tmp/issue.md", ISSUE_BODY)
        code, out = self.repo.proof_check("stamp", "shop/142", "--acceptance-from", self.repo.path("tmp/issue.md"),
                                          "--base", "HEAD")
        self.assertEqual(code, 2, out)
        self.assertIn("symlink", out)
        self.assertEqual(self.repo.read("Makefile"), "all:\n")

    def test_Commits_PrefixOfAnotherString_IsNotTheSameCommit(self):
        self.repo.profile()
        short = self.repo.git("rev-parse", "--short", "HEAD")
        full = self.repo.git("rev-parse", "HEAD")
        commits = pc.Commits(self.repo.root, [short, full, short + "0123", "main"])
        self.assertTrue(commits.same(short, full))
        self.assertTrue(commits.same("main", short))
        self.assertFalse(commits.same(short, short + "0123"))
        self.assertIsNone(commits.resolve(short + "0123"))

    def test_Stamp_BaseFlagOnAStoryWithAnotherBase_KeepsTheStoryInStep(self):
        rel, base = stamped_story(self.repo)
        later = self.repo.commit("lesson base")
        self.repo.write("src/discount.py", "RATE = 20\n")
        code, out = self.repo.proof_check("stamp", rel, "--base", later)
        self.assertEqual(code, 0, out)
        story = self.repo.read(rel)
        self.assertIn(f"**Base:** {later}\n", story)
        self.assertNotIn(f"**Base:** {base}\n", story)
        self.assertEqual(story.count("**Base:**"), 1)
        code, out = self.repo.proof_check()
        self.assertNotIn("record base differs", out)

    def test_Stamp_BaseFlagOnASliceWithAnotherBase_RefusesAndLeavesTheSliceAlone(self):
        self.repo.profile()
        self.repo.write("total.go", "package x\n")
        first = self.repo.commit("first")
        rel = self.repo.slice(status="building", front="")
        text = self.repo.read(rel).replace("status: building\n", f"status: building\nbase: {first}           # merge base with main\n")
        self.repo.write(rel, text)
        later = self.repo.commit("later")
        code, out = self.repo.proof_check("stamp", rel, "--base", later)
        self.assertEqual(code, 2, out)
        self.assertIn(f"the slice's base is {first}", out)
        self.assertEqual(self.repo.read(rel), text)
        self.assertFalse(os.path.exists(self.repo.path(SLICE_RECORD)))

    def test_Stamp_BaseFlagNamingTheSameCommitAnotherWay_LeavesTheLineAndItsCommentAlone(self):
        self.repo.profile()
        self.repo.write("total.go", "package x\n")
        first = self.repo.commit("first")
        rel = self.repo.slice(status="building", front="")
        text = self.repo.read(rel).replace("status: building\n", f"status: building\nbase: {first}           # merge base with main\n")
        self.repo.write(rel, text)
        self.repo.write("total.go", "package y\n")
        code, out = self.repo.proof_check("stamp", rel, "--base", self.repo.git("rev-parse", first))
        self.assertEqual(code, 0, out)
        self.assertIn(f"base: {first}           # merge base with main\n", self.repo.read(rel))
        code, out = self.repo.proof_check()
        self.assertNotIn("record base differs", out)

    def test_Stamp_SliceWithoutABase_GainsTheOneUsed(self):
        self.repo.profile()
        first = self.repo.commit("first")
        rel = self.repo.slice(status="building")
        code, out = self.repo.proof_check("stamp", rel, "--base", first)
        self.assertEqual(code, 0, out)
        self.assertIn(f"\nbase: {first}\n", self.repo.read(rel))

    def test_Stamp_StoryWithoutABaseLine_GainsTheBaseTheStampFellBackTo(self):
        self.repo.profile()
        fork = self.repo.git("rev-parse", "--short", "HEAD")
        self.repo.git("checkout", "-q", "-b", "feat/x")
        rel = self.repo.story(status="in-progress")
        self.repo.write("src/a.py", "x = 1\n")
        self.repo.commit("work")
        code, out = self.repo.proof_check("stamp", rel)
        self.assertEqual(code, 0, out)
        story = self.repo.read(rel)
        self.assertEqual(story.count("**Base:**"), 1)
        base_line = [l for l in story.splitlines() if l.startswith("**Base:**")][0]
        self.assertTrue(base_line.split()[1].startswith(fork) or fork.startswith(base_line.split()[1][:7]), base_line)
        code, out = self.repo.proof_check()
        self.assertNotIn("record base differs", out)
        self.assertNotIn("is not in the stamp", out)

    def test_Stamp_StoryBaseSpelledAnotherWay_LineLeftAlone(self):
        rel, base = stamped_story(self.repo)
        code, out = self.repo.proof_check("stamp", rel, "--base", self.repo.git("rev-parse", base))
        self.assertEqual(code, 0, out)
        self.assertIn(f"**Base:** {base}\n", self.repo.read(rel))


class AfterTheReview(RepoCase):
    """Gaps found reading the round 3 fixes again, before the PR merged."""

    def test_Stamp_AcceptanceFileIsADanglingSymlinkInsideTheRepo_RefusesToWrite(self):
        self.repo.profile()
        os.makedirs(self.repo.path("docs/planning/shop/proof/142"))
        os.symlink(self.repo.path("src/planted.py"), self.repo.path("docs/planning/shop/proof/142/acceptance.md"))
        self.repo.write("tmp/issue.md", ISSUE_BODY)
        code, out = self.repo.proof_check("stamp", "shop/142", "--acceptance-from", self.repo.path("tmp/issue.md"),
                                          "--base", "HEAD")
        self.assertEqual(code, 2, out)
        self.assertIn("symlink", out)
        self.assertFalse(os.path.exists(self.repo.path("src/planted.py")))

    def test_Stamp_RecordIsADanglingSymlinkInsideTheRepo_RefusesToWrite(self):
        rel, _ = stamped_story(self.repo)
        os.makedirs(self.repo.path("docs/planning/shop/proof"))
        os.symlink(self.repo.path("src/planted.md"), self.repo.path(RECORD))
        code, out = self.repo.proof_check("stamp", rel)
        self.assertEqual(code, 2, out)
        self.assertIn("symlink", out)
        self.assertFalse(os.path.exists(self.repo.path("src/planted.md")))

    def test_Commits_AmbiguousShortSha_ResolvesToNothingAndKeepsTheOthersAligned(self):
        stream = "".join(f"commit refs/heads/many\ncommitter t <t@example.com> {1700000000 + i} +0000\ndata 2\nc\n\n"
                         for i in range(3000))
        subprocess.run(["git", "fast-import", "--quiet"], cwd=self.repo.root, input=stream, text=True,
                       capture_output=True, check=True)
        shas = self.repo.git("rev-list", "many").split()
        seen, prefix = set(), None
        for sha in shas:
            if sha[:4] in seen:
                prefix = sha[:4]
                break
            seen.add(sha[:4])
        self.assertIsNotNone(prefix, "no two of 3000 commits share four hex digits")
        refs = [prefix, shas[0], "no-such-ref", shas[1], "many"]
        commits = pc.Commits(self.repo.root, refs)
        self.assertIsNone(commits.resolve(prefix))
        self.assertIsNone(commits.resolve("no-such-ref"))
        self.assertEqual(commits.resolve(shas[0]), shas[0])
        self.assertEqual(commits.resolve(shas[1]), shas[1])
        self.assertEqual(commits.resolve("many"), shas[0])
        self.assertFalse(commits.same(prefix, prefix))

    def test_Commits_GitAnswersWithTheWrongNumberOfLines_ResolvesNothing(self):
        self.repo.profile()
        head = self.repo.git("rev-parse", "HEAD")
        self.assertEqual(pc.pair_answers(["a", "b"], [f"{head} commit 100"]), {})
        self.assertEqual(pc.pair_answers(["a"], [f"{head} commit 100"]), {"a": head})

    def test_Stamp_RenamedFile_ListsTheOldNameAndTheNew(self):
        self.repo.profile()
        self.repo.write("src/old_name.py", "def total():\n    return 100\n" * 5)
        base = self.repo.commit("base")
        rel = self.repo.story(status="in-progress", headers=f"**Base:** {base}\n")
        self.repo.git("mv", "src/old_name.py", "src/new_name.py")
        self.repo.commit("rename")
        code, out = self.repo.proof_check("stamp", rel)
        self.assertEqual(code, 0, out)
        record = self.repo.read(RECORD)
        self.assertIn("| src/new_name.py | ", record)
        self.assertIn("| src/old_name.py | - |", record)

    def test_Check_OldNameComesBackAfterARename_Stale(self):
        self.repo.profile()
        self.repo.write("src/old_name.py", "def total():\n    return 100\n" * 5)
        base = self.repo.commit("base")
        rel = self.repo.story(status="in-progress", headers=f"**Base:** {base}\n")
        self.repo.git("mv", "src/old_name.py", "src/new_name.py")
        self.repo.proof_check("stamp", rel)
        self.repo.write("src/old_name.py", "def total():\n    return 100\n" * 5)
        code, out = self.repo.proof_check()
        self.assertIn("src/old_name.py changed (- ->", out)


class LetterCase(RepoCase):
    """On a case-insensitive disk (macOS, Windows) a path typed in another case is the same file."""

    def test_Stamp_SlugTypedInAnotherCase_IsNotMistakenForASymlink(self):
        self.repo.profile()
        self.repo.write("docs/planning/shop/notes.md", "x\n")
        self.repo.write("tmp/issue.md", ISSUE_BODY)
        code, out = self.repo.proof_check("stamp", "SHOP/142", "--acceptance-from", self.repo.path("tmp/issue.md"),
                                          "--base", "HEAD")
        self.assertEqual(code, 0, out)
        self.assertNotIn("symlink", out)
        if os.path.exists(self.repo.path("docs/planning/SHOP/notes.md")):   # a case-insensitive disk
            self.assertIn("stamped docs/planning/shop/proof/142.md", out)
            self.assertIn("1 tracker records", self.repo.proof_check()[1])

    def test_Stamp_ProofLinkTypedInAnotherCase_IsNotMistakenForASymlink(self):
        rel, _ = stamped_story(self.repo)
        os.makedirs(self.repo.path("docs/planning/shop/proof"))
        self.repo.write(rel, self.repo.read(rel).replace("**Serves:** R1\n", "**Serves:** R1\n**Proof:** ../PROOF/01-01.md\n"))
        code, out = self.repo.proof_check("stamp", rel)
        self.assertEqual(code, 0, out)

    def test_Check_ProofLinkTypedInAnotherCase_StillCheckedForStaleness(self):
        stamped_story(self.repo, status="done")
        self.repo.record(RECORD, GOOD_ROWS, acceptance=ACC, artifacts=GOOD_ARTIFACTS,
                         files=("src/discount.py", "web/cart.html"), commit="9c41e07")
        story = "docs/planning/shop/stories/01-01-a-story.md"
        self.repo.write(story, self.repo.read(story).replace("**Serves:** R1\n", "**Serves:** R1\n**Proof:** ../PROOF/01-01.md\n"))
        self.repo.write("web/cart.html", "<p>changed after proof</p>\n")
        code, out = self.repo.proof_check()
        self.assertEqual(code, 1, out)
        if os.path.exists(self.repo.path("docs/planning/shop/PROOF/01-01.md")):   # a case-insensitive disk
            self.assertIn("stale since 9c41e07: web/cart.html changed", out)
        else:
            self.assertIn("no proof record", out)

    def test_DiskCase_NamesThatDoNotExist_AreLeftAsTyped(self):
        self.repo.write("docs/Planning/shop/a.md", "x\n")
        self.assertEqual(pc.disk_case(self.repo.root, "docs/Planning/shop/new/b.md"), "docs/Planning/shop/new/b.md")
        self.assertEqual(pc.disk_case(self.repo.root, "nowhere/at/all.md"), "nowhere/at/all.md")

    def test_Stamp_SymlinkedFolderOnTheWay_StillRefused(self):
        rel, _ = stamped_story(self.repo)
        os.makedirs(self.repo.path("elsewhere"))
        os.symlink(self.repo.path("elsewhere"), self.repo.path("docs/planning/shop/proof"))
        code, out = self.repo.proof_check("stamp", rel)
        self.assertEqual(code, 2, out)
        self.assertIn("symlink", out)
        self.assertEqual(os.listdir(self.repo.path("elsewhere")), [])


if __name__ == "__main__":
    unittest.main()
