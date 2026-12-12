#!/usr/bin/env python3
"""Check proof records against the stories they prove, and stamp them.

Usage:
  proof_check.py [check] [--root DIR] [--default-branch REF]
  proof_check.py stamp STORY [--root DIR] [--base SHA] [--acceptance-from FILE]
                             [--default-branch REF]

check (the default) reads docs/agents/profile.md under --root, finds every
story and pairing slice, and for each one covered by the profile's
`Proof / Since` baseline rules on its proof record:

  - a story that is done (a slice that is shipping or later) has a record;
  - the story has acceptance lines, and each has a row;
  - a row's Observed is a value, `not run: <reason>`, or
    `performed by <name>: <value>`;
  - a value appears in its saved artifact file and equals Expected;
  - the acceptance lines are the ones the record was stamped against;
  - while the story is open, every stamped file still has the stamped content.

stamp writes the record's header for STORY (a path, or <slug>/<id>): the
commit, the base, the acceptance hash, and every file changed since the base
with its git blob hash. The agent never types those.

Output: one `FAIL <id>: <reason>` line per problem, then a summary line.
Exit codes: 0 pass, 1 a check failed, 2 cannot run (not a git work tree, bad
arguments). Python 3 standard library only; shells out to git.
"""

import argparse
import datetime
import hashlib
import os
import re
import subprocess
import sys

NOT_ADOPTED = "proof not adopted: run /repo-setup to switch it on"
BLOB_RE = re.compile(r"^(-|[0-9a-f]{7,40})$")
ITEM_RE = re.compile(r"^\s*[-*]\s+\[[ xX]\]\s+(.*)$")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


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


def norm(text):
    """Strip, drop one pair of surrounding backticks, collapse whitespace."""
    s = text.strip()
    if len(s) >= 2 and s[0] == "`" and s[-1] == "`":
        s = s[1:-1]
    return re.sub(r"\s+", " ", s.strip())


def squash(text):
    return re.sub(r"\s+", " ", text.strip())


def acceptance_lines(text):
    """[(id, text)] from the first `## Acceptance...` section.

    Items are `- [ ]` or `- [x]`; indented lines continue the item. An item
    that starts `A3.` keeps its number (a slice); the rest count A1.. in order.
    """
    items, current, inside, fence = [], None, False, None
    for line in text.splitlines():
        f = FENCE_RE.match(line)
        if f:
            fence = None if fence and f.group(1)[0] == fence else (fence or f.group(1)[0])
            continue
        if fence:
            continue
        if line.startswith("## "):
            if inside:
                break
            inside = line[3:].strip().lower().startswith("acceptance")
            continue
        if not inside:
            continue
        m = ITEM_RE.match(line)
        if m:
            current = [m.group(1).strip()]
            items.append(current)
        elif current is not None and line.strip() and line[:1] in " \t":
            current.append(line.strip())
        elif line.strip():
            current = None
    out = []
    for n, parts in enumerate(items, start=1):
        body = " ".join(parts)
        m = re.match(r"^(A\d+)\.\s+(.*)$", body)
        out.append((m.group(1), m.group(2)) if m else (f"A{n}", body))
    return out


def acceptance_hash(lines):
    joined = "\n".join(squash(t) for _, t in lines)
    return hashlib.sha1(joined.encode("utf-8")).hexdigest()[:8]


