---
name: tdd
description: >-
  Build one story test-first: work its tasks T1..Tn in order, each by
  red-green-refactor at the seams its TDD plan names, one behaviour at a time,
  tick each task when its tests and Verify pass, then run the story's
  Verification, perform the Demo for real, record what was observed as a proof
  record, and mark the story done. Use when the
  user says "build this story," "build story 01-02," "tdd this," "make it pass,"
  or when a mode hands over a ready story to build. Also works for a plain
  feature with no story: plan the behaviours first, then the same loop.
argument-hint: "A story file path or issue id. Nothing, to pick the next ready story."
---

# TDD

Build one story so that every line of production code exists because a failing
test asked for it, and the story ends with a person seeing the Demo work. The
story says what to build and in what order; this skill is the discipline for
building it. Green tests are not the finish line: the story is done when the
change it promised has been used the way a person would use it, and what was
seen is on record.

## Inputs

Read before writing any code:

- **The story.** Format in the `story` skill's `FORMAT.md`: Scenario, Demo,
  Picture, Acceptance, Tasks (each with Design, TDD plan, Verify), Verification.
  If no story was named, take the first `ready` story whose blockers are done.
- **`CLAUDE.md`** (or `AGENTS.md`): the agent contract, stack, and conventions.
- **`GLOSSARY.md`**: names in tests and code use its terms.
- **`docs/agents/profile.md`**: `Fast tests`, `Full check`, `Run the app`, the
  `## Proof` evidence rules, and the tracker. If missing, find the commands
  from the manifest, use them, and say once that `/repo-setup` would record
  them.
- **The feature map.** Open the file of every feature the story's
  `**Features:**` line names (the `feature-map` skill): where it lives, the
  code behind it, and how to see it working. If the work was described in the
  user's words rather than by a story ("the discount box is broken"), read the
  index and name the matching feature before touching code; if none matches,
  say so and ask. A feature the story names that has no file yet: create the
  file now from the story, marked `unverified: being built by <story id>`,
  because the map check fails a started story that names a missing feature.
  Step 2 of "Finishing the story" rewrites it from what was built.
- **The code at the seams** the tasks name. Read the real interfaces before
  writing a test against them.

Set the story's **Status** to `in-progress` (and move the tracker label per the
profile), and add `**Base:** <sha>` under the header lines, from
`git rev-parse --short HEAD`: the proof stamp uses it to find the files this
story changed. Status values: `ready` → `in-progress` → `done`.

## The loop

Work tasks in order, T1 first. Within a task, follow its TDD plan test by test:

1. **Red.** Write the next test from the plan, one behaviour, at the seam the
   plan names. Run the fast tests. Watch it fail, and read the failure: it must
   fail for the reason the test is about (an assertion, a missing behaviour),
   not a typo, an import error, or a test that cannot compile because nothing
   exists yet. If it fails for the wrong reason, fix the test until the red is
   real. If it passes, the behaviour already exists or the test is wrong; find
   out which before going on.
2. **Green.** Write the least code that makes it pass. Hard-coding is allowed
   when the next test will force the generalisation. Run the fast tests. All
   green, not only the new one.
3. **Refactor**, while green. Remove duplication, improve names toward the
   glossary, deepen the module. Run the tests after each change. Never refactor
   on red.
4. **Next test.** Back to red with the next behaviour in the plan.

**Vertical within a task.** One behaviour at a time, all the way to green,
before the next test. Never write all the tests first and then all the code:
the second test you write should be shaped by what the first one taught you.

**The plan is a plan.** If a test in the plan turns out redundant, skip it and
say why. If a behaviour the plan missed shows up, add a test for it in the same
loop and note it in the task.

### Finishing a task

When the task's tests are green, run its **Verify** commands and compare the
output with what Verify expects. Both pass: tick the task's checkbox in the
`## Tasks` list. Then the next task.

