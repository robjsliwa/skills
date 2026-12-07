# Proof format

A proof record is one markdown file beside the story it proves, never inside
it (ADR 0006 in this repo's design). Saved outputs sit in a folder of the same
name.

```text
docs/planning/<slug>/
  stories/01-02-owner-applies-a-discount.md    **Proof:** ../proof/01-02.md
  proof/
    01-02.md                                   the record
    01-02/                                     saved outputs, screenshots
      a1-total.txt
      a2-unknown.txt
docs/pairing/
  slices/0007-invoice-totals.md                proof: ../proof/0007.md (front matter)
  proof/0007.md, 0007/
```

## The record

```markdown
# Proof 01-02: Owner applies a discount

**Story:** [01-02](../stories/01-02-owner-applies-a-discount.md)
**Commit:** 9c41e07+dirty
**Base:** 4b20aa1
**Acceptance:** 3 lines, hash 5e1a0c2d
**Recorded:** 2026-12-07

## Files

| Path | Blob |
|---|---|
| src/shop/discount.py | 3f1c9e2d0a |
| web/templates/cart.html | a07d551be4 |

## Checks

| # | Check performed | Expected | Observed | Artifact |
|---|---|---|---|---|
| A1 | `curl -s localhost:8080/cart/demo?code=SAVE10 \| grep total` | `total: 90.00` | `total: 90.00` | [a1-total.txt](01-02/a1-total.txt) |
| A2 | `curl -s localhost:8080/cart/demo?code=NOPE` | `That code isn't valid` | `That code isn't valid` | [a2-unknown.txt](01-02/a2-unknown.txt) |
| A3 | Apply SAVE10 on a phone in Safari | `90.00` | not run: needs a phone. Step: open /cart/demo on the phone, apply SAVE10, expect the total 90.00 | - |
| F1 | order-total, How to see it | `Total 190.00` | `Total 190.00` | [f1-order-total.txt](01-02/f1-order-total.txt) |

## Would not catch

Codes applied in the admin panel. Currencies other than USD.
```

## Who writes what

| Part | Written by | How |
|---|---|---|
| Title, `Story`, `Commit`, `Base`, `Acceptance`, `Recorded`, `## Files` | `proof_check.py stamp` | from git and the story; rewritten on every stamp |
| One empty row per acceptance line | `stamp`, the first time | so no line is forgotten |
| `Check performed`, `Expected` | the builder, before running | from the acceptance line, the Demo, the feature file's "How to see it" |
| `Observed`, `Artifact` | the builder, after running | copied from the saved output |
| `F` rows | the builder | one per neighbouring feature the change touched |
| `## Would not catch` | the builder | what the checks leave unobserved |

`stamp` keeps everything from `## Checks` down, so stamping again never loses
a row.

## Header fields

- **Commit.** `git rev-parse --short HEAD` when the record was stamped, with
  `+dirty` when any stamped file had uncommitted changes: the evidence was
  taken on that commit plus work not yet committed. The stale message names
  it. After the work is committed, stamp again to record the clean sha. No
  file changed, so nothing needs re-performing; the content hashes are what
  pin the evidence, and they are the same.
- **Base.** The commit the story started from: `--base`, else the story's
  `**Base:**` line (a slice's `base:` key), else the merge base with the
  default branch. The check fails a record whose base is not the story's, so
  `stamp` keeps the two in step: a story with no `Base` line gains the base
  that was used, and `--base` naming another commit rewrites the story's
  line. A pairing slice is different, because the pairing skills own its
  `base:` key: `stamp` adds one when it is missing and refuses a `--base`
  that names another commit. Update the slice's base the pairing way, then
  stamp without the flag.
- **Acceptance.** The number of acceptance lines and a short hash of their
  text. Ticking a box does not change it. Rewording a line does.
- **Files.** Every path that differs from the base in the working tree, new
  files included, with the first ten characters of its git blob hash. A
  deleted file has `-`. Paths under the planning, pairing, and feature docs
  roots are left out, so writing the record never makes it stale. Files git
  ignores are left out too. A generated file that is not ignored (a bytecode
  cache, a build output) gets stamped and will make the record stale the
  next time it is regenerated: add it to `.gitignore`.

## Rows

One row per acceptance line, keyed `A1..An` in the order the lines appear. A
line that already starts `A3.` (a pairing slice) keeps its number. Extra rows
may use any other key (`F1` for a neighbouring feature) and are held to the
same rules.

`Observed` is one of three things:

| Form | Meaning | Needs |
|---|---|---|
| a value | the builder saw this | an `Artifact` link to a file under the record's folder that contains the value; the value equals `Expected` |
| `not run: <reason>` | nobody performed this check | a reason; then the step and expected result for a person |
| `performed by <name>: <value>` | a person, never the agent, did it and reported this | the value equals `Expected`; `-` is fine as the artifact |

Comparison strips the cell, drops one pair of surrounding backticks, and
collapses runs of whitespace, line breaks included, on both sides and in the
saved output. So a value may span two neighbouring output lines
(`SAVE10 applied Total: 90.00`), which is how one row proves an acceptance
line that promises two things. Write a pipe inside a cell as `\|`. Keep
asserted values short and exact: the line or field that proves the
acceptance line, not a paragraph.

A screenshot or a recording is a supporting artifact. Link it in the
`Check performed` cell. The `Artifact` cell holds the file with the asserted
value.

## What the check enforces

`proof_check.py` prints one line per problem and a summary, and exits 1 on
any problem.

| Line | Means |
|---|---|
| `FAIL 01-02: no proof record (expected <path>)` | the story is `done` (a slice is `shipping` or later) with no record |
| `FAIL 01-02: no acceptance lines` | the story has nothing to prove against; fix the story |
| `FAIL 01-02: A2 has no row` | an acceptance line with no row |
| `FAIL 01-02: A2 has no observed value` | an empty Observed cell |
| `FAIL 01-02: A2 not run needs a reason` | `not run:` with nothing after it |
| `FAIL 01-02: A2 has no artifact` | a value with no link to a saved output |
| `FAIL 01-02: A2 artifact missing: <path>` | the linked file does not exist |
| `FAIL 01-02: A2 artifact escapes proof folder` | the link points outside the record's folder |
| `FAIL 01-02: A2 observed value not found in <path>` | the value is not in the saved output |
| `FAIL 01-02: A2 expected "90.00", observed "100.00"` | they differ |
| `FAIL 01-02: record not stamped` | no header; run `stamp` |
| `FAIL 01-02: acceptance changed since stamp (4 lines now, 3 stamped)` | the story was edited after the evidence |
| `FAIL 01-02: stale since 9c41e07: web/templates/cart.html changed (a07d551be4 -> 0c33e1f2aa)` | a stamped file changed; re-perform and stamp |
| `FAIL 01-02: stale since 9c41e07: src/late.py changed and is not in the stamp` | a file changed since the base that the stamp does not list: added after the proof, or its row was removed |
| `FAIL 01-02: bad blob for <path>` | a Files row with an empty or malformed hash; run `stamp` again |
| `FAIL 01-02: stamped path escapes the repo: <path>` | a Files row pointing outside the repo; it is not read |
| `FAIL 01-02: proof link escapes the repo` | the story's `Proof` link points outside the repo; `stamp` refuses to write there |
| `FAIL 01-02: record base differs from the story's Base (4b20aa1)` | the record was stamped from another base than the story names; run `stamp` again |
| `FAIL 01-02: base 4b20aa1 is not a commit in this clone` | the record's base is missing, usually a shallow clone |
| `FAIL repo: no default branch found ...` | the script cannot tell open stories from merged ones; fetch the default branch or pass `--default-branch` |
| `FAIL 142: no saved acceptance lines (expected <path>)` | a tracker record without its `acceptance.md` |

A wrong value usually prints two lines for one row: expected against
observed, and observed not found in the output.

The summary reads
`checked 12 stories, 5 covered, 1 not run rows, 0 failures`. When any row is
`performed by`, a line before it says how many, because those rows rest on a
person's word and no saved output:
`note: 2 rows were performed by a person, with no saved output`.
Exit codes: 0 pass, 1 a check failed, 2 the script cannot run (not a git work
tree, bad arguments, no base to stamp from).

**Covered.** The profile's `## Proof` section sets the baseline. `Since: all`
covers every story. `Since: shop/02-04, pairing/0007` covers each named slug
from that id on, and every slug it does not name. `Exempt:` lists single
stories to skip. With no `Since:` line the repo has not adopted proof: the
script prints a notice and exits 0.

**In CI.** The script needs the default branch and the record's base commit
to tell open stories from merged ones, so check out with full history (for
GitHub Actions, `fetch-depth: 0`). Without them it fails and says so; it does
not pass quietly. The profile switches the checks on, so treat a change to
its `## Proof` section like a change to CI configuration.

**Open.** Staleness is checked only while a story is open: its status is
`in-progress` or `in-lesson` (a slice: anything before `merged`), or its
record differs from the default branch (a new or changed record on a feature
branch, or uncommitted). Once the change merges, the record is history and
later stories may change the same files freely. The feature file's
`**Status:** verified <sha>` line is the living claim after that.

## Tracker stories

When stories live in a tracker, there is no story file to read, and the story
is not copied into the repo. Save the issue to a temporary file and stamp
against it:

```bash
gh issue view 142 --json title,body --jq '"# " + .title + "\n\n" + .body' > /tmp/142.md
python3 <skill-dir>/scripts/proof_check.py stamp shop/142 --acceptance-from /tmp/142.md --base <sha>
```

Only the acceptance lines are kept, in
`docs/planning/shop/proof/142/acceptance.md`; the record is
`docs/planning/shop/proof/142.md`, titled from the issue's `# ` line. The
check reads the saved lines, so the issue needs a `## Acceptance` section
with checkbox items, which is what `to-story` publishes. If the issue's
acceptance changes, stamp again with `--acceptance-from`; the check cannot see
the tracker. A tracker story has no `Base` line, so pass `--base` each time.

## A failing record, then a fixed one

The builder runs the discount check and the page still shows the old total.
It records what it saw:

```markdown
| A1 | `curl -s localhost:8080/cart/demo?code=SAVE10 \| grep total` | `total: 90.00` | `total: 100.00` | [a1-total.txt](01-02/a1-total.txt) |
```

```text
$ python3 docs/agents/checks/proof_check.py
FAIL 01-02: A1 expected "total: 90.00", observed "total: 100.00"
checked 4 stories, 4 covered, 1 not run rows, 1 failures
```

The tests were green, so a test is missing. The builder writes
`Cart_ApplyingCode_UpdatesTotal`, sees it fail, fixes the handler, runs the
check again, saves the new output, and stamps:

```text
$ python3 docs/agents/checks/proof_check.py stamp shop/01-02
stamped docs/planning/shop/proof/01-02.md: 3 files, 3 acceptance lines, commit 9c41e07+dirty, base 4b20aa1
$ python3 docs/agents/checks/proof_check.py
checked 4 stories, 4 covered, 1 not run rows, 0 failures
```

A review fix then edits the template. Nobody re-runs the demo:

```text
$ python3 docs/agents/checks/proof_check.py
FAIL 01-02: stale since 9c41e07: web/templates/cart.html changed (a07d551be4 -> 0c33e1f2aa)
checked 4 stories, 4 covered, 1 not run rows, 1 failures
```