def split_row(line):
    """Cells of one markdown table row; `\\|` stays inside its cell."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", body)]


def section_lines(text, heading):
    """Lines under `## <heading>` up to the next `## `."""
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            if inside:
                break
            inside = line[3:].strip().lower() == heading.lower()
            continue
        if inside:
            out.append(line)
    return out


def table_rows(lines):
    rows = []
    for line in lines:
        if not line.strip().startswith("|"):
            continue
        cells = split_row(line)
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c) and any(cells):
            continue
        rows.append(cells)
    return rows[1:] if rows else []   # drop the header row


class Record:
    """A proof record: header fields, stamped files, check rows."""

    def __init__(self, root, rel):
        self.rel = rel
        self.text = read_text(os.path.join(root, rel))
        self.fields = header_fields(self.text)
        self.files = [(c[0], c[1]) for c in table_rows(section_lines(self.text, "Files")) if len(c) >= 2]
        self.rows = [c + [""] * (5 - len(c)) for c in table_rows(section_lines(self.text, "Checks"))]
        self.folder = rel[:-3]              # proof/01-02.md keeps its outputs in proof/01-02/

    @property
    def commit(self):
        return self.fields.get("commit", "")

    @property
    def stamped_acceptance(self):
        m = re.match(r"(\d+) lines?, hash ([0-9a-f]+)", self.fields.get("acceptance", ""))
        return (int(m.group(1)), m.group(2)) if m else None


def check_rows(root, record, accepted):
    """Problems with a record's rows, and how many were `not run` or done by a person."""
    problems, not_run, by_person = [], 0, 0
    by_id = {}
    for row in record.rows:
        if row[0]:
            by_id.setdefault(row[0], row)
    for num, _ in accepted:
        if num not in by_id:
            problems.append(f"{num} has no row")
    folder_abs = os.path.realpath(os.path.join(root, record.folder))
    for num, row in by_id.items():
        expected, observed, artifact = row[2], row[3], row[4]
        if not observed:
            problems.append(f"{num} has no observed value")
            continue
        if re.match(r"not run\b", observed, re.I):
            if not observed.partition(":")[2].strip():
                problems.append(f"{num} not run needs a reason")
            else:
                not_run += 1
            continue
        performed = re.match(r"performed by\s+[^:]+:\s*(.*)$", observed, re.I | re.S)
        value = performed.group(1) if performed else observed
        if norm(value) != norm(expected):
            problems.append(f'{num} expected "{norm(expected)}", observed "{norm(value)}"')
        if performed:
            by_person += 1
            continue
        link = LINK_RE.search(artifact)
        if not link:
            problems.append(f"{num} has no artifact")
            continue
        target = os.path.realpath(os.path.join(root, os.path.dirname(record.rel), link.group(1)))
        shown = os.path.relpath(target, os.path.dirname(folder_abs))
        if os.path.commonpath([target, folder_abs]) != folder_abs:
            problems.append(f"{num} artifact escapes proof folder")
        elif not os.path.isfile(target):
            problems.append(f"{num} artifact missing: {shown}")
        elif norm(value) not in squash(read_text(target)):
            problems.append(f"{num} observed value not found in {shown}")
    return problems, not_run, by_person


def inside_repo(root, rel):
    """True when a repo-relative path really stays inside the repo."""
    if os.path.isabs(rel):
        return False
    full = os.path.realpath(os.path.join(root, rel))
    if os.path.commonpath([full, root]) != root:
        return False
    return os.path.relpath(full, root).split(os.sep)[0].lower() != ".git"   # any case: macOS, Windows


def disk_case(root, rel):
    """`rel` spelled the way the disk spells it.

    On a case-insensitive disk (macOS, Windows) `PROOF/01-01.md` and
    `proof/01-01.md` are one file, but git and directory listings only know
    the real spelling. Without this a link typed in another case would not be
    matched to its record. On a case-sensitive disk nothing changes.
    """
    here, out = root, []
    parts = [p for p in rel.split("/") if p not in ("", ".")]
    for i, part in enumerate(parts):
        try:
            names = os.listdir(here)
        except OSError:
            return "/".join(out + parts[i:])
        if part not in names and part != "..":
            twins = [n for n in names if n.lower() == part.lower()]
            if len(twins) == 1 and os.path.lexists(os.path.join(here, part)):
                part = twins[0]
        out.append(part)
        here = os.path.join(here, part)
    return "/".join(out)


def real_rel(root, rel):
    """A repo-relative path with symlinks resolved, as git names the file."""
    return os.path.relpath(os.path.realpath(os.path.join(root, rel)), root)