If Verify fails while the tests pass, the tests missed something. Write the test
that catches it, then fix.

### The journal

Keep a `## Journal` at the end of the story file, append-only, oldest first,
written in the moment. It is the raw material of the PR's rationale section
(the `pr` skill builds the body from it), so write for a reviewer who was not
there: the why, the alternatives, the dead ends. Same entry shape as the
pairing journal:

```markdown
### 2026-10-08 T2: Not-found page for unknown slugs
**What:** unknown slugs render the 404 page instead of a bare 404.
**Why:** acceptance line 2; a visitor with a typo should see a way home.
**How:** `Resolve` returns `ErrUnknownSlug`; the handler maps it to the page.
**Evidence:** `Resolve_UnknownSlug_ReturnsNotFound` red, then green; Verify
curl shows the page.
**Considered:** redirecting to the home page (hides typos from the owner).
```

Write an entry when a task is ticked, and also when:

- the plan changes (a test skipped as redundant, a behaviour added): `Plan change`;
- the code disagrees with the Design (with the `As built` note): `Decision`;
- a hard bug is found via `diagnose`: `Debug: <symptom>`;
- a regression test, or a check made from a correction, is seen failing
  against the code without the fix: `Red proof`, with the real failing output
  ([TESTS.md](TESTS.md));
- a `spike` returns: `Spike: <question>`, with the verdict;
- the fresh-eyes check finishes: `Self-review`.

Never record an entry's own commit hash; `pr` maps entries to commits.

## Finishing the story

After the last task:

1. **Verification.** Run every command in the story's `## Verification`,
   including the full check from the profile. All green. If a Verification
   command shows the wrong result while the tests pass, the tests missed
   something: write the test that catches it, see it fail, then fix.
2. **Update the feature map.** If the story changed what a user sees, update
   each feature file it names, or create it, as the `feature-map` skill says:
   where it lives and its labels, what the user sees including the unhappy
   paths, the code paths, and numbered "How to see it" steps. This is part of
   the story's change, not a follow-up.
3. **Perform the Demo and record the proof.** Follow the `prove` skill. Stamp
   the record, then for each acceptance line do what the Demo, the story's
   Verification, and the feature file's "How to see it" say: start the app with
   the profile's `Run the app` command, open the page or call the CLI, do the
   thing, save the output, and copy what you saw into the row. A check that
   cannot be performed from here (needs a phone, a human sign-in) reads
   `not run: <reason>` with the exact step the user must do and what they
   should see. Then run the `prove` skill's check; it must exit 0.

   **If observed differs from expected while the tests pass, a test is
   missing.** Do not edit the expected value. Write the test that shows the
   difference and watch it fail (journal it as `Red proof`), fix the code,
   re-perform the row, stamp again, and re-run the check.
4. **Acceptance.** Tick each acceptance line whose row holds an observed value
   that matches. Leave unticked any that is `not run`, and say why.
5. **Fresh-eyes check.** One quick look at the diff by someone who did not
   write it, while a fix is still cheap. Spawn one sub-agent that gets no story,
   journal, or chat, only the diff: `git diff <base>` plus any new files from
   `git status --short`, since the work may not be committed yet, where `<base>`
   is the commit the story started from or `git merge-base <default> HEAD`. A
   host's own diff review, such as Claude Code's `/code-review`, serves as well.
   Its brief:

   > Find bugs in this diff: wrong behaviour, unhandled failures, broken edge
   > cases. Cite a file and line for each and how it fails. Skip style. Under
   > 200 words. Say "nothing found" if so.

   No sub-agent tool? Re-read the diff from disk as if someone else wrote it,
   and say so. Check each claim against the code. For a real bug, write the
   failing test first, fix it, and re-run Verification. Journal a `Self-review`
   entry with what it found and what was false. This does not replace
   `review-change`; it clears the cheap mistakes before that runs. A fix here
   changes a stamped file, so the proof check will report the record stale:
   re-perform the rows the fix could affect and stamp again.
