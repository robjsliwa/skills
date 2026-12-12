# Verification (feature map and proof): Phased Implementation Design

**Status:** all four phases built on 2026-12-07; phase 1 from its stories (GitHub issues #20 to #23), phases 2 to 4 straight from the design (no stories were written for them)
**Date:** 2026-12-07
**Scope:** The build order for [design.md](design.md). The architecture is
fixed input. This document decides only the order the pieces are built in.

The core thesis is that a markdown proof table, stamped with content hashes by
a script, is strict enough for that script to catch missing, mismatched, and
stale evidence (G1, G3). Phase 1 proves it on a walking skeleton: one story
built by `tdd`, recorded through `prove`, checked by `proof_check.py`, and
reported by `pr`. Later phases add the feature map, the reviewer's side, and
the adoption path, on top of a proof record that already works.

## Decisions at a glance

1. **Phase 1, proof skeleton:** `prove`, `proof_check.py` with `stamp`, story
   `Base:` and `Proof:` lines, the profile's `## Proof` section, and the
   `tdd` and `pr` wiring.
2. **Phase 2, feature map:** `feature-map`, `feature_map_check.py`, the
   `Features:` line, and every builder reading and updating the map,
   `code-along` and `pair-ship` included.
3. **Phase 3, reviewer and red proof:** `review-change` re-performs checks
   and flags missing map diffs, adds two smells and the repeated-finding rule.
   `diagnose` and `TESTS.md` require red proof.
4. **Phase 4, adoption and host glue:** `repo-setup` adoption at phase N,
   backfill, vendored checks, the project `verify` skill, and `## Doors`.
5. Docs are woven in, not phased: each phase writes its README part, its
   CHANGELOG line, and its `plugin.json` entry. The user chose this over the
   draft's docs phase.
6. Prove comes before the feature map, against the draft's order, because
   proof carries the riskiest claim and does not need the map. The user chose
   this on 2026-12-07.

## Story map

```mermaid
journey
  title Getting a change proven, by phase
  section Phase 1 proof skeleton
    Builder performs the Demo and records rows: 5: Builder agent
    Script stamps files and checks the record: 5: CI
    PR Testing shows expected, observed, not run: 5: Approver
  section Phase 2 feature map
    Vague request matched to a feature file: 4: Builder agent
    Story names its features, builder updates them: 4: Builder agent
    Person in code-along sees their build proven: 4: Learner
  section Phase 3 reviewer and red proof
    Reviewer re-performs checks and disagrees: 4: Reviewer agent
    Regression test shown failing first: 4: Builder agent
  section Phase 4 adoption
    Repo mid phase 2 re-runs repo-setup: 3: Adopter
    Backfilled map, baseline, checks pass: 3: Adopter
```

At the end of phase 1 a story can be proven and the PR shows it. Phase 2 adds
knowing which feature a request means. Phase 3 means the reviewer no longer
trusts the builder's word. Phase 4 lets a repo already in flight switch it
all on.

## How to read this plan

Each phase ends with something a person can run and see. Phase 1 is the
skeleton: one real story goes from ready to a PR whose Testing section is
built from a checked record. Feature files are not needed for this. `tdd`
follows the story's Demo and Verification when the story names no feature,
which is also how it will treat every story until phase 2 lands.

The skeleton carries the seams later phases need. The profile parser and
baseline logic exist in phase 1, with `Since: all` as the only value a new
repo writes, so the per-slug baseline in phase 4 is a new value, not new
code. The `FAIL <id>:` output and exit codes are fixed in phase 1, so phase
2's script and phase 4's CI glue match them without changing them.

The feature map comes second because review's map rule (R6) and the
adoption backfill (R24) both need it. Review comes third because it checks
what phases 1 and 2 produce. Adoption comes last because it is the most
coupled to everything else and has no dependents.

## Phase-wide foundations

- Script contract: exit 0 pass, 1 a check failed, 2 cannot run;
  `FAIL <id>: <reason>` lines; a summary line. Fixed in phase 1.
- Profile `## Proof` with `Since:` and `Exempt:`; a missing `Since:` means not
  adopted (notice, exit 0). Fixed in phase 1.
- The story and slice parser (header lines, acceptance lines, v1 stories,
  slices). Fixed in phase 1, copied into phase 2's script with a parity test.
- Every phase: `check-skills.py` passes, tests green with each test seen
  failing first, Mermaid validated, no em dashes, README and CHANGELOG
  updated for what the phase shipped.

## Phase 1: Proof skeleton

**Status:** done

Delivers: a story built with `tdd` ends with a sidecar proof record whose
rows match its acceptance lines. `proof_check.py` passes it, fails it when a
touched file changes or a value disagrees, and `pr` writes Testing from it.

Why first: it carries the core thesis, and nothing else in the plan is worth
building if the record cannot be checked mechanically.

Scope:

- `skills/kernel/prove/`: `SKILL.md`, `PROOF-FORMAT.md`,
  `scripts/proof_check.py` (`check` and `stamp`).
- `tests/test_proof_check.py` covering every R13 exit condition, slices, v1
  stories, tracker mode, and the 200-story timing.
- `story` `FORMAT.md`: `**Base:**` and `**Proof:**` lines. `pairing`
  `MEMORY-BANK.md`: `proof:` front matter key.
- `repo-setup` `PROFILE-FORMAT.md` and `SKILL.md`: the `## Proof` section,
  evidence defaults per kind of change, `Since: all` for a new repo, one
  question.
- `tdd`: write `Base:` at in-progress, "Perform the Demo" through `prove`,
  the observed-differs-while-green loop (R12).
- `pr`: Testing from the record, `not run` rows kept, Would not catch.
- README: the "Proving it works" section with the proof table, the
  failing-then-fixed example, the script, and what it does not catch; Kernel
  reference row for `prove`. CHANGELOG, `plugin.json`.

Checkpoint: A1 (proof half), A2, A3, A8, A9 for `proof_check.py`.

## Phase 2: Feature map

**Status:** done

Delivers: a vague request ("the discount box is broken") is matched to a
feature file before code is touched. Stories name their features, builders
keep the files current, and `feature_map_check.py` fails a broken map.
`code-along` and `pair-ship` join in.

Why here: the map is what review (phase 3) and backfill (phase 4) read, and
it needs the parser and script contract from phase 1.

Scope:

- `skills/kernel/feature-map/`: `SKILL.md`, `FORMAT.md`,
  `scripts/feature_map_check.py`; `tests/test_feature_map_check.py` and the
  baseline parity test.
- `story` `FORMAT.md`: `**Features:**`. `to-story`, `light`, `pair-slice`
  fill it.
- R3 lookup paragraph in `start`, `light`, `diagnose`, `tdd`.
- R5 map update in `tdd` and `pairing` (slice end).
- `elaborate-current-phase`: read the map (R8), run every "How to see it" at
  phase close (R28).
- `code-along`: lesson names features; debrief writes the proof record for
  the person's code and updates the feature file (R16a).
- `pair-ship`: both scripts in preflight (R16).
- `repo-setup`: `Docs / Features`, `Inventory: off`.
- README: feature map example in "Proving it works", Kernel row for
  `feature-map`, "Where things go". CHANGELOG, `plugin.json`.

Checkpoint: A1 complete (both scripts exit 0), A9 for `feature_map_check.py`.

## Phase 3: Reviewer and red proof

**Status:** done

Delivers: `review-change` re-performs the claimed checks and reports where
it sees something else. It flags a user-visible change with no map diff. A
regression test only counts once it has been seen failing.

Why here: it reviews the artifacts phases 1 and 2 produce, and it is
independent of adoption.

Scope:

- `review-change`: Spec re-performs (R15), Decisions map rule (R6), smells 10
  and 11 (R18), repeated finding becomes a rule with red proof (R19);
  `pair-ship` points to it.
- `diagnose` step 6, `tdd/TESTS.md`, the `Red proof` journal kind in `tdd`
  and `MEMORY-BANK.md` (R17).
- README: red proof in "Proving it works", the Reviewing a change updates.
  CHANGELOG.

Checkpoint: A5, A6.

## Phase 4: Adoption and host glue

**Status:** done

Delivers: a repo with phase 1 done and a phase 2 story in progress re-runs
`/repo-setup` and comes out with a baseline, a backfilled unverified map,
vendored checks that pass, done stories untouched, and optional Claude Code
glue.

Why last: it depends on every earlier phase and nothing depends on it.

Scope:

- `repo-setup`: `ADOPTION.md` (R23, R26, R27), per-slug `Since:` and
  `Exempt:`, copying the scripts to `docs/agents/checks/`, the project
  `verify` skill offer (`assets/verify-skill.md`, R21), `## Doors` and host
  deny rules (R22).
- `feature-map` `BACKFILL.md` (R24, R25).
- README: "Adopting in a project at phase N" with the steps, the state
  table, and the Mermaid flow (R31); What's new, Quick start, full loop step
  6 (R32). CHANGELOG.

Checkpoint: A4, A7.

## Definition of done

```bash
git clone <this repo> && cd skills
python3 scripts/check-skills.py                                    # phase 1: exit 0
python3 -m unittest discover -s tests                               # phase 1, 2: all green
python3 skills/kernel/prove/scripts/proof_check.py --root <scratch> # phase 1: proven story passes, edited file fails naming sha
python3 skills/kernel/feature-map/scripts/feature_map_check.py --root <scratch>  # phase 2: exit 0
# phase 2: in the scratch repo, "the discount box is broken" -> tdd names discount-box first
# phase 3: review-change on a label-only diff -> a Decisions finding
# phase 3: diagnose on the seeded bug -> journal has Red proof with real output
# phase 4: scratch repo mid phase 2, /repo-setup -> Since written, map backfilled, both checks exit 0
python3 skills/kernel/visualize/scripts/mermaid_check.py README.md # phase 4: all pass
```

## Traceability

| Requirement | Phase | Stories |
|---|---|---|
| R1 | 2 | |
| R2 | 2 | |
| R3 | 2 | |
| R4 | 2 | |
| R5 | 2 | |
| R6 | 3 | |
| R7 | 2 | |
| R8 | 2 | |
| R9 | 1 | |
| R10 | 1 | |
| R11 | 1 | |
| R12 | 1 | |
| R13 | 1 | |
| R14 | 1 | |
| R15 | 3 | |
| R16 | 2 | |
| R16a | 2 | |
| R17 | 3 | |
| R18 | 3 | |
| R19 | 3 | |
| R20 | 1 (Proof, Since: all), 2 (Docs / Features), 4 (adoption values) | |
| R21 | 4 | |
| R22 | 4 | |
| R23 | 4 | |
| R24 | 4 | |
| R25 | 4 | |
| R26 | 4 | |
| R27 | 4 | |
| R28 | 2 | |
| R29 | 1 | |
| R30 | 1 to 3 (complete at 3) | |
| R31 | 4 | |
| R32 | 1 to 4 (complete at 4) | |
| R33 | 1, 2 | |
| R34 | done in design (ADR 0006) | |

## Cross-cutting concerns

The script contract and the honesty rule (`not run` is always allowed) are
fixed in phase 1 and every later skill edit follows them. Docs are woven:
the README section grows each phase, so a skill never ships undocumented.

## Designed seams (chosen now, built later)

- Profile `Since:` takes a per-slug list from phase 1; phase 4 only writes new
  values.
- `stamp --acceptance-from` (phase 1) lets tracker stories be proven the same
  way.
- Script output prefix and exit codes (phase 1) are what CI and hooks in
  phase 4 rely on.
- `Docs / Inventory:` (phase 2, reserved) is for open question 3.

## Out of scope

Everything the design defers: the route inventory comparison, `matches:`
rows, retro proof outside `## Always deep`, and `## Doors` enforcement on
hosts other than Claude Code.

## Open questions and notes

The draft had five phases. Mapping: draft 2 is phase 1; draft 1 is phase 2;
draft 3 is phase 3; draft 4 is phase 4; draft 5 is woven through all four,
with the ADR already written in the design step.