def record_path(root, profile, story):
    """Where a story's record is: its Proof link, else the default beside it."""
    if story.proof_link:
        link = LINK_RE.search(story.proof_link)
        target = link.group(1) if link else story.proof_link
        full = os.path.normpath(os.path.join(root, os.path.dirname(story.rel), target))
        rel = os.path.relpath(full, root)
        return rel if rel.startswith("..") else disk_case(root, rel.replace(os.sep, "/"))
    if story.kind == "slice":
        return f"{doc_root(profile, 'pairing', 'docs/pairing')}/proof/{story.sid}.md"
    return f"{doc_root(profile, 'planning', 'docs/planning')}/{story.slug}/proof/{story.sid}.md"


def git(root, *args, check=True):
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise CannotRun(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout if r.returncode == 0 else None


def require_work_tree(root):
    if not os.path.isdir(root):
        raise CannotRun(f"not a directory: {root}")
    r = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=root,
                       capture_output=True, text=True)
    if r.returncode != 0 or r.stdout.strip() != "true":
        raise CannotRun(f"not a git work tree: {root}")


def default_ref(root, explicit=None):
    """The ref open stories are compared with: the flag, origin's HEAD, main, master."""
    if explicit:
        return explicit
    head = git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD", check=False)
    if head:
        return head.strip()
    for name in ("main", "master"):
        if git(root, "rev-parse", "--verify", "--quiet", f"{name}^{{commit}}", check=False):
            return name
    return None


def merge_base(root, ref):
    if not ref:
        return None
    out = git(root, "merge-base", "HEAD", ref, check=False)
    return out.strip() if out else None


def lines_of(out):
    return [l for l in (out or "").splitlines() if l.strip()]


def changed_since(root, base):
    """Paths that differ from `base` in the working tree, plus untracked files."""
    # -z: names exactly as they are, NUL-separated. Without it git quotes any
    # name with a quote, tab, backslash, or non-ASCII byte, and the quoted form
    # never matches a real file.
    def names(out):
        return [n for n in (out or "").split("\0") if n]
    # --no-renames: a rename is a delete and an add, so the old name is listed too.
    changed = names(git(root, "diff", "--name-only", "--no-renames", "-z", base, check=False)) if base else []
    untracked = names(git(root, "ls-files", "--others", "--exclude-standard", "-z", check=False))
    return sorted(set(changed) | set(untracked))


def blob_hashes(root, paths):
    """{path: 10-char git blob hash, or "-" when the file is gone}, one git call."""
    present = [p for p in paths if os.path.isfile(os.path.join(root, p))]
    hashes = {}
    if present:
        r = subprocess.run(["git", "hash-object", "--stdin-paths"], cwd=root, text=True,
                           input="\n".join(present) + "\n", capture_output=True)
        if r.returncode != 0:
            raise CannotRun(f"git hash-object failed: {r.stderr.strip()}")
        hashes = dict(zip(present, (h[:10] for h in r.stdout.split())))
    return {p: hashes.get(p, "-") for p in paths}


def stale_files(record, current):
    """Stamped files whose content is no longer what was stamped."""
    out = []
    for path, blob in record.files:
        if path not in current:
            out.append(f"stamped path escapes the repo: {path}")
        elif not BLOB_RE.match(blob):
            out.append(f"bad blob for {path} (run stamp again)")
        else:
            now = current[path]
            if not (now.startswith(blob) or blob.startswith(now)) or (blob == "-") != (now == "-"):
                out.append(f"stale since {record.commit}: {path} changed ({blob} -> {now})")
    return out


class ChangedFiles:
    """Files changed since a base, asked once per base."""

    def __init__(self, root, docs, commits):
        self.root, self.docs, self.commits, self.cache = root, docs, commits, {}

    def since(self, base):
        """The changed paths outside the docs roots, or None when base is not a commit here."""
        if base not in self.cache:
            ok = self.commits.resolve(base)
            self.cache[base] = None if not ok else [
                f for f in changed_since(self.root, base)
                if not any(f == d or f.startswith(d + "/") for d in self.docs)]
        return self.cache[base]


def docs_roots(profile):
    return [doc_root(profile, "planning", "docs/planning"), doc_root(profile, "pairing", "docs/pairing"),
            doc_root(profile, "features", "docs/features")]


