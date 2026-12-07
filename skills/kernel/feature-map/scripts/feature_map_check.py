#!/usr/bin/env python3
"""Check the feature map, and say which features a set of files belongs to.

Usage:
  feature_map_check.py [check] [--root DIR]
  feature_map_check.py touching [PATH ...] [--record FILE] [--root DIR]

check (the default) reads docs/agents/profile.md under --root and the feature
map at its `Docs / Features` path (default docs/features):

  - every row of the index (README.md) links to a feature file that exists,
    and every feature file has a row;
  - every feature file has a title, a `**Status:**` line that reads
    `verified <sha>` or `unverified: <reason>`, and the five sections Where,
    Code, Setup, What the user sees, How to see it, in that order, the last
    with at least one numbered step;
  - every story and pairing slice covered by the profile's `Proof / Since`
    baseline has a `Features:` line, and one that is past `ready` (a slice:
    shipping or later) names only features that exist.

touching prints the features whose `## Code` section lists any of the given
paths (a file, a folder, or a glob). With --record it reads the paths from a
proof record's `## Files` table. Builders use it to find the neighbouring
features a change could have broken.

Output: one `FAIL <id>: <reason>` line per problem, then a summary line.
Exit codes: 0 pass, 1 a check failed, 2 cannot run (bad arguments, no such
directory). Python 3 standard library only. It never calls git.
"""

import argparse
import fnmatch
import os
import re
import sys

NOT_ADOPTED = "feature map not adopted: run /repo-setup to switch it on"
SECTIONS = ["Where", "Code", "Setup", "What the user sees", "How to see it"]
STATUS_RE = re.compile(r"^(verified [0-9a-f]{7,40}(\+dirty)?|unverified: \S.*)$")
INDEX_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")


class CannotRun(Exception):
    """Exit code 2: the script cannot do its job here."""


# ---------------------------------------------------------------- shared helpers
# The block between the two "shared helpers" markers is the same, byte for
# byte, in the prove skill's proof_check.py and the feature-map skill's
# feature_map_check.py. Skills install one at a time, so neither script can
# import the other. tests/test_parity.py keeps the two copies identical.

STORY_FILE_RE = re.compile(r"^(\d\d-\d\d)-.*\.md$")
SLICE_FILE_RE = re.compile(r"^(\d{4})-.*\.md$")
HEADER_RE = re.compile(r"^\*\*([A-Za-z][A-Za-z ]*):\*\*\s*(.*)$")
STORY_NEEDS_RECORD = {"done"}
STORY_OPEN = {"in-progress", "in-lesson"}
SLICE_NEEDS_RECORD = {"shipping", "in-review", "merging", "merged"}
SLICE_CLOSED = {"merged", "dropped"}


def parse_profile(text):
    """Loose reader for docs/agents/profile.md: {section: {key: value}}, lowercased."""
    out, section = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            section = out.setdefault(line[3:].strip().lower(), {})
            continue
        m = re.match(r"^([A-Za-z][A-Za-z0-9 /-]*):\s*(.*)$", line)
        if section is None or not m:
            continue
        value = re.sub(r"(^|\s)#.*$", "", m.group(2)).strip()
        section[m.group(1).strip().lower()] = value
    return out


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def load_profile(root):
    path = os.path.join(root, "docs", "agents", "profile.md")
    return parse_profile(read_text(path)) if os.path.isfile(path) else {}


def doc_root(profile, key, default):
    return (profile.get("docs", {}).get(key) or default).strip("/")


def id_key(sid):
    """`02-04` -> (2, 4); `0007` -> (7,); anything else -> None."""
    parts = re.findall(r"\d+", sid)
    return tuple(int(p) for p in parts) if parts and re.fullmatch(r"[\d-]+", sid) else None


def parse_baseline(profile):
    """Return (since, exempt). since is None (not adopted), "all", or {slug: id}."""
    proof = profile.get("proof", {})
    raw = proof.get("since", "").strip()
    exempt = {e.strip() for e in proof.get("exempt", "").split(",") if e.strip()}
    if not raw:
        return None, exempt
    if raw.lower() == "all":
        return "all", exempt
    since = {}
    for entry in raw.split(","):
        slug, _, sid = entry.strip().rpartition("/")
        if slug and sid:
            since[slug] = sid
    return since, exempt


def is_covered(since, exempt, slug, sid):
    if f"{slug}/{sid}" in exempt:
        return False
    if since == "all" or slug not in since:
        return True
    mine, base = id_key(sid), id_key(since[slug])
    return mine is None or base is None or mine >= base


