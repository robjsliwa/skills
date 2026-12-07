---
name: elaborate-current-phase
description: >-
  Detail exactly one phase of a phased design into stories, through to-story,
  leaving later phases as sketches, then re-derive the next phase against the
  real codebase once the current one ships. Use after vertical-slice-phasing,
  when the user says "detail phase 1," "what do I build first," "explode this
  phase," or "now do the next phase." Deliberately refuses to detail phases
  beyond the current one.
---

# Elaborate Current Phase

Progressive elaboration: detail the phase you are about to build, sketch the rest,
and re-derive each next phase only when you reach it, against the code that now
exists. Detailing phase four today is fiction, because building one through three
changes what four should be. The phased design is the map; this skill walks it one
phase at a time, and it is the return arrow that makes the planning loop a loop.

## Inputs

- `docs/planning/<slug>/phases.md` from `vertical-slice-phasing`. If it does not
  exist, stop and phase first.
- `docs/planning/<slug>/design.md` and the requirements it links.
- Existing stories for this feature: files under `docs/planning/<slug>/stories/`,
  or issues in the tracker named by `docs/agents/profile.md`.
- Lessons and their debriefs under `docs/planning/<slug>/lessons/`, when the
  phase was built with `code-along`. The debriefs and the stories' `As built`
  sections record where the code diverged from the design and why.
- The feature map (`docs/features/`, the `feature-map` skill), when the repo
  has one: what the product does today from the user's side, and how to see
  each feature working.
- The codebase, which is the ground truth for every built phase.

## 1. Establish where you are

Every phase in `phases.md` carries a `Status` line: `planned`, `current`, or `done`.
The current phase is the one the user names, otherwise the first phase not marked
done.

- If the current phase already has stories and every one is done (`Status: done`,
  or a closed issue), run the phase's lines from the definition-of-done script in
  `phases.md` and check that every requirement its traceability table assigns to
  the phase has a story. Next to that script, use the whole product once: perform
  every feature's "How to see it" from the feature map, not only the features this
  phase built, because a story proves its own change and can still break a
  neighbour. Set each feature's status to `verified <sha>` or
  `unverified: demo failed <date>`, and run the two check scripts (the profile's
  `Proof / Check`). Report what failed, by feature and step. A feature whose demo
  no longer works goes to `diagnose` before the phase is closed. If everything
  holds, mark the phase done; the next planned phase becomes current. If a line
  fails, a requirement has no story, a feature's demo fails, or the statuses look
  stale against `git log`, report it and ask before assuming.
- If it has stories and some are still open (`ready`, `in-progress`, or
  `in-lesson`; `ready-for-agent` in v1 stories),
  report the frontier and stop. There is nothing to elaborate yet. An open
  lesson (`status: open`) means the next step is a `code-along` debrief.
- Built phases are evidence. Read their real ports, adapters, and schema, and the
  feature map beside them, and note what turned out harder or easier than the
  design assumed. The feature files say what a user can already do, in the user's
  words, which is what the next phase's stories build on. Where the phase was
  built with `code-along`, read every debrief and `As built` section too: they
  say why the code differs, which the code alone cannot.
- Later phases stay at the resolution phasing left them: a named capability, a
  rationale for its position, the seams it plugs into. The urge to detail them is
  the failure mode.

## 2. Reconcile the phase against reality

Before exploding, check the phase against the built code:

- **Seams.** Did a built phase establish the seam this phase needs? Then this phase
  swaps in behind it. Did it fail to, because the design was wrong? Then the first
  story of this phase adds the seam, and that is a finding worth recording.
- **Assumptions.** Has built code invalidated any of this phase's assumptions? Adjust
  the phase's scope in `phases.md` under a `Drift` note: what changed, and why.
- **Reach.** If the drift reaches later phases, say so and recommend re-running
  `vertical-slice-phasing` on the remaining phases before continuing. Do not build to
  a stale map.

## 3. Explode the current phase

Invoke `to-story` with the current phase (its scope, acceptance checkpoint,
seams, and its section of the story map), the design doc, the feature map, and
the reconciliation notes. Constrain it to this phase only. It finds the changes a person would see,
gives each story its tasks with the design carried in, runs the critic, quizzes
the user, and publishes. If built phases changed what a person can do, redraw the
story map in `phases.md` first.

## 4. Record

In `phases.md`, set this phase's `Status` to `current`, list its story ids beneath
it, and keep the `Drift` notes. Read the traceability table to-story filled: a
requirement assigned to this phase with an empty Stories cell is reported in the
hand-off, not left for the build to discover. Commit.

## Self-check

- [ ] Only the current phase has stories.
- [ ] Every requirement the traceability table assigns to this phase has a story,
      or the gap is reported.
- [ ] Later phases remain sketches, untouched.
- [ ] The built phases' real code and the feature map were read, not just the
      original design.
- [ ] Before a phase was marked done, every feature's "How to see it" was
      performed and the failures were reported.
- [ ] Every divergence from the phased design is recorded under `Drift`, with its
      cause.
- [ ] If later phases are now invalidated, re-phasing is recommended rather than
      silently building to a stale plan.

## Hand off

Work the frontier one story per context window, flipping each story to `done` as
it lands: with `tdd` to have the agent build it task by task, or with
`code-along` to build it yourself as a lesson followed by a debrief. Run
`review-change` with the story as the spec before merging each one. When every story in the phase is done, run this skill again.
Report drift like findings from a build, not an apology: the plan changing as the
code teaches you is the system working.
