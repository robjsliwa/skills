# Verification (feature map and proof): Requirements

**Status:** Draft
**Date:** 2026-12-07
**Owner:** Rob Sliwa
**Related:** `skills/kernel/fact-check` (the ledger pattern this reuses), `skills/kernel/review-change`, `skills/engineering/test-along`, ADR 0001 (story owns tasks)

Agents in these skills can finish a story with green tests while the change a
person was promised does not work, and nothing durable records what was
actually observed. Vague requests ("the discount box is broken") also force the
agent to guess which part of the product is meant. This change adds a
user-facing feature map and a per-story proof record to the kernel, wires both
into the existing build, review, and PR skills, and documents how a repo that
is already in phase N adopts them.

Save this file as `docs/planning/verification/requirements.md` and build from
it. This repo is the product: the deliverables are skill files, scripts, and
docs, not application code.

## Goals

- G1. "Done" for a story means every acceptance line has recorded evidence of
  what was observed, tied to the commit it was observed on.
- G2. Any skill can turn a vague, user-worded reference into the exact
  feature, its surface, its code, and how to see it working.
- G3. Evidence expires when the code moves, and a script, not the agent's
  memory, says so.
- G4. A check or regression test counts only after it has been seen failing.
- G5. A repo in the middle of phase N can adopt all of this without redoing
  finished work.
- G6. Everything stays agent-agnostic. Claude Code specifics are optional
  glue written per repo.

## Non-goals

- Not a test framework or browser driver. The skills say what to capture; the
  repo's own tools capture it.
- No retroactive proof for stories already `done` at adoption.
- No kernel skill named `verify`. A skill with that name installed globally
  would run before commits in every repo on Claude Code and replace the
  built-in `/verify`.
- Proof does not show the story was the right story. The `story` critic and
  the person approving the story still own that.
- `test-along` stays independent. It must not read the proof record as
  evidence.
- No change to deprecated skills or to the learning skills.

## Actors and surfaces

| Actor | Surface | Wants |
|---|---|---|
| Builder agent (`tdd`, `pairing`, `light`) | story file, feature map, proof record | to know what to build, where, and what counts as done |
| Person building a story (`code-along`) | lesson, feature map, debrief | to know where the story sits in the product and to see their own build proven |
| Reviewer agent (`review-change`) | spec, feature map, diff | to re-perform checks without trusting the builder |
| Person approving a PR | PR body `Testing` section | to see expected, observed, and what was not run |
| CI or a pre-commit step | the two check scripts, by exit code | to block stale or missing evidence |
| Person adopting mid-project | `/repo-setup`, README | to switch on the new rules without rework |

## Behavioral requirements

### Feature map (new kernel skill `feature-map`)

- **R1.** The skill owns a feature map at the profile's `Docs / Features`
  path (default `docs/features`): a `README.md` index plus one file per
  feature. A `FORMAT.md` in the skill defines both.
- **R2.** A feature file is written from the user's point of view and holds:
  name; where it lives (route, screen, command, endpoint, with the visible
  labels); the code paths behind it; seed or setup needed; what the user sees,
  including unhappy paths; numbered "How to see it" steps a person or agent
  can perform; and a status line, `verified <sha>` or `unverified: <reason>`.
- **R3.** Given a user-worded reference to part of the product, when `start`,
  `light`, `diagnose`, or `tdd` begins work, it shall read the index and name
  the matching feature before touching code. If none matches, it says so and
  asks.
- **R4.** The story format gains a `**Features:**` header line listing feature
  slugs. `to-story`, `light`, and `pair-slice` fill it. A story may name a
  feature that does not exist yet; the builder creates the file.
- **R5.** When a story changes what the user sees, `tdd` (and `pairing` at
  slice end) shall update the feature file in the same change, before the
  story is marked done.
- **R6.** `review-change`'s Decisions axis shall report a finding when the
  diff changes user-visible behaviour and the feature map has no matching
  diff.
- **R7.** A script `feature_map_check.py` (Python 3 standard library only,
  like `mermaid_check.py`) exits non-zero when: an index row points at a
  missing file; a feature file is missing a required section; a story after
  the adoption baseline has no `Features:` line or names a missing feature
  while not `ready`.
- **R8.** `elaborate-current-phase` shall read the feature map alongside the
  built code when deriving the next phase's stories.

### Proof (new kernel skill `prove`)

- **R9.** The skill defines a proof record in `PROOF-FORMAT.md`: a `## Proof`
  section in the story file, headed with the commit sha, with one row per
  acceptance line: check performed, expected, observed, artifact path. When
  stories live in a tracker, the record is a file at
  `docs/planning/<slug>/proof/NN-MM.md`.
