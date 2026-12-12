# Verification (feature map and proof): Design

**Status:** Agreed
**Date:** 2026-12-07
**Requirements:** [requirements.md](requirements.md)
**ADRs:** [0006 Proof beside the story, pinned by content](../../adr/0006-proof-beside-the-story.md)

The through-line is that **the agent's claims become files a script can check
without trusting the agent**. A proof row's observed value must appear
verbatim in a saved artifact. The files a story touched are stamped with
their content hashes by a script, not listed from memory. A feature file's
required parts are checked by structure. The agent still decides what to
check and how. Whether the claim on disk matches the artifact and the code
is decided by `proof_check.py` and `feature_map_check.py`, Python 3 standard
library only.

The riskiest claim is that a plain markdown table is strict enough to parse
and loose enough for people to read and write. The parser rules below keep it
to one table shape with escaped pipes. Every exit condition has a fixture test.

## Decisions at a glance

1. Two new kernel skills: `feature-map` (format, backfill, check script) and
   `prove` (proof format, stamp and check script). No skill named `verify`.
   (R1, R9, R34)
2. **Proof always lives in a sidecar file** beside the story, never inside
   it: `docs/planning/<slug>/proof/NN-MM.md`, artifacts in `proof/NN-MM/`.
   A pairing slice uses `docs/pairing/proof/NNNN.md`. The story gets one
   header line, `**Proof:**`. Local and tracker stories share one format.
   This resolves open question 1 and changes R9's default. The user decided
   it on 2026-12-07. (R9, R10, R34)
3. **`proof_check.py stamp` writes the evidence header**: the HEAD sha
   (`+dirty` when the tree has changes), the story's base, a hash of its
   acceptance lines, and every file changed since the base with its git blob
   hash. The check compares those hashes with the working tree. This resolves
   open question 2; the user decided it on 2026-12-07. It works on
   uncommitted code and survives a rebase. (R13, G3)
4. An observed value passes only when it appears in its artifact file and
   equals the expected value after whitespace is normalised. This is how
   R10's "never typed from memory" becomes mechanical. (R10, R13)
5. Staleness is checked only for **open** stories: those whose proof file
   differs from the default branch, or whose status is `in-progress`. A
   merged story's proof stays a historical record. Current truth about a
   feature lives in its feature file's status line. (R13)
6. The adoption baseline is `## Proof / Since:` in the profile, written per
   planning slug (`shop/02-04, pairing/0007`), with `Exempt:` for done
   stories that sort after it. A profile without `Since:` means "not
   adopted": both scripts print a notice and exit 0. (R20, R23)
7. `repo-setup` copies both scripts into the repo at `docs/agents/checks/` so
   CI, a pre-commit hook, and the optional project `verify` skill can run them
   without the skills installed. The profile records the command. (R16, R21)
8. The feature index gets an **Also called** column. It holds the words
   users actually use ("coupon," "promo code"), so a vague reference can be
   matched against the index. (R3, G2)
9. "Repeated finding becomes a rule" moves into `review-change`. It proposes a
   home in this order: lint rule or test, hook, `REVIEW.md`, `CLAUDE.md`. The
   new rule needs a red proof. (R19, R17)
10. Open question 3 (compare the map with a route list) is **deferred** behind
    a reserved profile key, `Docs / Inventory:`. Matching a free-text
    `## Where` against a framework's route dump would give false failures
    until feature files carry a structured surface list. (R7)

## Architecture overview

```mermaid
flowchart LR
  person(["Person<br/>approves stories and PRs"]):::person
  ci(["CI or pre-commit"]):::person
  subgraph skills["Agent skills"]
    builders["Builders<br/>tdd, pairing, light, code-along"]:::container
    reviewers["Reviewers<br/>review-change, pr, pair-ship"]:::container
    fmap["feature-map<br/>format, backfill"]:::container
    prove["prove<br/>proof format, how to record"]:::container
    setup["repo-setup<br/>profile, adoption, host glue"]:::container
  end
  subgraph repo["The user's repo"]
    features[("docs/features/<br/>index + one file per feature")]:::db
    stories[("docs/planning/slug/<br/>stories/, proof/")]:::db
    checks["docs/agents/checks/<br/>feature_map_check.py<br/>proof_check.py"]:::component
    profile[("docs/agents/profile.md<br/>Proof, Doors, Since")]:::db
  end
  person -->|"asks, approves"| builders
  builders -->|"follow"| fmap & prove
  builders -->|"write"| features & stories
  reviewers -->|"re-perform, read"| stories & features
  setup -->|"writes, copies"| profile & checks
  checks -->|"read"| features & stories & profile
  ci -->|"runs, by exit code"| checks
  classDef person fill:#08427b,stroke:#052e56,color:#fff
  classDef container fill:#438dd5,stroke:#2e6295,color:#fff
  classDef component fill:#85bbf0,stroke:#5d82a8,color:#000
  classDef db fill:#438dd5,stroke:#2e6295,color:#fff
```

