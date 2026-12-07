**Phase:** 1, proof skeleton
**Blocked by:** none
**Serves:** R9, R10, R12, R13
**Features:** none (this repo ships skills and has no feature map of its own yet)

## Scenario

Priya approves pull requests that agents built. Today a story says "done" and
she has to take the agent's word that the demo worked. She wants the agent to
leave a record of what it saw, and one command that tells her whether that
record holds up.

## Demo

After this ships, in a scratch repo with a small CLI story, I ask the agent to
build it with `tdd`. It ends with `proof/01-01.md`, one row per acceptance
line, each backed by a saved output file. I run `proof_check.py --root
<scratch>` and see `0 failures`. I change one Observed cell, run it again, and
see `FAIL 01-01: A2 expected "90.00", observed "100.00"` and exit code 1.

## Picture

```mermaid
flowchart LR
  agent(["Agent finishes<br/>the story"]) --> rec["Proof record<br/>one row per<br/>acceptance line"]
  agent --> art["Saved outputs"]
  priya(["Priya"]) -->|"runs"| pc{{"proof_check.py"}}
  rec --> pc
  art --> pc
  pc -->|"every row holds"| ok(["0 failures"])
  pc -->|"missing or disagrees"| fail(["FAIL 01-01: A2 ..."])
```

The agent's claim and its evidence are files, and Priya's command rules on
them without asking the agent.

## Acceptance

- [x] A story finished with `tdd` has a proof record with one row per
  acceptance line, and the check passes. (R9, R12)
- [x] Every observed value in the record is copied from a saved output file,
  and the check fails when it is not found there or the file is missing.
  (R10, R13)
- [x] A story marked done with no record, a line with no row, and a story
  with no acceptance lines are each reported by name. (R13)
- [x] A row whose observed value differs from its expected value is reported.
  (R13)
- [x] A check the agent could not do here reads `not run: <reason>`, with the
  step and expected result for a person, and the check accepts it. (R10)
- [x] When observed differs from expected while the tests pass, `tdd` writes
  the missing test first, then fixes, then records again. (R12)

## Out of scope

Stale proof and stamping (01-02). Slices, tracker stories, older stories,
and the adoption baseline (01-03). The PR and the README (01-04).

## Tasks

- [x] T1: Parser and CLI contract
- [x] T2: Row checks
- [x] T3: The prove skill and PROOF-FORMAT
- [x] T4: tdd wiring

### T1: Parser and CLI contract

**Design**

Files: `skills/kernel/prove/scripts/proof_check.py` (new),
`tests/test_proof_check.py` (new), `tests/helpers.py` (fixture builders:
temp git repo, profile, story, record, artifact).

```text
proof_check.py [check] [--root DIR] [--default-branch REF]
proof_check.py stamp STORY [--root DIR] [--base SHA] [--acceptance-from FILE]   # 01-02
exit 0 pass, 1 a check failed, 2 cannot run (not a git work tree, bad args)
stdout: one "FAIL <id>: <reason>" per problem, then
        "checked N stories, M covered, K not run rows, F failures"
```

Profile: `docs/agents/profile.md` under `--root`. A `## Name` line starts a
section; `Key: value` lines hold values; text from ` #` on is a comment. Read
`Docs / Planning` (default `docs/planning`), `Docs / Pairing` (default
`docs/pairing`), `Proof / Since`. No profile or no `Since`: print
`proof not adopted: run /repo-setup to switch it on` and exit 0. This story
handles `Since: all`; per-slug lists come in 01-03.

Pure functions over text, so most tests need no git:

```python
def parse_profile(text) -> dict[str, dict[str, str]]
def parse_story(path, text) -> Story   # id NN-MM from the name, slug from the folder,
                                       # status from **Status:**, proof link from **Proof:**
def acceptance_lines(text) -> list[tuple[str, str]]
    # under the first "## Acceptance..." heading, until the next "## ";
    # items "- [ ]" or "- [x]"; indented lines continue the item;
    # "A3. ..." keeps its number, otherwise A1.. in order
```

Stories: `<planning>/*/stories/[0-9][0-9]-[0-9][0-9]-*.md`. A story needs a
record when its status is `done`.

**TDD plan**

1. `ParseProfile_SectionsAndComments_ReturnsValues`.
2. `Check_NoSince_PrintsNoticeAndExits0`.
3. `Check_NotAGitRepo_Exits2`.
4. `AcceptanceLines_Story_NumbersInOrder`.
5. `AcceptanceLines_ContinuationLines_JoinedToItem`.

