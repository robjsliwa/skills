**Phase:** 1, proof skeleton
**Blocked by:** #20
**Serves:** R9, R13
**Features:** none (this repo ships skills and has no feature map of its own yet)

## Scenario

Priya asked for one review fix after the agent proved the story. The fix
touched the cart template, and nobody ran the demo again. She wants the check
to notice that the evidence was gathered on code that has since changed.

## Demo

After this ships, the agent's proof record lists the files the story
changed, with their hashes and the commit they were taken on. I edit one of
those files, run `proof_check.py`, and see
`FAIL 01-01: stale since 9c41e07: web/cart.html changed`. The agent
re-performs that row and stamps again, and the check says `0 failures`.

## Picture

```mermaid
stateDiagram-v2
  [*] --> Stamped: agent stamps the record
  Stamped --> Recorded: rows written, check passes
  Recorded --> Stale: a stamped file is edited
  Stale --> Stamped: rows re-performed, stamped again
  Recorded --> Merged: PR merges
  Merged --> [*]
```

Evidence lasts only as long as the code it was gathered on. Once the story
merges, the record is history and is not checked for staleness.

## Acceptance

- [x] The record lists every file the story changed, new files included, and
  the commit it was taken on. The agent never types the list. (R9, R13)
- [x] Editing or deleting a listed file makes the check fail, naming the
  commit and the file. (R13)
- [x] Changing the story's acceptance lines after the record was stamped
  makes the check fail. (R13)
- [x] Writing the record itself never makes it stale. (R13)
- [x] A story that has merged is not failed for staleness. (R13)

## Out of scope

Slices, tracker stories, and the adoption baseline (01-03). The PR (01-04).

## Tasks

- [x] T1: stamp
- [x] T2: Staleness and acceptance hash
- [x] T3: Base line, and stamping in prove and tdd

### T1: stamp

**Design**

`proof_check.py stamp STORY [--base SHA]`. STORY is a path or `<slug>/NN-MM`.

1. Base: `--base`, else the story's `**Base:**`, else
   `git merge-base HEAD <default>`. None: exit 2 with
   `no base: pass --base or add **Base:** to the story`.
2. Files: `git diff --name-only <base>` plus
   `git ls-files --others --exclude-standard`, de-duplicated and sorted, minus
   paths under the Planning, Pairing, and Features docs roots.
3. Blobs: one `git hash-object -- <files>` call for files that exist; a
   deleted file gets `-`. Keep 10 characters.
4. Commit: `git rev-parse --short HEAD`, plus `+dirty` when
   `git status --porcelain -- <files>` prints anything.
5. Acceptance: line count and `sha1("\n".join(norm(text)))[:8]`.
6. Rewrite the header and `## Files`; keep `## Checks` and everything after
   it. With no record yet, write one empty row per acceptance line and a
   `## Would not catch` heading.
7. Add `**Proof:** <relative path>` after the story's last header line if it
   is missing.

Default branch: `--default-branch`, else
`git symbolic-ref --short refs/remotes/origin/HEAD`, else `main`, else
`master`.

**TDD plan**

1. `Stamp_ChangedAndUntrackedFiles_ListedWithBlobs`.
2. `Stamp_DocsRootsExcluded`.
3. `Stamp_DirtyTree_CommitMarkedDirty`.
4. `Stamp_NewRecord_PrefillsOneRowPerAcceptanceLine`.
5. `Stamp_ExistingRecord_KeepsChecksRows`.
6. `Stamp_StoryWithoutProofLine_GainsIt`.
7. `Stamp_NoBase_Exits2`.

**Verify**

```bash
python3 -m unittest tests.test_proof_check -v 2>&1 | tail -3   # expect: OK
```

### T2: Staleness and acceptance hash

**Design**

Open: a story `in-progress` or `in-lesson`, or a record path that is in
`git diff --name-only <merge-base>` or untracked. Use one diff call and one
`hash-object` call across all open records.

- Stale: the stamped blob is not a prefix of the current one. One line per
  file: `stale since <commit>: <path> changed (<old> -> <new>)`.
- Acceptance: `acceptance changed since stamp (<n> lines now, <m> stamped)`.
  This is checked on every covered record, open or not.

**TDD plan**

1. `Check_StampedFileEdited_FailsNamingSha` (A2 in the requirements).
2. `Check_StampedFileDeleted_FailsAsStale`.
3. `Check_AcceptanceEditedAfterStamp_Fails`.
4. `Check_MergedStoryWithEditedFile_NotStale`.

**Verify**

```bash
python3 -m unittest tests.test_proof_check -v 2>&1 | tail -3   # expect: OK
```

### T3: Base line, and stamping in prove and tdd

**Design**

`story` FORMAT.md gains `**Base:**` (written by `tdd` at in-progress from
`git rev-parse --short HEAD`). `tdd` writes it. The `prove` loop starts
with `stamp`. After a stale failure, `prove` re-performs the rows whose
checks exercise the changed files, then stamps again.
`PROOF-FORMAT.md` documents the header and `## Files`.

**TDD plan**

1. Walk-through on the 01-01 scratch repo: edit a stamped file and see the
   stale FAIL. Follow `prove`'s re-perform step and see `0 failures`. Save
   both outputs.

**Verify**

```bash
grep -n "Base:" skills/kernel/story/FORMAT.md skills/kernel/tdd/SKILL.md   # expect: both
```

## Verification

```bash
python3 -m unittest discover -s tests                                   # expect: OK
echo "<!-- -->" >> <scratch>/<a stamped file>
python3 skills/kernel/prove/scripts/proof_check.py --root <scratch>; echo $?
# expect: "FAIL 01-01: stale since <sha>: <file> changed ..." and 1
python3 scripts/check-skills.py                                         # expect: exit 0
```

---
Plan: `docs/planning/verification/phases.md` (phase 1, was story 01-02). Design: `docs/planning/verification/design.md`.