def pair_answers(refs, lines):
    """Match `git cat-file --batch-check` output to the refs asked, by position.

    git prints one line per ref: `<sha> commit <size>`, or `<ref> missing` for
    one it cannot resolve (an ambiguous short sha included). If the counts
    ever differ, the positions cannot be trusted, so nothing resolves.
    """
    if len(lines) != len(refs):
        return {}
    out = {}
    for ref, line in zip(refs, lines):
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "commit" and re.fullmatch(r"[0-9a-f]{40,64}", parts[0]):
            out[ref] = parts[0]
    return out


class Commits:
    """Resolve many refs to full commit shas in one git call.

    Two refs are the same commit only when git resolves both to one sha. A
    shared prefix proves nothing: a short sha is cheap to collide with.
    """

    def __init__(self, root, refs):
        wanted = sorted({r for r in refs if r and "\n" not in r})
        self.shas = {}
        if not wanted:
            return
        r = subprocess.run(["git", "cat-file", "--batch-check"], cwd=root, text=True, capture_output=True,
                           input="".join(f"{ref}^{{commit}}\n" for ref in wanted))
        self.shas = pair_answers(wanted, r.stdout.splitlines())

    def resolve(self, ref):
        return self.shas.get(ref)

    def same(self, a, b):
        return self.resolve(a) is not None and self.resolve(a) == self.resolve(b)


def unstamped_files(record, changed):
    """Files the story changed since its base that the stamp does not list."""
    base = record.fields.get("base", "")
    files = changed.since(base)
    if files is None:
        return [f"base {base or '(none)'} is not a commit in this clone (a shallow clone? fetch more history)"]
    listed = {p for p, _ in record.files}
    return [f"stale since {record.commit}: {f} changed and is not in the stamp" for f in files if f not in listed]


class TrackerStory:
    """A story kept in a tracker: its record stands alone, and the acceptance
    lines saved beside it (proof/<id>/acceptance.md) are what it is checked
    against. Only those lines are saved; the story stays in the tracker."""

    kind, status, base, needs_record, open_by_status = "tracker", "", "", True, False

    def __init__(self, root, planning, slug, sid):
        self.slug, self.sid, self.ref = slug, sid, f"{slug}/{sid}"
        self.record = f"{planning}/{slug}/proof/{sid}.md"
        self.rel = f"{planning}/{slug}/proof/{sid}/acceptance.md"
        saved = os.path.join(root, self.rel)
        self.text = read_text(saved) if os.path.isfile(saved) else None
        self.proof_link = f"../{sid}.md"


def find_tracker_records(root, profile, claimed):
    """Proof records under <planning>/*/proof/ that no story file claims."""
    planning = doc_root(profile, "planning", "docs/planning")
    plan_dir = os.path.join(root, planning)
    found = []
    for slug in sorted(os.listdir(plan_dir)) if os.path.isdir(plan_dir) else []:
        proof = os.path.join(plan_dir, slug, "proof")
        for name in sorted(os.listdir(proof)) if os.path.isdir(proof) else []:
            if name.endswith(".md") and f"{planning}/{slug}/proof/{name}" not in claimed:
                found.append(TrackerStory(root, planning, slug, name[:-3]))
    return found


