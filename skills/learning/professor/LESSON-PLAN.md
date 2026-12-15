# Lesson Plan

`lessons/NNNN-<slug>/plan.md` is written before any slide or lab step, and
everything built afterwards follows it. It is where the teaching decisions are
made, checked against PEDAGOGY.md's checklist, and kept for the record. Keep
it to two screens.

## Template

```md
# Lesson NNNN: {Title}

**Objective:** {One observable thing the learner can do after this lesson.}
**Milestone:** {What exists in the project at the end, and how they show it works.}
**Hook:** {The concrete failure, puzzle, or case that opens the lecture, with real values.}

## Where they start
- Builds on: {records LR-0003, LR-0005; lesson 1's TimerMachine}
- Live misconceptions: {from records, or "none"}
- Guidance level: {full steps | goals and tests, hints collapsed | goal only}, because {records}

## The idea
{One sentence. The thing to carry forward.}

**Key points:** {Two or three sentences the learner should be able to say
after the lecture, in their words. The summary slide restates exactly these.}

**Anchor:** {The familiar idea from MISSION.md's Anchors} → {where it breaks}.

**Transformation spine:** {The single concrete case, artifact, passage, or
piece that evolves across the whole lecture, and what changes on it at each
segment so solving problem N exposes problem N+1.}

**Research-to-lecture carryover:**
- {Core reason, mechanism, derivation, or distinction #1 from `research/`} → {slide id}
- {Core reason, mechanism, derivation, or distinction #2 from `research/`} → {slide id}
- {Common misconception or sharp near miss from `research/`} → {predict or contrast slide id}

## Concepts
Terms beyond the learner's `"Knows well"` baseline that the lecture introduces,
refreshes, or glosses, in the order they first appear (`<= 3 new`,
`<= 4 gloss + refresh` total).

| Term | Status | In plain words and why it works | Why it exists | Example | Not this | First said |
|---|---|---|---|---|---|---|
| {the lesson's concept} | new | {definition in words the learner has, plus why it works or holds} | {the problem that appears without it} | {a case with real values} | {the near miss, or what it is confused with, and the deciding feature} | {slide id} |
| {a tool or source term the lecture must mention} | gloss | {one clause: what kind of thing it is} | | | | {slide id} |
| {a specific rule from a familiar area today's point turns on} | refresh | {the one-sentence reminder} | | | | {slide id} |
| {a term from an earlier lesson} | known | {`GLOSSARY.md`, or record LR-0003} | | | | |

## Lecture arc
| # | Slide id | Kind | Shows | Teaches (what the learner can say after this slide) |
|---|---|---|---|---|
| 1 | title | title | promise | where we are going |
| 2 | last-time | picture | TimerCore box, then the screen above it | warm-up recall, then today's piece |
| … | | | | |

**Predict points:** {slide id: question → answer; one after the hook and one per concept segment}

## Worked example
{The case traced end to end, with the values the values script must produce.}

## Lab
1. {Setup step: the workspace runs} → expect: {output}
2. {Step} → expect: {output}
…
**Challenges:** {2-4, each: what to do, how they know it worked, the kind: extend | break and fix | transfer}

## Parking lot
| Aside or edge case | Goes to |
|---|---|
| Default actor isolation details | Under the hood, lab step 6 (the tests) |
| Parser accepts 0000 | Challenge 1 |
| Observation tracks the whole `machine` struct | Challenge 4 |

## Checks
**Teach-back:** {The question asked at the debrief, applied to their project.}
**Practice prompts:** {one or two open prompts for PRACTICE.md}
**Claims to verify:** {pointer to build/claims.json once inventoried}
**Sources:** {research notes and RESOURCES.md entries this lesson uses}
```

## Rules

- The objective is a verb the learner performs ("explain why…", "build…",
  "predict…", "write a paragraph that…"), never "understand."
- The idea is one sentence with one claim. If it needs "and" to join two
  mechanisms, it is two lessons.
- **At most three `new` concepts.** A fourth means the lesson is split, or
  the fourth moves to the parking lot and a later lesson.
- **Every `new` row is complete.** A blank cell is an explanation the lecture
  will not contain. "In plain words and why it works" may not use another `new`
  term that comes later in the table, and it states *why* the concept works or
  holds, not merely what it is called.
- **Calibrate status to `MISSION.md` (no glossary bloat).** Areas under
  `MISSION.md`'s `"Knows well"` grant implicit `known` fluency to their
  everyday basics (a loop for an experienced programmer, a triad for a working
  pianist, a molar mass for a chemist); omit those basics from the table and
  never define them inline. Use `refresh` *only* for a subtle rule or corner
  case in a familiar area that today's argument hinges on. "Knows a little" and
  "New" make terms `new` or `gloss`.
- **Hard cap of 4 `gloss` + `refresh` rows total.** Every inline definition
  competes with the real argument for working memory. If a draft lists more
  than four supporting terms, use plain words instead and drop the rows.
- **Preserve `research/` depth.** Every key mechanism, derivation, distinction,
  or common misconception found in `research/NNNN-*.md`'s "For teaching"
  section must appear in **Research-to-lecture carryover** with a target slide
  (or an explicit parking-lot deferral reason).
- The "Teaches" column holds a statement about the idea ("an effect is
  computed from causes, so it cannot go stale"), not a description of the
  slide ("walk through the class").
- The lecture arc has twelve to eighteen rows; LECTURE.md gives the order.
- Every lab step has an expected result. A step whose result cannot be seen is
  merged into the next.
- Everything true that does not fit goes in the parking lot with a
  destination. Nothing is dropped silently, and nothing is crammed in.
