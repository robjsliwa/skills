"""Fixture builders for the check-script tests.

Each test builds its own throwaway git repo in a temp dir. The helpers here
write the files a repo using these skills would hold (profile, stories, slices,
proof records, feature files) and run the scripts as a user or CI would: as a
subprocess, by exit code and output.

The record header is written here by an independent implementation of the
stamp rules (git blob hash, acceptance hash), so the tests cross-check the
script instead of trusting its own stamp.
"""

import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True   # loading a script must not leave a .pyc inside a skill folder

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROOF_CHECK = os.path.join(REPO_ROOT, "skills", "kernel", "prove", "scripts", "proof_check.py")
FEATURE_MAP_CHECK = os.path.join(
    REPO_ROOT, "skills", "kernel", "feature-map", "scripts", "feature_map_check.py"
)


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def norm(text):
    return re.sub(r"\s+", " ", text.strip())


def blob_hash(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def acceptance_hash(lines):
    return hashlib.sha1("\n".join(norm(l) for l in lines).encode("utf-8")).hexdigest()[:8]


class Repo:
    """A temp git repo shaped like a repo that uses the skills."""

    def __init__(self, git=True):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="skills-test-"))
        if git:
            self.git("init", "-q", "-b", "main")
            self.git("config", "user.email", "test@example.com")
            self.git("config", "user.name", "Test")
            self.git("config", "commit.gpgsign", "false")

    def cleanup(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def path(self, rel):
        return os.path.join(self.root, rel)

    def git(self, *args):
        r = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"git {' '.join(args)}: {r.stderr}")
        return r.stdout.strip()

    def write(self, rel, text):
        full = self.path(rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(text)
        return full

    def read(self, rel):
        with open(self.path(rel), encoding="utf-8") as fh:
            return fh.read()

    def commit(self, message="commit"):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message, "--allow-empty")
        return self.git("rev-parse", "--short", "HEAD")

    def profile(self, since="all", exempt=None, extra_docs="", body=None):
        if body is None:
            proof = ""
            if since is not None:
                proof = f"\n## Proof\nSince: {since}   # adoption baseline\n"
                if exempt:
                    proof += f"Exempt: {exempt}\n"
            body = (
                "# Agent profile\n\n## Docs\nPlanning: docs/planning\nPairing: docs/pairing\n"
                f"{extra_docs}\n## Commands\nFast tests: true\n{proof}"
            )
        path = self.write("docs/agents/profile.md", body)
        if os.path.isdir(self.path(".git")):
            self.commit("profile")     # so the default branch exists and records have a real base
        return path

    def story(self, slug="shop", sid="01-01", status="done", acceptance=("Total reads 90.00.",),
              title="Owner applies a discount", headers="", heading="## Acceptance", tasks=True):
        lines = "\n".join(f"- [ ] {a}" for a in acceptance)
        task_block = "\n## Tasks\n\n- [x] T1: something\n" if tasks else ""
        text = (
            f"# {sid}: {title}\n\n**Status:** {status}\n**Phase:** 1\n**Serves:** R1\n{headers}\n"
            f"## Scenario\n\nA person wants a thing.\n\n{heading}\n\n{lines}\n{task_block}"
        )
        rel = f"docs/planning/{slug}/stories/{sid}-a-story.md"
        self.write(rel, text)
        return rel

    def slice(self, num="0001", status="shipping", acceptance=("A1. Totals add up.\n      Check: `make t`",),
              base=None, front=""):
        lines = "\n".join(f"- [ ] {a}" for a in acceptance)
        base_line = f"base: {base}\n" if base else ""
        text = (
            f"---\nslice: {num}\ntitle: Invoice totals\nstatus: {status}\n{base_line}{front}pr:\n---\n\n"
            f"# {num} Invoice totals\n\n## Goal\nTotals.\n\n## Acceptance\n{lines}\n\n## Plan\n- [x] 1. a step\n"
        )
        rel = f"docs/pairing/slices/{num}-invoice-totals.md"
        self.write(rel, text)
        return rel

    def record(self, rel, rows, acceptance=None, files=(), commit="abc1234", artifacts=None,
               title="Proof", stamped=True, base=None):
        """Write a proof record. rows: list of (id, check, expected, observed, artifact cell).

        files: paths whose current content is stamped. artifacts: {name: text}
        written under the record's own folder (<stem>/name).
        """
        stem = rel[:-3]
        for name, text in (artifacts or {}).items():
            self.write(f"{stem}/{name}", text)
        head = f"# {title}\n\n"
        if stamped:
            acc = list(acceptance or [])
            base = base or (self.git("rev-parse", "--short", "HEAD") if os.path.isdir(self.path(".git")) else commit)
            head += (
                f"**Commit:** {commit}\n**Base:** {base}\n"
                f"**Acceptance:** {len(acc)} lines, hash {acceptance_hash(acc)}\n"
                "**Recorded:** 2026-12-07\n\n## Files\n\n| Path | Blob |\n|---|---|\n"
            )
            for f in files:
                if os.path.exists(self.path(f)):
                    with open(self.path(f), "rb") as fh:
                        blob = blob_hash(fh.read())[:10]
                else:
                    blob = "-"
                head += f"| {f} | {blob} |\n"
            head += "\n"
        table = "## Checks\n\n| # | Check performed | Expected | Observed | Artifact |\n|---|---|---|---|---|\n"
        for r in rows:
            table += "| " + " | ".join(r) + " |\n"
        self.write(rel, head + table + "\n## Would not catch\n\nNothing listed.\n")
        return rel

    def feature(self, slug="discount-box", name="Discount box", status="verified 9c41e07",
                sections=("Where", "Code", "Setup", "What the user sees", "How to see it"),
                code="- `src/shop/discount.py`", how="1. Run `make run`.\n2. Expect: `90.00`.",
                root="docs/features"):
        bodies = {
            "Where": "Route `/cart`, the field labelled \"Discount code\".",
            "Code": code,
            "Setup": "`make seed`",
            "What the user sees": "- A valid code: the total drops.",
            "How to see it": how,
        }
        text = f"# {name}\n\n**Status:** {status}\n"
        for s in sections:
            text += f"\n## {s}\n{bodies[s]}\n"
        return self.write(f"{root}/{slug}.md", text)

    def index(self, rows=(("Discount box", "discount-box.md"),), root="docs/features"):
        text = "# Features\n\n| Feature | Where | Also called |\n|---|---|---|\n"
        for name, link in rows:
            text += f"| [{name}]({link}) | `/cart` | coupon |\n"
        return self.write(f"{root}/README.md", text)

    def run(self, script, *args, cwd=None):
        r = subprocess.run(
            [sys.executable, script, *args, "--root", self.root],
            capture_output=True, text=True, cwd=cwd or self.root,
        )
        return r.returncode, r.stdout + r.stderr

    def proof_check(self, *args):
        return self.run(PROOF_CHECK, *args)

    def map_check(self, *args):
        return self.run(FEATURE_MAP_CHECK, *args)


class RepoCase(unittest.TestCase):
    """A TestCase with one fresh repo per test, removed afterwards."""

    git = True

    def setUp(self):
        self.repo = Repo(git=self.git)
        self.addCleanup(self.repo.cleanup)

    def assertFails(self, result, needle):
        code, out = result
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)

    def assertPasses(self, result, needle="0 failures"):
        code, out = result
        self.assertEqual(code, 0, out)
        self.assertIn(needle, out)