def run_check(root, opts):
    require_work_tree(root)
    profile = load_profile(root)
    since, exempt = parse_baseline(profile)
    if since is None:
        print(NOT_ADOPTED)
        return 0
    stories = find_stories(root, profile)
    claimed = {record_path(root, profile, s) for s in stories}
    trackers = find_tracker_records(root, profile, claimed)
    stories += trackers
    counts = {}
    for s in stories:
        counts[s.sid] = counts.get(s.sid, 0) + 1
    fork = merge_base(root, default_ref(root, opts.default_branch))
    in_flight = set(changed_since(root, fork))
    failures, covered, not_run_total, by_person_total, open_records, checked = [], 0, 0, 0, [], 0
    base_pairs = []

    for story in stories:
        if not is_covered(since, exempt, story.slug, story.sid):
            continue
        covered += 1
        name = story.sid if counts[story.sid] == 1 else story.ref
        rel = record_path(root, profile, story)
        if not inside_repo(root, rel):
            failures.append(f"FAIL {name}: proof link escapes the repo")
            continue
        has_record = os.path.isfile(os.path.join(root, rel))
        if not (has_record or story.needs_record):
            continue
        checked += 1
        if story.text is None:
            failures.append(f"FAIL {name}: no saved acceptance lines (expected {story.rel})")
            continue
        accepted = acceptance_lines(story.text)
        if not accepted:
            failures.append(f"FAIL {name}: no acceptance lines")
            continue
        if not has_record:
            failures.append(f"FAIL {name}: no proof record (expected {rel})")
            continue
        record = Record(root, rel)
        problems, not_run, by_person = check_rows(root, record, accepted)
        not_run_total += not_run
        by_person_total += by_person
        stamped = record.stamped_acceptance
        if not record.commit or not stamped:
            problems.append("record not stamped (run: proof_check.py stamp " + story.ref + ")")
        elif stamped != (len(accepted), acceptance_hash(accepted)):
            problems.append(f"acceptance changed since stamp ({len(accepted)} lines now, {stamped[0]} stamped)")
        failures.extend(f"FAIL {name}: {p}" for p in problems)
        if story.base and record.fields.get("base"):
            base_pairs.append((name, story.base, record.fields["base"]))
        if story.open_by_status or rel in in_flight or real_rel(root, rel) in in_flight:
            open_records.append((name, record))

    if checked and not fork:
        failures.append("FAIL repo: no default branch found, so open stories cannot be told from merged ones "
                        "(a shallow or single-branch clone?). Fetch it, or pass --default-branch REF")
    current = blob_hashes(root, sorted({p for _, r in open_records for p, _ in r.files if inside_repo(root, p)}))
    commits = Commits(root, [b for _, a, c in base_pairs for b in (a, c)]
                      + [r.fields.get("base", "") for _, r in open_records])
    for name, story_base, record_base in base_pairs:
        if not commits.same(story_base, record_base):
            failures.append(f"FAIL {name}: record base differs from the story's Base ({story_base}); run stamp again")
    changed = ChangedFiles(root, docs_roots(profile), commits)
    for name, record in open_records:
        failures.extend(f"FAIL {name}: {p}" for p in stale_files(record, current) + unstamped_files(record, changed))

    for line in failures:
        print(line)
    if by_person_total:
        print(f"note: {by_person_total} rows were performed by a person, with no saved output")
    tracker_part = f"{len(trackers)} tracker records, " if trackers else ""
    print(f"checked {len(stories)} stories, {covered} covered, {tracker_part}"
          f"{not_run_total} not run rows, {len(failures)} failures")
    return 1 if failures else 0


# ------------------------------------------------------------------------- stamp

def find_story(root, profile, target):
    """The story a stamp target names: a path, or <slug>/<id>."""
    stories = find_stories(root, profile)
    for candidate in (target, os.path.join(os.getcwd(), target), os.path.join(root, target)):
        if os.path.isfile(candidate):
            rel = os.path.relpath(os.path.realpath(candidate), root)
            for s in stories:
                if s.rel == rel:
                    return s
    for s in stories:
        if s.ref == target:
            return s
    slug, _, sid = target.rpartition("/")
    if slug and sid and "/" not in slug and not target.endswith(".md"):
        planning = doc_root(profile, "planning", "docs/planning")
        slug = disk_case(root, f"{planning}/{slug}").rsplit("/", 1)[1]
        return TrackerStory(root, planning, slug, sid)
    return None


def story_title(story):
    if story.kind == "tracker":
        return getattr(story, "title", "")
    for line in story.text.splitlines():
        if line.startswith("# "):
            return re.sub(rf"^{re.escape(story.sid)}[:\s]+", "", line[2:].strip())
    return ""


