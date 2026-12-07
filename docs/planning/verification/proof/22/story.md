**Phase:** 1, proof skeleton
**Blocked by:** #21
**Serves:** R9, R10, R13, R20, R29
**Features:** none (this repo ships skills and has no feature map of its own yet)

## Scenario

Dana pairs with an agent on slices, and her team files stories in GitHub
issues. Some of the repo's stories are from before stories had tasks. She
wants the same record and the same check for all of them, and she does not
want stories finished before proof existed to fail.

## Demo

After this ships, Dana's agent finishes a pairing slice in a scratch repo and
leaves `docs/pairing/proof/0001.md`, with a row she performed herself. It
proves a tracker story from the issue text it saved. I run `proof_check.py`
on that repo, which also holds a story with no tasks and two done stories
before `Since: shop/01-03`. I see the slice, the tracker story, and the older
story checked, the two pre-baseline stories skipped, and the summary
`checked 5 stories, 3 covered, ... 0 failures` in under two seconds.

## Picture

```mermaid
flowchart LR
  slice["Pairing slice"] --> pc{{"proof_check.py"}}
  tracker["Tracker story<br/>saved issue text"] --> pc
  old["Story with no tasks"] --> pc
  before["Done before adoption"] -.->|"skipped"| pc
  pc --> sum(["3 covered, 0 failures"])
```

Every way of working gets the same record, and work finished before proof
existed stays out of the way.

## Acceptance

- [x] When a pair finishes a slice, the agent leaves its record, and the
  record's rows map to the slice's numbered acceptance checks. A slice that
  is shipping or later without one is reported. (R29)
- [x] A story with no tasks is checked like any other. (R29)
- [x] A story kept in a tracker is checked against the issue text saved with
  its record. (R9)
- [x] A row a person performed reads `performed by <name>: <what they saw>`
  and is accepted without a saved file. (R10)
- [x] Stories before the adoption baseline, and stories listed as exempt,
  are skipped. (R13, R20)
- [x] The check finishes in under two seconds on a repo with 200 stories.
  (R13)

## Out of scope

Writing the baseline during adoption (phase 4). The PR (01-04).

## Tasks

- [x] T1: Slices and older stories
- [x] T2: Tracker records and performed-by rows
- [x] T3: Baseline coverage and speed
- [x] T4: Pairing and tracker flows write the record

### T1: Slices and older stories

**Design**

Slices: `<pairing>/slices/[0-9][0-9][0-9][0-9]-*.md`, slug `pairing`. Front
matter supplies `status:`, `base:`, and `proof:`. A slice needs a record at
`shipping`, `in-review`, `merging`, or `merged`. It is open unless `merged`
or `dropped`. Its record defaults to `<pairing>/proof/<NNNN>.md`.
Acceptance items `- [ ] A1. ...` keep their numbers. A v1 story's
`## Acceptance criteria` heading is matched by the same prefix rule, and its
status `done` is the same. `stamp pairing/0007` works, and so does stamping
a slice by its path. The `pairing` `MEMORY-BANK.md` slice format gains the
`proof:` key.

**TDD plan**

1. `AcceptanceLines_Slice_KeepsANumbers`.
2. `AcceptanceLines_V1AcceptanceCriteriaHeading_Parsed`.
3. `Check_ShippingSliceWithoutRecord_Fails`.
4. `Check_BuildingSliceWithoutRecord_Passes`.
5. `Stamp_Slice_UsesFrontMatterBaseAndWritesProofKey`.

**Verify**

```bash
python3 -m unittest tests.test_proof_check -v 2>&1 | tail -3   # expect: OK
```

### T2: Tracker records and performed-by rows

**Design**

A record under `<planning>/<slug>/proof/NN-MM.md` with no story file is a
tracker record. Its acceptance lines come from `proof/NN-MM/story.md`, the
saved issue body, which `stamp --acceptance-from FILE` copies in. It is
checked when present, and the summary adds `T tracker records`. Observed
`performed by <name>: <v>` passes when `norm(v) == norm(expected)`, with `-`
allowed as its artifact. An escaped `\|` stays inside its cell.

**TDD plan**

1. `Check_TrackerRecordWithSavedStory_UsesItsAcceptance`.
2. `Check_TrackerRecordWithoutSavedStory_Fails`.
3. `Stamp_AcceptanceFrom_CopiesStoryMd`.
4. `Check_PerformedByRow_PassesWithoutArtifact`.
5. `Check_EscapedPipeInCell_ParsedAsOneCell`.

**Verify**

```bash
python3 -m unittest tests.test_proof_check -v 2>&1 | tail -3   # expect: OK
```

### T3: Baseline coverage and speed

**Design**

`Proof / Since`: `all`, or a comma list of `<slug>/<id>`. A story is covered
when its slug has no entry, or its id is at or after the entry's id,
compared as integer tuples. `Proof / Exempt` lists exact `<slug>/<id>`
values to skip. Parse each file once.

**TDD plan**

1. `Check_StoryBeforeBaseline_Skipped`.
2. `Check_ExemptStory_Skipped`.
3. `Check_SlugWithoutBaselineEntry_Covered`.
4. `Check_200Stories_UnderTwoSeconds` (generated, with git calls, wall clock).

**Verify**

```bash
python3 -m unittest tests.test_proof_check -v 2>&1 | tail -3   # expect: OK
```

### T4: Pairing and tracker flows write the record

**Design**

`pairing` SKILL.md: when the slice's plan is done, before handing over to
`pair-ship`, follow the `prove` skill for the slice's acceptance checks. A
check the person ran in the step loop reads `performed by <name>: <what
they reported>`. The `prove` skill gains a "Tracker stories" paragraph: save
the issue body (the profile's Tracker Notes, for example
`gh issue view <n> --json body --jq .body`) to a file, then `stamp
<slug>/NN-MM --acceptance-from <file>`. `pair-ship`'s Preflight reads the
record when it checks acceptance. Running both scripts there is phase 2,
R16.

**TDD plan**

1. Walk-through in a scratch repo with a pairing memory bank and one slice.
   Red: `proof_check.py` fails `no proof record` once the slice is set to
   `shipping`. Green: follow the edited `pairing` text and see `0 failures`.
2. Walk-through: a saved issue body proven with `--acceptance-from`, then
   checked.

**Verify**

```bash
grep -n "prove" skills/pairing/pairing/SKILL.md skills/pairing/pair-ship/SKILL.md   # expect: both
```

## Verification

```bash
python3 -m unittest discover -s tests                                  # expect: OK
python3 skills/kernel/prove/scripts/proof_check.py --root <scratch>    # expect: 3 covered, 0 failures
python3 scripts/check-skills.py                                        # expect: exit 0
```

---
Plan: `docs/planning/verification/phases.md` (phase 1, was story 01-03). Design: `docs/planning/verification/design.md`.

