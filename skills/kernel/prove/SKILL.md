---
name: prove
description: >-
  Record what was actually observed when a finished story or slice was used the
  way a person would use it: one row per acceptance line (the check performed,
  what was expected, what was observed, the saved output it came from), stamped
  by a script with the commit and the content hash of every file the change
  touched, and checked by that script for missing rows, values that disagree,
  and code that moved after the evidence was taken. Use when a builder reaches
  "Perform the Demo" (tdd, light), when a pairing slice's plan is done, at a
  code-along debrief, when proof_check.py reports stale or missing proof, or
  when the user says "prove it works," "show me it works," "record the proof,"
  or "what did you actually see."
argument-hint: "The story or slice file, or <slug>/<id>. Inferred from the story being built when omitted."
---

# Prove

Green tests say the code agrees with its tests. They do not say the change a
person was promised works. This skill ends a story with a **proof record**: for
every acceptance line, what was done, what should have happened, and what did
happen, copied from saved output. A script stamps the record and rules on it,
so "done" does not rest on the builder's word.

`<skill-dir>` is the folder this `SKILL.md` was loaded from.

- [PROOF-FORMAT.md](PROOF-FORMAT.md): the record, the row grammar, what the
  check enforces, tracker stories, slices, and a worked example.
- `scripts/proof_check.py`: `stamp` writes the record's header; `check` (the
  default) rules on every record in the repo. Python 3 standard library only.

Run the script as the profile's `Proof / Check` line says when the repo has its
own copy (`docs/agents/checks/proof_check.py`, written by `repo-setup`).
Otherwise run `python3 <skill-dir>/scripts/proof_check.py`.

## Inputs

- **The story or slice**: its Acceptance lines, Demo, and Verification.
- **The feature files** it names in `Features:` (the `feature-map` skill):
  each one's "How to see it" is the path a person takes to the change.
- **`docs/agents/profile.md`**: `Run the app`, and the `## Proof` section,
  which says what counts as evidence for each kind of change (UI, API, CLI,
  job, library).

No `## Proof` section in the profile means the repo has not adopted proof.
Still record what you observed, and say once that `/repo-setup` switches the
checks on.

## The loop

1. **Stamp.** `proof_check.py stamp <story>`. It creates the record beside the
   story (`proof/NN-MM.md`, or `docs/pairing/proof/NNNN.md` for a slice) with
   the commit, the base, the acceptance hash, every file changed since the
   base with its content hash, and one empty row per acceptance line. It adds
   the `**Proof:**` link to the story. Never type any of that by hand.

2. **Write Expected first.** For each row, fill `Check performed` and
   `Expected` from the acceptance line, the Demo, and the feature file's "How
   to see it", before running anything. Expected is what the story promised.
   It is never edited afterwards to match what happened.

3. **Use the thing as a person would.** Start the app with `Run the app`, do
   the steps, and look at the result. Pick the evidence the profile names for
   this kind of change: a value read from the rendered page, a field of an API
   response, a line of CLI output, a row a job wrote. A test run is a check for
   a task, not proof of an acceptance line, unless the profile says the change
   has no other surface (a library).

4. **Save the output, then copy from it.** Write each check's whole output to
   `proof/<id>/a<n>-<word>.txt` (for example
   `curl -s localhost:8080/cart/demo > docs/planning/shop/proof/01-02/a1-total.txt`).
   Copy the asserted value from that file into `Observed`, and link the file in
   `Artifact`. A screenshot or recording is welcome as a second link in the
   `Check performed` cell. It supports a row and never replaces the value.

5. **Say what you could not do.** A check that cannot be performed here reads
   `not run: <reason>`, followed by the exact step and the expected result for
   the person who can do it. A check a person performed and reported reads
   `performed by <name>: <what they reported>`. Both are valid rows. A guessed
   value is not, and `performed by` is never used for something an agent did:
   an agent's check has saved output, or it was not run.