- **R10.** Observed values come from saved command or tool output under
  `docs/planning/<slug>/proof/NN-MM/`, never typed from memory. A row that was
  not performed reads `not run: <reason>` and is valid.
- **R11.** The profile gains a `## Proof` section stating, per kind of change
  (UI, API, CLI, job, library), what counts as evidence. `repo-setup` writes
  defaults and asks once. Screenshots are supporting artifacts; a row needs an
  asserted value.
- **R12.** `tdd`'s "Perform the Demo" step shall produce the proof record by
  following the feature file's "How to see it" and the story's Verification.
  If observed differs from expected while tests pass, `tdd` writes the missing
  test first, then fixes, then re-records.
- **R13.** A script `proof_check.py` exits non-zero when: an acceptance line
  has no row; an artifact file is missing; expected and observed differ; or
  the recorded sha is not an ancestor-equal of HEAD for the files the story
  touched. It skips stories before the adoption baseline.
- **R14.** The `pr` skill shall build the `Testing` section from the proof
  record, keeping `not run` rows, and state what the checks would not catch.
- **R15.** `review-change`'s Spec axis shall re-perform the checks itself. It
  may read the proof record to learn what was claimed, and reports a finding
  when its own observation disagrees.
- **R16.** `pair-ship` shall run both check scripts before review and treat a
  failure like a failed check.

- **R16a.** `code-along` is a builder too, with the person at the keyboard.
  The lesson names the story's features and links their files. The debrief
  writes the proof record for the code the person wrote, not for the
  reference solution: the agent performs each check it can and records the
  output, and a row the person performed reads `performed by <name>` with
  what they reported. The debrief updates the feature file before the story
  is marked done. The reference solution keeps its own checks in `VERIFY.md`
  and gets no proof record, because it is never merged.

### Red proof and smells

- **R17.** `diagnose` and `tdd/TESTS.md` shall require that a regression test,
  or any check created from a correction, is run once against the code
  without the fix, and the failing output is journaled as a `Red proof` entry,
  before the fix is restored.
- **R18.** `review-change`'s smell baseline gains two entries: a test that
  asserts on its own mock or mirrors the implementation, and a comment that
  explains away a shortcut.
- **R19.** The "repeated finding becomes a rule" behaviour in `pair-ship`
  moves into `review-change` so every mode gets it. Order of preference: lint
  rule or test, then a hook, then `REVIEW.md`, then `CLAUDE.md`. A new rule
  needs red proof (R17).

### Setup and optional host glue

- **R20.** `repo-setup` shall add `Docs / Features`, the `## Proof` section,
  and a `Proof since: <story id>` baseline to the profile, and update
  `PROFILE-FORMAT.md`. It is safe to re-run.
- **R21.** On Claude Code only, `repo-setup` shall offer to write a
  project-level `.claude/skills/verify/SKILL.md` that runs the profile's Full
  check and both check scripts. It never installs one globally.
- **R22.** The profile gains an optional `## Doors` list of one-way actions
  (deploy, production migration, send, delete, publish). `repo-setup` offers
  matching deny rules or hooks where the host supports them. Skills already
  ask for a yes before these; this adds enforcement outside the model.

### Adoption in a repo at phase N

- **R23.** Given a repo with done stories and no feature map, when
  `/repo-setup` is re-run after the update, it shall set the baseline to the
  first story not yet `done`, and hand over to `feature-map` to backfill.
- **R24.** Backfill groups done stories into features, writes each file from
  the stories' Acceptance, Demo, Verification, and `As built` notes,
  describes current behaviour only (a later story overrides an earlier one),
  and marks every file `unverified`.
- **R25.** Backfilled entries are verified either all at once (perform each
  "How to see it" and stamp `verified <sha>`) or lazily, the first time a
  story touches the feature. The user picks. A demo that no longer works is
  handed to `diagnose`.
- **R26.** Story handling at adoption: `done` stories are untouched;
  an `in-progress` story gets its `Features:` line now and its proof at
  "Perform the Demo"; `ready` stories get the `Features:` line.
- **R27.** `repo-setup` offers retro proof only for stories touching paths
  under `## Always deep` in `REVIEW.md`.
- **R28.** Before a phase is closed, `elaborate-current-phase` runs every
  feature's "How to see it" next to the phase's definition-of-done script and
  reports what failed.
- **R29.** A v1 story (no `## Tasks`) and a pairing slice are both supported:
  the proof rows map to the slice's acceptance `Check` lines.

