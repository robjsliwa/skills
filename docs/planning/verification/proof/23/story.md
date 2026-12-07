**Phase:** 1, proof skeleton
**Blocked by:** #20
**Serves:** R11, R14, R20, R30, R33
**Features:** none (this repo ships skills and has no feature map of its own yet)

## Scenario

Sam opens the PR after an agent built a story. Today the Testing section is
written from the agent's memory of the chat. Sam wants it copied from the
record the check already passed: what was expected, what was seen, and what
was not run.

## Demo

After this ships, I ask for the PR body for the 01-01 scratch story. The
Testing section shows the same rows as `proof/01-01.md`, including the
`not run: needs a phone` row, and a "would not catch" line. I open the
README's "Proving it works" section and follow its example from a failing
check to a passing one.

## Picture

```mermaid
flowchart LR
  subgraph before["Before"]
    chat["Chat memory"] --> t1["Testing: tests pass"]
  end
  subgraph after["After"]
    rec["Proof record<br/>check passed"] --> t2["Testing: expected,<br/>observed, not run,<br/>would not catch"]
  end
```

The PR stops paraphrasing the session and starts quoting the record.

## Acceptance

- [x] The PR's Testing section lists each row with expected and observed,
  keeps `not run` rows, and says what the checks would not catch. (R14)
- [ ] With no record, the Testing section says so rather than inventing
  rows. (R14)
- [x] The repo profile says what counts as evidence for UI, API, CLI, job,
  and library changes, and a new repo gets defaults from one question. (R11,
  R20)
- [x] The README explains proof with a failing-then-fixed example and lists
  `prove` in the kernel reference. (R30)
- [x] Someone installing the plugin gets `prove`, and the changelog says so.
  (R33)

## Out of scope

The feature map parts of the README (phase 2), red proof and review (phase
3), adoption (phase 4).

## Tasks

- [x] T1: pr wiring
- [x] T2: Profile evidence rules
- [x] T3: README, changelog, manifest

### T1: pr wiring

**Design**

`pr` SKILL.md, "Find the sources": the story's proof record. "Write the
body": Testing is a table from the record's Checks rows (Check, Expected,
Observed). Keep `not run` rows with their reason. Then add the record's
"Would not catch" and the commit the proof was stamped on. With no record,
Testing says `no proof record` and lists what was actually run.
`pr/assets/pr-template.md` changes to match.

**TDD plan**

1. Walk-through: write the PR body for the 01-01 scratch story and compare
   its Testing rows with the record's, row by row. Red before the edit: the
   template has no rows from the record.

**Verify**

```bash
grep -n -i "proof" skills/kernel/pr/SKILL.md skills/kernel/pr/assets/pr-template.md   # expect: both
```

### T2: Profile evidence rules

**Design**

`repo-setup` `PROFILE-FORMAT.md` gains the `## Proof` section (`Since`,
`Exempt`, `Check`, and the five evidence lines from the design) and its
field rows. `SKILL.md` step 2 gains one question that shows the evidence
defaults and asks once. Step 4 writes `Since: all` for a repo with no done
stories. A repo with done stories gets the phase 4 adoption path. Until then
it says so and writes nothing. `prove` reads the evidence line for the
change's kind when choosing a check.

**TDD plan**

1. Red: `proof_check.py` on a scratch repo whose profile has no `## Proof`
   prints `proof not adopted`; green after writing the section as the format
   says.

**Verify**

```bash
grep -n "^## Proof" skills/kernel/repo-setup/PROFILE-FORMAT.md   # expect: one line
```

### T3: README, changelog, manifest

**Design**

The README gains a top-level section "Proving it works" after "Reviewing a
change," linked from the nav row. It covers why green tests are not proof;
the proof table with a failing-then-fixed example, showing the check's
output before and after; the script and its exit codes; and what it does not
catch (a forged artifact, the wrong story, anything no acceptance line asks
about). Add a kernel reference row for `prove`. "Where things go" gains
`planning/<feature>/proof/`. Add a CHANGELOG line under Unreleased, and list
`./skills/kernel/prove` in `plugin.json`.

**TDD plan**

1. Red: `plugin.json` has no `prove` entry; green after.

**Verify**

```bash
python3 -c "import json;print([s for s in json.load(open('.claude-plugin/plugin.json'))['plugins'][0]['skills'] if 'prove' in s])"
# expect: ['./skills/kernel/prove']
python3 skills/kernel/visualize/scripts/mermaid_check.py README.md   # expect: all pass
```

## Verification

```bash
python3 -m unittest discover -s tests          # expect: OK
python3 scripts/check-skills.py                # expect: exit 0
grep -rn "—" skills/kernel/prove skills/kernel/pr README.md CHANGELOG.md   # expect: no output
```

---
Plan: `docs/planning/verification/phases.md` (phase 1, was story 01-04). Design: `docs/planning/verification/design.md`.