def add_proof_link(root, story, link):
    """Give the story its `**Proof:**` line (a slice: its `proof:` key), once."""
    if story.proof_link or story.kind == "tracker":
        return
    lines = story.text.splitlines(keepends=True)
    if story.kind == "slice":
        ends = [i for i, l in enumerate(lines) if l.strip() == "---"]
        if len(ends) < 2:
            return
        lines.insert(ends[1], f"proof: {link}\n")
    else:
        last = None
        for i, l in enumerate(lines):
            if l.startswith("## "):
                break
            if HEADER_RE.match(l):
                last = i
        if last is None:
            return
        lines.insert(last + 1, f"**Proof:** {link}\n")
    with open(os.path.join(root, story.rel), "w", encoding="utf-8") as fh:
        fh.write("".join(lines))


def refuse_symlink(root, rel):
    """stamp writes only to real paths: never through a symlink, even one that stays in the repo."""
    # lexists, not exists: a dangling link "does not exist" but is still a link
    # the write would follow.
    target = os.path.join(root, rel)
    while not os.path.lexists(target) and target != root:
        target, rel = os.path.dirname(target), os.path.dirname(rel)
    if os.path.realpath(target) != os.path.normpath(os.path.join(root, rel)):
        raise CannotRun(f"refusing to write through a symlink: {rel}")


def set_base(root, story, base, same):
    """Give the story the base the stamp used, so the check can compare the two.

    Writes only when the story has no base, or names another commit (`same`
    is False). A base already naming this commit is left as written, spelling
    and trailing comment included. A slice's existing base is never replaced:
    the pairing skills own it, and run_stamp refuses before getting here.
    """
    if story.kind == "tracker" or (story.base and same):
        return
    lines = read_text(os.path.join(root, story.rel)).splitlines(keepends=True)
    if story.kind == "slice":
        ends = [i for i, l in enumerate(lines) if l.strip() == "---"]
        if len(ends) < 2:
            return
        at = next((i for i in range(ends[0] + 1, ends[1]) if re.match(r"base:", lines[i])), None)
        if at is None:
            lines.insert(ends[1], f"base: {base}\n")
        else:
            lines[at] = f"base: {base}\n"
    else:
        last = at = None
        for i, l in enumerate(lines):
            if l.startswith("## "):
                break
            m = HEADER_RE.match(l)
            if m:
                last = i
                if m.group(1).strip().lower() == "base":
                    at = i
        if at is not None:
            lines[at] = f"**Base:** {base}\n"
        elif last is not None:
            lines.insert(last + 1, f"**Base:** {base}\n")
        else:
            return
    story.text, story.base = "".join(lines), base
    with open(os.path.join(root, story.rel), "w", encoding="utf-8") as fh:
        fh.write(story.text)