### Documentation

- **R30.** `README.md` gains a top-level section "Proving it works", linked
  from the nav row, covering: why (green tests are not proof), the feature
  map with a short example file, the proof table with a failing-then-fixed
  example, red proof, the two scripts, and what this does not catch.
- **R31.** `README.md` gains a subsection "Adopting in a project at phase N"
  with the ordered steps from R23 to R28, the story-state table from R26, and
  a Mermaid flow of the adoption path. A reader mid-phase 2 must be able to
  follow it without reading any skill file.
- **R32.** Update in the README: the "What's new" paragraph, the Quick start
  note that `/repo-setup` is re-run after upgrading, "Where things go"
  (`docs/features/`, `docs/planning/<feature>/proof/`), the full loop table
  step 6, the Reviewing a change section (R6, R15, R18, R19), and the Kernel
  skill reference rows for `feature-map` and `prove`.
- **R33.** `CHANGELOG.md` gets an entry under Unreleased.
  `.claude-plugin/plugin.json` lists the two new skills. `scripts/list-skills.sh`
  and `link-skills.sh` pick them up.
- **R34.** Write one ADR for the decisions that are hard to reverse: proof
  lives in the story file, evidence is pinned to a sha, and no kernel
  `verify` skill.

## Non-functional requirements

- **Portability:** scripts use Python 3 standard library only and run on
  macOS and Linux. No Node dependency.
- **Speed:** each check script finishes in under two seconds on a repo with
  200 stories.
- **Independence:** `scripts/check-skills.py` still passes. No skill depends
  on another repo.
- **Honesty:** no skill text may let an agent state a result it did not run.
  `not run` is always available.
- **Style:** follow the repo's conventions. No em dashes. Mermaid diagrams
  validated per `visualize`. Skill descriptions say when to use the skill.
- **Size:** each new `SKILL.md` stays under 200 lines; detail goes in the
  format files.

## Failure modes

| Failure | Required behaviour |
|---|---|
| No `Run the app` command in the profile | Proof rows read `not run: no run command`; the skill says `/repo-setup` would record one |
| Demo needs a human (phone, sign-in) | Row reads `not run: needs <what>`, with the exact step and expected result for the person |
| Story has no acceptance lines | `proof_check.py` fails and names the story |
| Feature map and code disagree | The code is ground truth; update the map and journal a `Decision` |
| Proof sha is stale after a review fix | `proof_check.py` fails; re-perform only the rows whose files changed |
| Backfill cannot tell which story is current | Mark the entry `unverified: conflicting stories <ids>` and ask |

## Acceptance criteria

- [ ] A1. In a scratch repo with one story, `tdd` ends with a `## Proof`
  table whose rows match the acceptance lines, and both scripts exit 0.
- [ ] A2. Editing a touched file after proof makes `proof_check.py` exit
  non-zero with a message naming the stale sha.
- [ ] A3. A story with expected and observed differing fails `proof_check.py`.
- [ ] A4. In a scratch repo with phase 1 done and a phase 2 story in progress,
  re-running `/repo-setup` writes the baseline, backfills an unverified map,
  leaves done stories unchanged, and both scripts exit 0.
- [ ] A5. `review-change` on a diff that changes a visible label with no map
  diff reports a Decisions finding.
- [ ] A6. `diagnose` output for a fixed bug contains a `Red proof` journal
  entry with real failing output.
- [ ] A7. The README sections in R30 to R32 exist, their Mermaid diagrams
  validate, and every command shown runs as written.
- [ ] A8. `python3 scripts/check-skills.py` passes.
- [ ] A9. Each check script has its own tests covering every exit condition
  in R7 and R13, and each test was seen failing first.

## Open questions for design

1. Should the proof table live in the story file (default here) or always in a
   sidecar file, to keep stories short?
2. How does `proof_check.py` learn which files a story touched: the journal's
   commits, or a `Files:` line written by `tdd`?
3. Should `feature_map_check.py` optionally compare the map against a route
   or command list the profile names, to catch unmapped features?

## How to build this

Use this repo's own full loop: `/solution-design` on this file, then
`/vertical-slice-phasing`. Suggested slices: (1) `feature-map` skill, format,
script, and story `Features:` line; (2) `prove` skill, format, script, `tdd`
and `pr` wiring; (3) `review-change`, `diagnose`, and `TESTS.md` changes;
(4) `repo-setup` adoption path and host glue; (5) README, changelog, ADR.
Resolve the open questions in the design step and ask me before deciding 1
and 2.