def header_fields(text):
    """`**Key:** value` lines before the first `## ` heading, keys lowercased."""
    out = {}
    for line in text.splitlines():
        if line.startswith("## "):
            break
        m = HEADER_RE.match(line)
        if m:
            out[m.group(1).strip().lower()] = m.group(2).strip()
    return out


def front_matter(text):
    """Top-level `key: value` pairs of a leading `---` block, comments dropped."""
    lines = text.splitlines()
    out = {}
    if not lines or lines[0].strip() != "---":
        return out
    for line in lines[1:]:
        if line.strip() == "---":
            break
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", line)
        if m:
            out[m.group(1).lower()] = re.sub(r"(^|\s)#.*$", "", m.group(2)).strip()
    return out


class Story:
    """One story file or pairing slice, read once."""

    def __init__(self, root, rel, slug, sid, kind, text):
        self.rel, self.slug, self.sid, self.kind, self.text = rel, slug, sid, kind, text
        fields = front_matter(text) if kind == "slice" else header_fields(text)
        self.status = fields.get("status", "").split()[0].lower() if fields.get("status") else ""
        self.base = fields.get("base", "")
        self.proof_link = fields.get("proof", "")
        self.features = fields.get("features")
        self.ref = f"{slug}/{sid}"

    @property
    def needs_record(self):
        return self.status in (SLICE_NEEDS_RECORD if self.kind == "slice" else STORY_NEEDS_RECORD)

    @property
    def open_by_status(self):
        if self.kind == "slice":
            return bool(self.status) and self.status not in SLICE_CLOSED
        return self.status in STORY_OPEN


def find_stories(root, profile):
    """Every story under <planning>/*/stories and slice under <pairing>/slices."""
    planning = doc_root(profile, "planning", "docs/planning")
    pairing = doc_root(profile, "pairing", "docs/pairing")
    found = []
    plan_dir = os.path.join(root, planning)
    for slug in sorted(os.listdir(plan_dir)) if os.path.isdir(plan_dir) else []:
        stories = os.path.join(plan_dir, slug, "stories")
        for name in sorted(os.listdir(stories)) if os.path.isdir(stories) else []:
            m = STORY_FILE_RE.match(name)
            if m:
                rel = f"{planning}/{slug}/stories/{name}"
                found.append(Story(root, rel, slug, m.group(1), "story", read_text(os.path.join(root, rel))))
    slices = os.path.join(root, pairing, "slices")
    for name in sorted(os.listdir(slices)) if os.path.isdir(slices) else []:
        m = SLICE_FILE_RE.match(name)
        if m and not name.endswith(".pr.md"):
            rel = f"{pairing}/slices/{name}"
            found.append(Story(root, rel, "pairing", m.group(1), "slice", read_text(os.path.join(root, rel))))
    return found

# ------------------------------------------------------------ end shared helpers


def sections_of(text):
    """[(heading, body lines)] for each `## ` heading outside code fences."""
    out, fence = [], None
    for line in text.splitlines():
        f = FENCE_RE.match(line)
        if f:
            fence = None if fence and f.group(1)[0] == fence else (fence or f.group(1)[0])
        if not fence and not f and line.startswith("## "):
            out.append((line[3:].strip(), []))
        elif out:
            out[-1][1].append(line)
    return out


def check_feature(slug, text):
    problems = []
    lines = text.splitlines()
    if not any(l.startswith("# ") and l[2:].strip() for l in lines[:5]):
        problems.append("no title")
    status = header_fields(text).get("status", "")
    if not STATUS_RE.match(status):
        problems.append("bad status line (want `verified <sha>` or `unverified: <reason>`)")
    found = sections_of(text)
    names = [name for name, _ in found]
    for wanted in SECTIONS:
        if wanted not in names:
            problems.append(f'missing section "{wanted}"')
    if all(s in names for s in SECTIONS) and [n for n in names if n in SECTIONS] != SECTIONS:
        problems.append("sections out of order (want " + ", ".join(SECTIONS) + ")")
    how = next((body for name, body in found if name == "How to see it"), None)
    if how is not None and not any(re.match(r"^\s*\d+[.)]\s+\S", l) for l in how):
        problems.append("How to see it has no numbered step")
    return problems


def feature_files(root, features):
    folder = os.path.join(root, features)
    if not os.path.isdir(folder):
        return {}
    return {n[:-3]: read_text(os.path.join(folder, n)) for n in sorted(os.listdir(folder))
            if n.endswith(".md") and n.lower() != "readme.md"}