Skills hold judgement and formats. The repo holds the record. The two
scripts are the only things that rule on whether the record holds up, and
they run the same way in an agent session as in CI.

## Ports

This repo ships skills, so its "ports" are the file formats skills and
scripts agree on. Each one is defined once, in the skill that owns it, and
every other skill refers to it by name.

- **Feature file** (`feature-map`'s `FORMAT.md`): one product feature from the
  user's side. Serves R1, R2, R3.
- **Feature index** (`FORMAT.md`): `docs/features/README.md`, the lookup
  table for R3.
- **Story header lines** (`story`'s `FORMAT.md`): `**Features:**`,
  `**Base:**`, `**Proof:**`. Serves R4, R9, R13.
- **Proof record** (`prove`'s `PROOF-FORMAT.md`): the sidecar file. Serves
  R9, R10, R13, R14, R15.
- **Profile sections** (`repo-setup`'s `PROFILE-FORMAT.md`): `Docs /
  Features`, `## Proof`, `## Doors`. Serves R11, R20, R22.
- **Journal entry kind** `Red proof` (`tdd`'s journal and `pairing`'s
  `MEMORY-BANK.md`). Serves R17, R19.
- **Script CLI and exit codes**: 0 pass, 1 a check failed, 2 cannot run (not a
  git repo, bad arguments). Every failure line starts with `FAIL <id>:`. This
  is the contract CI depends on. Serves R7, R13, R16.

### Feature file

```markdown
# Discount box

**Status:** verified 9c41e07
**Stories:** 01-02, 02-05

## Where
Route `/cart`, the field labelled "Discount code" under the order total,
and the "Apply" button beside it.

## Code
- `web/templates/cart.html` (the field and its error text)
- `src/shop/discount.py` (`apply_code`)

## Setup
`make seed` creates the cart `demo` with one item at 100.00 and the code
`SAVE10`.

## What the user sees
- A valid code: the total drops to 90.00 and "SAVE10 applied" shows under it.
- An unknown code: "That code isn't valid" in red; the total is unchanged.
- An expired code: "SAVE10 expired on 1 Dec"; the total is unchanged.

## How to see it
1. Run `make run`, then `make seed`.
2. Open `http://localhost:8080/cart/demo`.
3. Type `SAVE10` in "Discount code" and press "Apply".
4. Expect: the total reads `90.00`.
```

Required: an H1, a `**Status:**` line matching `verified <7+ hex>` or
`unverified: <reason>`, and the five `##` sections in this order. The check
fails a missing section, an empty `How to see it`, or one with no numbered
step. `**Stories:**` is optional and informative.

### Feature index

```markdown
# Features

| Feature | Where | Also called |
|---|---|---|
| [Discount box](discount-box.md) | `/cart`, "Discount code" | coupon, promo code, voucher |
```

Every row links to an existing file. Every `*.md` in the folder other than
`README.md` has a row. Status is not repeated here, so the index cannot
drift from the files.

### Story header lines

```markdown
**Status:** in-progress
**Phase:** 1, checkout
**Blocked by:** none
**Serves:** R3
**Features:** discount-box, order-total
**Base:** 4b20aa1
**Proof:** ../proof/01-02.md
```

`Features` is written with the story (`to-story`, `light`, `pair-slice`) and
may be `none (<reason>)` for a story with nothing to see, such as a spike.
`Base` is written by `tdd` (or a code-along lesson) when the story goes
`in-progress`: the output of `git rev-parse --short HEAD`. `Proof` is written
by `prove` when the record is first stamped. A pairing slice already has
`base:` in its front matter and gains `features:` and `proof:` keys there.

### Proof record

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
| A2 | `curl ... ?code=NOPE` | `That code isn't valid` | `That code isn't valid` | [a2-unknown.txt](01-02/a2-unknown.txt) |
| A3 | Apply on a phone in Safari | `90.00` | not run: needs a phone. Step: open /cart/demo on the phone, apply SAVE10, expect 90.00 | - |

## Would not catch

Codes applied in the admin panel; currency other than USD.
```

`stamp` writes everything above `## Checks`. The agent writes the rows. The
check enforces these rules:

- One row per acceptance line, keyed `A1..An` in the order the lines appear.
  A line that already starts `A<n>.` (a slice) keeps its number.
- `Observed` is one of: a value; `not run: <reason>`; or
  `performed by <name>: <what they reported>`.
- A value row needs an artifact link to an existing file under `proof/NN-MM/`.
  The observed value must occur in that file, after whitespace is collapsed
  on both sides. It must also equal `Expected`, after surrounding backticks
  are stripped and whitespace is collapsed.
- A `performed by` row may have `-` as its artifact. The text after the colon
  must equal `Expected` by the same rule.
- A `not run` row is valid. The check counts these rows and prints the count.
- Pipes inside a cell are written `\|`.

### Profile additions

```markdown
## Docs
...
Features: docs/features
Inventory: off          # reserved (open question 3); not read yet

## Proof
Since: shop/02-04, pairing/0007   # adoption baseline; "all" in a new repo
Exempt: shop/02-06                 # done stories at or after the baseline
Check: python3 docs/agents/checks/feature_map_check.py && python3 docs/agents/checks/proof_check.py
UI: a value read from the rendered page (text, an element's state) via the run command; screenshots support it
API: the status line and the asserted field, from curl or the repo's client
CLI: the command and the asserted line of its output
Job: the job's log line or the row it wrote, read back after it runs
Library: a REPL or example script line printing the asserted value

## Doors
deploy: make deploy
migrate-prod: ./scripts/migrate --env prod
```

## Deterministic and probabilistic split

| Work | Kind | Where | Why there |
|---|---|---|---|
| Index rows resolve to files, files have sections and a valid status | deterministic | `feature_map_check.py` | structure, no judgement |
| Covered stories carry `Features:`, named features exist | deterministic | `feature_map_check.py` | string matching against files |
| Which stories are covered (baseline, exempt) | deterministic | both scripts | ordering of `NN-MM` ids per slug |
| Acceptance lines and their hash | deterministic | `proof_check.py stamp` and check | parsed from the story; the agent never counts them |
| Files touched and their content hashes | deterministic | `proof_check.py stamp` | `git diff --name-only <base>`, untracked files, `git hash-object`; answers G3 |
| Observed appears in artifact, equals expected | deterministic | `proof_check.py` | string comparison; enforces R10 |
| Proof is stale for an open story | deterministic | `proof_check.py` | hash comparison with the working tree |
| Map has no diff while the change shows something new | deterministic half | `review-change` Decisions: `git diff --name-only` under `Docs / Features` | the empty-diff half is a fact |
| The diff changes what a user sees | probabilistic | `review-change` Decisions | needs reading templates, strings, routes |
| Matching "the discount box" to a feature | probabilistic | builders, `start`, `diagnose` | natural language; the Also-called column narrows it, and no match means ask |
| Choosing the check and the asserted value for a row | probabilistic | `prove`, driven by the profile's `## Proof` | what is worth observing is judgement |
| Which rows to re-perform after staleness | probabilistic | `prove` | the script names changed files; mapping files to rows needs reading the checks |
| Grouping done stories into features at backfill | probabilistic | `feature-map` backfill | product sense; conflicts are marked and asked, never guessed |
| Writing "Would not catch" | probabilistic | `prove`, `pr` | an honest gap list needs judgement |

The rule is that the agent proposes and the scripts dispose. Wherever a script
could rule (counting rows, finding files, comparing hashes), it does. The
agent never states those facts itself. The one judgement left on an
enforcement path is "this diff is user-visible" in review, and a person sees
that finding before anything happens.

## Domain model

```mermaid
erDiagram
  FEATURE ||--o{ STORY : "named in Features"
  STORY ||--o| PROOF_RECORD : "has, once stamped"
  STORY ||--|{ ACCEPTANCE_LINE : "lists"
  PROOF_RECORD ||--|{ CHECK_ROW : "one per line"
  ACCEPTANCE_LINE ||--|| CHECK_ROW : "proved by"
  PROOF_RECORD ||--|{ STAMPED_FILE : "pins"
  CHECK_ROW ||--o| ARTIFACT : "observed in"
  BASELINE ||--o{ STORY : "covers or exempts"
```

A story names features and owns at most one proof record. The record pins the
files by content and proves each acceptance line with one row, backed by an
artifact unless it was not run or a person performed it.

## Data and persistence

Everything is markdown and plain files in the user's repo, committed with the
change. There is nothing to migrate: the new lines are additive and old
stories parse as they are.

```text
docs/
  agents/
    profile.md                 + Docs/Features, ## Proof, ## Doors
    checks/                    copies of the two scripts (repo-setup)
  features/
    README.md                  the index
    discount-box.md            one file per feature
  planning/<slug>/
    stories/01-02-*.md         + Features:, Base:, Proof:
    proof/
      01-02.md                 the record
      01-02/                   saved outputs: a1-total.txt, a2-unknown.txt, screenshots
  pairing/
    slices/0007-*.md           + features:, proof: in front matter
    proof/0007.md, 0007/
```

Artifacts are text where possible. A screenshot is allowed as a second
artifact on a row, linked in the Check cell, but never as the asserted one
(R11).

## Control flow

### A story from ready to PR

```mermaid
sequenceDiagram
  participant B as tdd
  participant F as Feature file
  participant P as prove
  participant S as proof_check.py
  participant R as review-change
  participant PR as pr
  B->>F: read index, name the feature (R3)
  B->>B: Status in-progress, write Base
  B->>B: tasks, red-green-refactor
  B->>F: update Where, sees, How to see it (R5)
  B->>P: Perform the Demo
  P->>S: stamp (files, hashes, acceptance hash)
  P->>P: run each check, save output, write rows
  P->>S: check
  S-->>P: FAIL A2 expected 90.00, observed 100.00
  P->>B: write the missing test, fix (R12)
  B->>P: re-record A2, stamp again
  P->>S: check
  S-->>P: ok, 0 not run
  B->>B: Status done
  R->>R: re-perform checks, compare (R15)
  PR->>PR: Testing from proof rows (R14)
```

The script is called twice on purpose. Stamping first lets the check catch
staleness inside the same session, when a fix made for one row touches a file
an earlier row depended on.

### The proof check

1. Read the profile: planning and pairing roots, `Since`, `Exempt`. No
   `Since` means not adopted: print a notice and exit 0.
2. Find the stories (`<planning>/*/stories/*.md`) and slices
   (`<pairing>/slices/*.md`). Parse each header once.
3. Keep the covered ones: slug and id at or after the baseline for that slug,
   or a slug with no baseline entry, and not exempt.
4. A covered story that is `done` must have a proof file. Any covered story
   with a proof file gets these structural checks: acceptance lines exist,
   the acceptance hash matches, rows cover `A1..An`, artifacts exist,
   observed is found in the artifact, and observed equals expected.
5. If the story is open, compare every stamped blob with
   `git hash-object` of the working tree file, in one batched call. A deleted
   file has the blob `-`. Report each mismatch as stale, naming the sha.
6. Proof files with no story file (the tracker case) get steps 4 and 5
   against the acceptance lines `stamp` saved in `proof/NN-MM/acceptance.md`.
7. Print one `FAIL <id>: <reason>` per problem and a summary line. Exit 1 on
   any FAIL.

### stamp

`proof_check.py stamp <story-or-slice> [--base <sha>] [--acceptance-from <file>]`

1. Base: the `--base` flag, else the story's `Base:`, else
   `git merge-base HEAD <default>`.
2. Files: `git diff --name-only <base>` plus
   `git ls-files --others --exclude-standard`, minus anything under the
   planning, pairing, and features docs roots. Changing the record must not
   make the record stale.
3. Hash them with one `git hash-object` call.
4. Acceptance: from the story (or `--acceptance-from`, a saved tracker issue
   body), with its line count and a short sha1 of the normalised lines.
5. Rewrite the header and `## Files`, keep `## Checks` and everything after
   it, and add the `**Proof:**` line to the story if missing.

## Adoption at phase N

```mermaid
flowchart TD
  up["Upgrade the skills"] --> rs["Re-run /repo-setup"]
  rs --> prof["Profile gains Docs/Features,<br/>## Proof, optional ## Doors"]
  prof --> base["Since = first story not done, per slug<br/>Exempt = done stories after it"]
  base --> copy["Copy check scripts to<br/>docs/agents/checks/"]
  copy --> bf["feature-map backfill:<br/>group done stories into features"]
  bf --> unv["Every file: unverified"]
  unv --> pick{"Verify now or lazily?"}
  pick -->|"now"| run["Perform each How to see it,<br/>stamp verified sha"]
  pick -->|"lazily"| lazy["Verify on the first story<br/>that touches the feature"]
  run --> broken{"Demo still works?"}
  broken -->|"no"| diag["diagnose"]
  broken -->|"yes"| open
  lazy --> open["In-progress and ready stories<br/>get a Features line"]
  diag --> open
  open --> retro{"Done stories under<br/>Always deep?"}
  retro -->|"yes, offer"| rp["Retro proof for those only"]
  retro -->|"no"| go["Both checks exit 0; carry on"]
  rp --> go
```

Adoption writes the baseline before anything else, so the checks pass at
every step after it. Finished work is never checked against rules it was not
built under.

| Story state at adoption | What happens |
|---|---|
| `done` | untouched, before the baseline or listed in `Exempt` |
| `in-progress` (or `in-lesson`) | gets `Features:` now; `Base:` is the merge-base; proof at "Perform the Demo" |
| `ready` | gets `Features:` now |

## Concurrency and state

```mermaid
stateDiagram-v2
  [*] --> Missing
  Missing --> Stamped: stamp
  Stamped --> Recorded: rows written, check passes
  Recorded --> Stale: a stamped file changes
  Stale --> Stamped: re-perform changed rows, stamp
  Recorded --> Merged: PR merges
  Merged --> [*]
```

The proof record has a lifecycle and the check enforces it while the story is
open. After merge the record is history. A feature file's status goes the
other way: it is the living claim, restamped `verified <sha>` whenever a story
touches the feature or a phase closes (R28).

The scripts hold no state between runs. Two agents proving two stories on two
branches cannot conflict, because each owns its own sidecar file.

## Dependency policy

None. Both scripts use `argparse`, `hashlib`, `os`, `re`, `subprocess`, `sys`,
and `pathlib`, and shell out to `git`, which every user of these skills
already has. Tests use `unittest` and `tempfile`. Node is not needed. The
README's diagrams are validated with `mmdc` like every other diagram in the
repo, which is existing tooling.

The scripts parse the profile and stories with about forty lines of shared
helper code each. The helpers are **duplicated, not imported**: skills are
installed one at a time, so `prove` cannot rely on `feature-map` being
present. A parity test runs both helpers on the same fixtures so the copies
cannot drift.

## Testing strategy

Tests live in `tests/` at the repo root, so installed skills do not ship
them. They use `unittest` and build a throwaway git repo per test in a temp
dir from small fixture builders. Run with `python3 -m unittest discover -s
tests`. Each test is written and seen failing before the code it covers
(A9), and the red output is journaled as a `Red proof` entry in the story.

| Acceptance | Layer | Proven by |
|---|---|---|
| A1 | script + skill walk-through | fixture repo with one story and a passing record: both scripts exit 0; a scratch-repo run of `tdd` journaled in the story |
| A2 | script | `Check_StampedFileEdited_FailsNamingSha` |
| A3 | script | `Check_ObservedDiffersFromExpected_Fails` |
| A4 | skill walk-through + script | scratch repo with phase 1 done and 02-01 in progress, after the adoption steps: both scripts exit 0; story files byte-identical to before |
| A5 | skill walk-through | scratch diff that changes a label with no map diff, run through `review-change`; the report has a D finding |
| A6 | skill walk-through | `diagnose` on a seeded bug in the scratch repo; the journal has a `Red proof` entry with real output |
| A7 | repo check | `mermaid_check.py README.md`; each README command run as written |
| A8 | repo check | `python3 scripts/check-skills.py` |
| A9 | script | one test per exit condition below, each red first |

Exit conditions with a test of their own:

- `feature_map_check.py`: index row to a missing file; a feature file not in
  the index; each missing required section; a bad status line; a covered story
  with no `Features:`; a covered non-ready story naming a missing feature; a
  ready story naming a missing feature passes; a story before the baseline is
  ignored; no `Since:` exits 0 with a notice; a custom `Docs / Features` path
  is honoured.
- `proof_check.py`: a covered done story with no proof; no acceptance lines;
  an acceptance line with no row; acceptance edited after the stamp; a missing
  artifact; observed not in the artifact; observed differs from expected; a
  `not run` row passes; a `performed by` row passes; a stale file in an open
  story; a stale file in a merged story is ignored; exempt and pre-baseline
  stories are skipped; a v1 story; a slice; a tracker-mode proof with
  `acceptance.md`; `stamp` includes untracked files and excludes docs roots.
- Both: 200 generated stories finish in under two seconds; the baseline
  parity test.

The walk-throughs (A1, A4, A5, A6) cannot be unit tests because the thing
under test is a skill an agent follows. Each is done once in a scratch repo
under the scratchpad, and its output is saved as an artifact of the story
that ships it. The proof record for these stories follows the design it
ships.

## Designed seams

| Seam | Enables | Phase |
|---|---|---|
| `Docs / Inventory:` key (reserved, `off`) | open question 3: compare the map with a route or command list once feature files gain a structured `Surfaces:` line | later, unplanned |
| `Observed` grammar (`value`, `not run:`, `performed by`) | a `matches: /re/` form for values that vary (timestamps, ids) without loosening the default | later, on first need |
| Script exit code 2 and the `FAIL <id>:` prefix | CI annotations and a pre-commit hook that parse the output | phase 4 (host glue) |
| `stamp --acceptance-from` | tracker stories proven the same way as local ones | phase 2 |
| `## Doors` as `key: command` lines | hosts other than Claude Code adding enforcement from the same list | later |

## Trust boundaries and security

The scripts read files in the user's own repo and run only `git`, with fixed
argument lists and no shell. They never run commands named in the profile or
in proof rows. Paths in artifact links are resolved and must stay inside the
proof folder; a link that escapes with `..` is a FAIL, not a read. `## Doors`
turns into host deny rules only after the user says yes, and `repo-setup`
shows the exact rules before writing them.

The record can still be forged: an agent could write a fake artifact file.
The design does not try to prevent that. It makes forging a deliberate act
instead of a slip of memory, and `review-change`'s Spec axis re-performs the
checks itself without reading the observed values (R15). The README says
this plainly (R30).

## Observability

The scripts' output is the observable surface: one `FAIL <id>: <reason>`
line per problem, then
`checked N stories, M covered, K not run rows, F failures`. `not run` rows
always reach the PR's Testing section (R14), so a gap stays visible to the
person approving.

## Decisions that became ADRs

- [ADR 0006](../../adr/0006-proof-beside-the-story.md): proof lives in a
  sidecar file beside the story, evidence is pinned to a sha and to content
  hashes of the touched files, and there is no kernel skill named `verify`.

The vendored copies of the scripts (decision 7) and the Also-called column
(decision 8) are reversible and have no ADR.

## Where each requirement lands

| Req | Files |
|---|---|
| R1, R2, R24, R25 | `feature-map/SKILL.md`, `FORMAT.md`, `BACKFILL.md` |
| R3 | `start`, `light`, `diagnose`, `tdd` SKILL.md (one paragraph each) |
| R4 | `story/FORMAT.md`; `to-story`, `light`, `pair-slice`; `pairing/MEMORY-BANK.md` |
| R5 | `tdd` Finishing the story; `pairing` slice end; `pair-ship` preflight |
| R6, R15, R18, R19 | `review-change/SKILL.md`; `pair-ship` points to it |
| R7, R13 | `feature-map/scripts/feature_map_check.py`, `prove/scripts/proof_check.py`, `tests/` |
| R8, R28 | `elaborate-current-phase/SKILL.md` |
| R9, R10, R11 | `prove/SKILL.md`, `PROOF-FORMAT.md` |
| R12 | `tdd` Perform the Demo |
| R14 | `pr/SKILL.md`, `pr/assets/pr-template.md` |
| R16 | `pair-ship` Preflight |
| R16a | `code-along/LESSON-FORMAT.md`, `DEBRIEF.md` |
| R17 | `diagnose` step 6, `tdd/TESTS.md`, tdd journal kinds, `MEMORY-BANK.md` |
| R20 to R23, R26, R27 | `repo-setup/SKILL.md`, `PROFILE-FORMAT.md`, `ADOPTION.md`, `assets/verify-skill.md` |
| R29 | parser rules in both scripts; `PROOF-FORMAT.md` |
| R30 to R33 | `README.md`, `CHANGELOG.md`, `.claude-plugin/plugin.json` |
| R34 | ADR 0006 |

## As built (2026-12-07)

Changes made while building, each small enough not to reopen the design. The
first three came from checking the design against the practices in the
source talk (builders test only what they just built; corrections should
become checks).

1. **Neighbour rows.** `feature_map_check.py touching` lists the features
   whose `## Code` paths a change touched, from paths or a proof record's
   `## Files` table. `prove` performs their "How to see it" and records rows
   keyed `F1..`. The proof check holds any extra row to the same rules as an
   `A` row. (G1, R28 brought forward to the story)
2. **Corrections become checks in the builders too.** `tdd` and `pairing`
   offer a test or lint rule when the user corrects the same thing twice,
   with red proof, using the order of homes `review-change` owns. (R17, R19)
3. **Quick reviews still check the map.** At Quick depth `review-change` runs
   the one Decisions check for a user-visible change with no map diff. The
   first walk-through showed that a small label change, the likeliest case
   for R6, would otherwise skip Decisions entirely. (R6, A5)
4. **A record must be stamped.** `FAIL <id>: record not stamped` when a
   record has no `Commit` or `Acceptance` header, so a hand-written record
   cannot dodge staleness.
5. **Ids in output.** `FAIL <id>:` uses the bare id when it is unique in the
   repo and `<slug>/<id>` when two slugs share it. The summary adds
   `T tracker records` only when there are any.
6. **Tracker ids are free-form, and only acceptance lines are saved.** Any
   `proof/<id>.md` no story file claims is a tracker record, read against
   `proof/<id>/acceptance.md`. `stamp --acceptance-from` keeps the acceptance
   lines and nothing else, so a story kept in a tracker is not copied into
   the repo. An id that is not numeric is always covered by the baseline.
7. **Adoption writes a stub for a started story's new feature**, marked
   `unverified: being built by <id>`, because R7 fails a non-ready story that
   names a missing feature and A4 needs both checks at exit 0.
8. **`feature_map_check.py` never calls git** and runs outside a work tree.
   Only `proof_check.py` exits 2 for "not a git work tree".
9. **Open, in full.** A story is open when its status is `in-progress` or
   `in-lesson` (a slice: anything before `merged` or `dropped`), or when its
   record differs from the default branch. With a remote that branch is
   `origin/HEAD`; with none, local `main` or `master`. A record committed
   straight to a default branch with no remote is treated as merged. When no
   default branch can be found the check fails; it does not skip staleness.
10. **From the review of this change.** The check refuses a `Proof` link or a
    stamped path outside the repo, a blank or malformed blob, and a base that
    is not in the clone. For an open story it also fails on a file changed
    since the base that the stamp does not list, which closes both a deleted
    row and a file added after the proof. `performed by` rows are counted in
    a note line. Round 2 added: the saved acceptance file is held inside the
    repo too, paths under `.git` are refused, a record's base must match the
    story's `Base`, a proof link through a symlinked folder still counts as
    open, and file names are read unquoted so non-ASCII names are stamped.
    Round 3 added: changed files are read NUL-separated, so a name with a
    quote, tab, or pipe is stamped and watched; `.git` is refused in any
    letter case; `stamp` never writes through a symlink; two bases are equal
    only when git resolves both to one commit, never by prefix; and
    `stamp --base` writes the base back to the story so the two agree.
    After the review, reading those fixes again: a dangling symlink is
    refused like any other, a rename stamps the old name as well as the new,
    and if git ever answers a batch of refs with the wrong number of lines
    nothing resolves. `stamp` gives a story with no `Base` line the base it
    used, leaves a base that already names the same commit as written, and
    refuses `--base` on a slice whose `base:` names another commit, since the
    pairing skills own that field. A proof link or a tracker slug typed in
    another letter case is matched to the file's real spelling, so on a
    case-insensitive disk it finds its record and stays checked for
    staleness.
    Still open by design: a tracker story has no `Base` line of its own, so
    its record's base is taken on trust.

Known limits, not addressed: the profile that switches the checks on can be
edited in the same pull request the checks guard; several stories built on one branch share
touched files, so finishing a later one makes an earlier open record stale
until it is stamped again; and the map check does not verify that `Code`
paths exist.

## Out of scope (deferred)

- Open question 3, behind the reserved `Inventory:` key.
- Values that vary between runs (`matches:` rows).
- Retro proof for `done` stories outside `## Always deep` (a non-goal).
- Enforcement of `## Doors` on hosts other than Claude Code. The list is
  written for every host, and the rules are generated only where supported.