6. **Check the neighbours.** A builder tends to test only what it just built.
   Run the `feature-map` skill's `feature_map_check.py touching --record
   <record>`: it lists every feature whose code this change touched. For each
   of those, and each feature the story names, whose "How to see it" no `A`
   row already performed, perform it and add a row keyed `F1`, `F2`, and so
   on, held to the same rules. A feature's status becomes `verified` only if
   its steps were performed here. With no feature map, skip this and say so
   under "Would not catch".

7. **Write "Would not catch".** One or two honest lines: what these checks
   leave unobserved (another browser, real payment, load, data the seed lacks).

8. **Run the check.** `proof_check.py` must exit 0 before the story is marked
   done. Tick each acceptance line from its row, not from memory. Leave a line
   unticked when its row is `not run`, and say why; the story can still be
   done, with the gap on record.

When the work is committed later, stamp once more so the record names the
commit instead of `<sha>+dirty`. Nothing changed, so nothing is re-performed.

## When observed differs from expected

The record is doing its job. Do not touch `Expected`.

- **Tests pass, the row disagrees.** A test is missing. Write the test that
  shows the disagreement and watch it fail (a `Red proof` journal entry, see
  the `tdd` skill's `TESTS.md`), fix the code, re-perform the row, save the
  new output, stamp again, and run the check.
- **The story was wrong**, and the user agrees: change the acceptance line
  with them, then stamp again. The check fails until you do, because the
  acceptance hash changed.
- **The cause is not obvious.** Hand over to `diagnose` with the row's check
  as the reproduction.

## When the check says stale

`stale since <commit>: <path> changed` means a stamped file changed after the
evidence was taken, usually a review fix. Re-perform the rows whose checks
exercise the changed files (when unsure, all of them), save the new outputs,
stamp again, and run the check. Stamping without re-performing is stating a
result you did not run.

## Other shapes

- **A pairing slice.** Rows map to the slice's `A1.`, `A2.` acceptance lines
  and each line's `Check`. A check the person ran in the step loop is a
  `performed by` row.
- **A v1 story** (no `## Tasks`): the same record. Its acceptance lines are
  under `## Acceptance criteria`.
- **A tracker story.** Save the issue's title and body to a temporary file
  (the profile's Tracker Notes; PROOF-FORMAT.md has the `gh` line), then
  `proof_check.py stamp <slug>/<id> --acceptance-from <file> --base <sha>`.
  The record lives at `docs/planning/<slug>/proof/<id>.md`. Only the
  acceptance lines are saved beside it; the story stays in the tracker.
- **Code-along.** The record proves the code the person wrote, never the
  reference solution. Perform what you can; what they ran is `performed by`.

## Failure modes

| Situation | What to write |
|---|---|
| No `Run the app` command in the profile | `not run: no run command`. Say once that `/repo-setup` would record one |
| The check needs a human (a phone, a sign-in) | `not run: needs <what>`, then the exact step and the expected result |
| The story has no acceptance lines | Stop. The check fails and names the story; fix the story first |
| The feature file and the code disagree | The code is ground truth. Update the feature file and journal a `Decision` |
| A value changes every run (a timestamp, an id) | Assert the part that does not change, and save the whole output |
| The app cannot start here | `not run: <the error, one line>` on each row it blocks, and report it |

## Rules

- **Nothing typed from memory.** Observed values are copied from saved output.
  The script checks that each one is in its file.
- **`not run` is always allowed.** An honest gap beats a confident guess, and
  the PR shows it to the person approving.
- **Expected comes from the story**, before the run, and does not move.
- **The script decides.** Files touched, hashes, row counts, and staleness are
  the script's facts. Never state them yourself.
- **Proof is not review.** The record says what the builder saw.
  `review-change` re-performs the checks on its own and reports where it sees
  something else.
- **Proof does not show the story was the right story.** The story critic and
  the person who approved the story own that.
- No em dashes in the record.