def check_index(root, features, files):
    problems = []
    index = os.path.join(root, features, "README.md")
    if not os.path.isfile(index):
        return [f"FAIL index: {features}/README.md is missing"] if files else []
    linked = set()
    for line in read_text(index).splitlines():
        if not line.strip().startswith("|"):
            continue
        for name, target in INDEX_LINK_RE.findall(line):
            if "://" in target or not target.endswith(".md"):
                continue
            stem = os.path.normpath(target)[:-3]
            linked.add(stem)
            if stem not in files:
                problems.append(f'FAIL index: "{name}" points at a missing file: {target}')
    problems += [f"FAIL {slug}: not in the index" for slug in files if slug not in linked]
    return problems


def named_features(value):
    """The slugs on a Features line, or None for `none (<reason>)`, or an error string."""
    v = value.strip()
    if re.match(r"none\b", v, re.I):
        return None if re.match(r"none\s*\(\s*\S.*\)", v, re.I) else "Features none needs a reason: none (<reason>)"
    return [s.strip().strip("`") for s in v.split(",") if s.strip()]


def run_check(root, opts):
    profile = load_profile(root)
    since, exempt = parse_baseline(profile)
    if since is None:
        print(NOT_ADOPTED)
        return 0
    features = doc_root(profile, "features", "docs/features")
    files = feature_files(root, features)
    failures = check_index(root, features, files)
    for slug, text in files.items():
        failures += [f"FAIL {slug}: {p}" for p in check_feature(slug, text)]

    stories = find_stories(root, profile)
    counts = {}
    for s in stories:
        counts[s.sid] = counts.get(s.sid, 0) + 1
    covered = 0
    for story in stories:
        if not is_covered(since, exempt, story.slug, story.sid):
            continue
        covered += 1
        name = story.sid if counts[story.sid] == 1 else story.ref
        if story.features is None or not story.features.strip():
            failures.append(f"FAIL {name}: no Features line")
            continue
        named = named_features(story.features)
        if isinstance(named, str):
            failures.append(f"FAIL {name}: {named}")
            continue
        must_exist = story.needs_record if story.kind == "slice" else story.status != "ready"
        if named and must_exist:
            failures += [f"FAIL {name}: names a missing feature: {slug}" for slug in named if slug not in files]

    for line in failures:
        print(line)
    print(f"checked {len(files)} features, {covered} stories covered, {len(failures)} failures")
    return 1 if failures else 0


# ---------------------------------------------------------------------- touching

def code_paths(text):
    """Backticked paths in a feature file's `## Code` section."""
    body = next((b for name, b in sections_of(text) if name == "Code"), [])
    paths = []
    for line in body:
        first = re.search(r"`([^`]+)`", line)
        if first and ("/" in first.group(1) or "." in first.group(1)):
            paths.append(first.group(1).strip())
    return paths


def path_matches(listed, path):
    listed, path = listed.strip("/"), path.strip("/")
    return path == listed or path.startswith(listed + "/") or fnmatch.fnmatch(path, listed)


def record_files(path):
    """Paths in a proof record's `## Files` table."""
    out, inside = [], False
    for line in read_text(path).splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower() == "files"
            continue
        if inside and line.strip().startswith("|"):
            cell = line.strip().strip("|").split("|")[0].strip()
            if cell and cell.lower() != "path" and not re.fullmatch(r":?-{3,}:?", cell):
                out.append(cell)
    return out


def run_touching(root, opts):
    profile = load_profile(root)
    features = doc_root(profile, "features", "docs/features")
    paths = list(opts.paths)
    if opts.record:
        if not os.path.isfile(opts.record):
            raise CannotRun(f"no such record: {opts.record}")
        paths += record_files(opts.record)
    if not paths:
        paths = [l.strip() for l in sys.stdin if l.strip()]
    hits = 0
    for slug, text in feature_files(root, features).items():
        matched = sorted({p for p in paths for listed in code_paths(text) if path_matches(listed, p)})
        if matched:
            hits += 1
            print(f"{slug}  {features}/{slug}.md  ({', '.join(matched)})")
    if not hits:
        print("no feature lists these files")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    command = argv.pop(0) if argv and argv[0] in ("check", "touching") else "check"
    ap = argparse.ArgumentParser(prog=f"feature_map_check.py {command}", description=__doc__.split("\n\n")[0])
    if command == "touching":
        ap.add_argument("paths", nargs="*", help="changed files (or one per line on stdin)")
        ap.add_argument("--record", metavar="FILE", help="a proof record; use its Files table")
    ap.add_argument("--root", default=".", help="the repo (default: current directory)")
    opts = ap.parse_args(argv)
    root = os.path.realpath(opts.root)
    try:
        if not os.path.isdir(root):
            raise CannotRun(f"not a directory: {root}")
        return (run_touching if command == "touching" else run_check)(root, opts)
    except CannotRun as e:
        print(f"cannot run: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