**Verify**

```bash
python3 -m unittest tests.test_proof_check -v 2>&1 | tail -3   # expect: OK
```

### T2: Row checks

**Design**

Record path: the story's `**Proof:**` link, else
`<planning>/<slug>/proof/<NN-MM>.md`. In `## Checks`, split each row on pipes
not preceded by a backslash. Skip the header and `---` rows. The columns are
`#`, Check performed, Expected, Observed, Artifact.

```python
def norm(s):   # strip, drop one pair of surrounding backticks, collapse whitespace
def check_rows(story, record_path) -> list[str]:
    # every acceptance num needs a row
    # observed "not run: <r>" -> ok, counted
    # else artifact is [text](path), resolved against the record's folder,
    #   inside <record stem>/ (else "escapes proof folder"), must exist,
    #   norm(observed) in norm(file text), norm(observed) == norm(expected)
```

Reasons, exactly: `no proof record (expected <path>)`, `no acceptance lines`,
`A<n> has no row`, `A<n> has no observed value`,
`A<n> artifact missing: <path>`, `A<n> artifact escapes proof folder`,
`A<n> observed value not found in <path>`,
`A<n> expected "<e>", observed "<o>"`.

**TDD plan**

1. `Check_DoneStoryWithoutRecord_FailsNamingStory`.
2. `Check_StoryWithoutAcceptance_FailsNamingStory`.
3. `Check_AcceptanceLineWithoutRow_Fails`.
4. `Check_ArtifactMissing_Fails`.
5. `Check_ArtifactOutsideProofFolder_Fails`.
6. `Check_ObservedNotInArtifact_Fails`.
7. `Check_ObservedDiffersFromExpected_Fails` (A3 in the requirements).
8. `Check_NotRunRow_PassesAndIsCounted`.
9. `Check_ProvenStory_Exits0`.

**Verify**

```bash
python3 -m unittest tests.test_proof_check -v 2>&1 | tail -3   # expect: OK
```

### T3: The prove skill and PROOF-FORMAT

**Design**

`skills/kernel/prove/SKILL.md` (under 200 lines) and `PROOF-FORMAT.md`.
SKILL.md says when to use it: a builder at "Perform the Demo," and later a
code-along debrief and `pair-ship`. It sets out the loop. For each
acceptance line, pick a check, run it, and save the full output to
`proof/NN-MM/a<n>-<word>.txt`. Copy the asserted value from that file into
Observed. Write `not run: <reason>` with the person's step and expected
result when a check cannot be done here. Then run the check. It also holds
the requirements' failure modes. PROOF-FORMAT.md holds the record from the
design's "Proof record" section, the row grammar, the check's rules, and a
worked example. The script is named as "the `prove` skill's
`scripts/proof_check.py`." The story format gains `**Proof:**`, with a field
note.

**TDD plan**

1. Red: `check-skills.py` with a `prove/SKILL.md` whose `name` is wrong fails;
   green with the real front matter.

**Verify**

```bash
python3 scripts/check-skills.py; wc -l skills/kernel/prove/SKILL.md   # expect: exit 0, under 200
```

### T4: tdd wiring

**Design**

In `tdd` SKILL.md, "Perform the Demo" follows the `prove` skill, and the
check must pass before acceptance is ticked. "Acceptance" ticks lines from
the record, not from memory. Add the R12 loop: observed differs while tests
pass means a test is missing. Write it red first, fix, re-record the row,
and check again. Replace text rather than adding beside it.

**TDD plan**

1. Walk-through in a scratch repo under the scratchpad: a ten-line Python
   CLI and one story with three acceptance lines, one needing a phone. Red:
   run the check before any record exists and see `no proof record`. Green:
   follow the edited `tdd` text, then run the check and see `1 not run rows,
   0 failures`. Save both outputs as this story's artifacts.

**Verify**

```bash
python3 skills/kernel/prove/scripts/proof_check.py --root <scratch>; echo $?
# expect: "... 1 not run rows, 0 failures" and 0
```

## Verification

```bash
python3 -m unittest discover -s tests                                  # expect: OK
python3 skills/kernel/prove/scripts/proof_check.py --root <scratch>    # expect: 0 failures
python3 scripts/check-skills.py                                        # expect: exit 0
```

---
Plan: `docs/planning/verification/phases.md` (phase 1, was story 01-01). Design: `docs/planning/verification/design.md`.