6. **Status.** Run both checks (the `prove` and `feature-map` skills' scripts,
   or the profile's `Proof / Check` command). On exit 0, for each feature
   whose "How to see it" a row of the record performed, set `**Status:**
   verified <sha>` with the commit line of the record (`<sha>+dirty` while
   the work is uncommitted), and set `**Status:** done` in the story file. With a tracker, close the
   issue or move it to the done label using the profile's Notes recipe. A
   story whose check fails is not done, whatever the tests say.
7. **Suggest `review-change`** on the story's branch, with the story file as the
   spec source, then the `pr` skill to open the PR. Do not commit or open a PR
   unless the user asks; when they do, the PR is always written by the `pr`
   skill from the story's journal, never ad hoc.

## When the code disagrees with the story

The code is ground truth. If the real interface, schema, or behaviour differs
from the task's Design (a type already exists with another name, an adapter
works differently), build against the code, then add a section at the end of
the story:

```markdown
## As built
- T2: `ShelfRepository.find` already returns `Option<Shelf>`; used it instead of
  the `findShelf` port in the design.
```

Journal it too, as a `Decision` entry with what was considered.

If the disagreement changes what the user will see (the Demo, an acceptance
line), stop and ask before going on.

## v1 stories

A v1 story has no `## Tasks` and one design section plus a TDD plan. Treat the
whole story as one task, T1: its TDD plan is the plan, its verification is
Verify. Do not rewrite the story into v2 format; tick its acceptance lines and
set its status as above.

## No story at all

When the user asks to build a feature directly, plan before code: list the
behaviours in order, name the seam for each, write the plan as a short
`Subject_Condition_Outcome` list, and get the user's nod. Then the same loop.
If it grows past a handful of behaviours or the user cannot see the result,
suggest writing a story first via `story`.

## Good tests

Detail and examples: [TESTS.md](TESTS.md). In short:

- **Behaviour through public interfaces, at seams.** Test what the code does
  for its caller, through the port, handler, or module boundary the plan names.
  Never reach into private state or assert on internals.
- **One assertion idea per test.** Several asserts are fine if they check one
  idea. Two ideas are two tests.
- **Names:** `Subject_Condition_Outcome`, e.g.
  `Cart_AddingSameItemTwice_IncrementsQuantity`. Adapt the casing to the
  language's test conventions, keep the three parts.
- **Fakes at ports, no mocking what you own.** Replace the outside world (a
  clock, a payment API, the database behind a port) with an in-memory fake that
  honours the port. Do not mock your own classes to test other classes of
  yours; use the real ones.
- **Fast and deterministic.** No sleeps, no network, no shared state between
  tests. Inject time and randomness.

## Hard bugs

If a test goes red for a reason you cannot explain within a couple of tries, or
something unrelated breaks and the cause is not obvious, stop guessing. Hand
over to `diagnose` with the failing test as the reproduction, then come back to
the loop once it is understood.

If the problem is not a bug but an unknown (you cannot write the next test
because nobody knows whether the approach works at all), stop and run a `spike`.
Never let spike code into the story's branch; rewrite what it taught, test first.

## Conventions

- Run the fast tests after every red and every green. Paste the relevant lines
  of real output; never claim a result you did not run. When a check was not
  performed, say `not run` and why.
- A correction becomes a check. When the user corrects the same thing a second
  time, do not only promise to remember: propose a test or lint rule that
  fails when it happens again, see it fail first, and journal the `Red proof`
  (the order of homes for a rule is in the `review-change` skill).
- Small steps. If green takes more than a few minutes of code, the test was too
  big; back out and write a smaller one.
- Keep the story file current as you go: ticked tasks, `As built` notes, the
  journal, the proof record. It is how the next session (or the user, or the PR) knows where
  things stand and why.
- No em dashes in anything you write into the story.