def run_stamp(root, opts):
    require_work_tree(root)
    profile = load_profile(root)
    story = find_story(root, profile, opts.story)
    if story is None:
        raise CannotRun(f"no story or slice matches {opts.story!r} (give a path, or <slug>/<id>)")
    if opts.acceptance_from:
        if story.kind != "tracker":
            raise CannotRun("--acceptance-from is for tracker stories; this one has a story file")
        if not os.path.isfile(opts.acceptance_from):
            raise CannotRun(f"no such file: {opts.acceptance_from}")
        body = read_text(opts.acceptance_from)
        story.title = next((l[2:].strip() for l in body.splitlines() if l.startswith("# ")), "")
        # Keep only the acceptance lines: the story itself stays in the tracker.
        story.text = "## Acceptance\n\n" + "".join(f"- [ ] {text}\n" for _, text in acceptance_lines(body))
        if not inside_repo(root, story.rel):
            raise CannotRun(f"the saved acceptance file escapes the repo: {story.rel}")
        refuse_symlink(root, story.rel)
        saved = os.path.join(root, story.rel)
        os.makedirs(os.path.dirname(saved), exist_ok=True)
        with open(saved, "w", encoding="utf-8") as fh:
            fh.write(story.text)
    if story.text is None:
        raise CannotRun(f"no story or slice matches {opts.story!r}. For a tracker story, save the "
                        "issue (title and body) to a file and pass --acceptance-from FILE")
    rel = story.record if story.kind == "tracker" else record_path(root, profile, story)
    if not inside_repo(root, rel):
        raise CannotRun(f"the story's Proof link escapes the repo: {rel}")
    refuse_symlink(root, rel)
    accepted = acceptance_lines(story.text)
    base = opts.base or story.base or merge_base(root, default_ref(root, opts.default_branch))
    if not base:
        raise CannotRun("no base: pass --base or add **Base:** to the story")
    if not git(root, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}", check=False):
        raise CannotRun(f"base {base} is not a commit in this repo")
    base_matches = Commits(root, [base, story.base]).same(base, story.base)
    if story.kind == "slice" and story.base and not base_matches:
        raise CannotRun(f"the slice's base is {story.base}, and --base names another commit. The pairing "
                        "skills own that field: update it there (git merge-base <default> HEAD), or drop --base")

    docs = docs_roots(profile)
    files = [f for f in changed_since(root, base) if not any(f == d or f.startswith(d + "/") for d in docs)]
    blobs = blob_hashes(root, files)
    commit = (git(root, "rev-parse", "--short", "HEAD", check=False) or "none").strip()
    if files and (git(root, "status", "--porcelain", "--", *files, check=False) or "").strip():
        commit += "+dirty"

    link_to_story = os.path.relpath(os.path.join(root, story.rel), os.path.dirname(os.path.join(root, rel)))
    head = [
        f"# Proof {story.sid}: {story_title(story)}".rstrip(": "), "",
        (f"**Story:** {story.sid}, in the tracker; its acceptance lines are in [{story.sid}/acceptance.md]({link_to_story})"
         if story.kind == "tracker" else f"**Story:** [{story.sid}]({link_to_story})"),
        f"**Commit:** {commit}",
        f"**Base:** {base}",
        f"**Acceptance:** {len(accepted)} lines, hash {acceptance_hash(accepted)}",
        f"**Recorded:** {datetime.date.today().isoformat()}", "",
        "## Files", "", "| Path | Blob |", "|---|---|",
    ]
    if any("\n" in f for f in files):
        raise CannotRun("a changed file has a line break in its name; the record cannot list it")
    head += [f"| {f.replace('|', chr(92) + '|')} | {blobs[f]} |" for f in files] + [""]

    full = os.path.join(root, rel)
    rest = ""
    if os.path.isfile(full):
        old = read_text(full)
        if story.kind == "tracker" and not getattr(story, "title", ""):
            first = old.splitlines()[0] if old else ""
            head[0] = first if first.startswith("# Proof") else head[0]
        at = re.search(r"^## Checks\s*$", old, re.M)
        rest = old[at.start():] if at else ""
    if not rest:
        rows = ["## Checks", "", "| # | Check performed | Expected | Observed | Artifact |", "|---|---|---|---|---|"]
        rows += [f"| {num} |  |  |  |  |" for num, _ in accepted]
        rows += ["", "## Would not catch", "", ""]
        rest = "\n".join(rows)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write("\n".join(head) + "\n" + rest)
    set_base(root, story, base, base_matches)
    add_proof_link(root, story, os.path.relpath(full, os.path.dirname(os.path.join(root, story.rel))))
    print(f"stamped {rel}: {len(files)} files, {len(accepted)} acceptance lines, commit {commit}, base {base}")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    command = argv.pop(0) if argv and argv[0] in ("check", "stamp") else "check"
    ap = argparse.ArgumentParser(prog=f"proof_check.py {command}", description=__doc__.split("\n\n")[0])
    if command == "stamp":
        ap.add_argument("story", help="a story or slice path, or <slug>/<id>")
        ap.add_argument("--base", metavar="SHA", help="the commit the story started from")
        ap.add_argument("--acceptance-from", metavar="FILE", help="a tracker issue saved to a temp file; only its acceptance lines are kept")
    ap.add_argument("--root", default=".", help="the repo (default: current directory)")
    ap.add_argument("--default-branch", metavar="REF", help="what open stories are compared with")
    opts = ap.parse_args(argv)
    try:
        run = run_stamp if command == "stamp" else run_check
        return run(os.path.realpath(opts.root), opts)
    except CannotRun as e:
        print(f"cannot run: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
