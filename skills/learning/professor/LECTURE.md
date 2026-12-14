# Lecture

Twenty to thirty minutes, twelve to eighteen slides, built with the `slides`
skill. **The lecture teaches the lesson's concepts; the lab applies them.**
It is not a tour of the project and not a report on how the lesson was
prepared.

The test of a lecture: a learner who read only its transcript, and never
opened the lab, could explain each of the lesson's concepts *and why it works*
to a peer at their level: say what goes wrong without it, explain or derive why
it holds, give a real example, and separate it from its closest lookalike.

The `slides` skill's `deck-template.html` shows the baseline HTML slide kinds.

## Two-pass authoring (script before slides)

Never write raw HTML/SVG and lecture prose at the same time; doing both at once
produces shallow boxes and flashcard paragraphs.

1. **Draft `build/lecture-script.md` first.** Write the lecture as a cohesive
   1,200 to 1,800 word whiteboard talk across the planned slide headings,
   carrying every item in `plan.md`'s **Research-to-lecture carryover** and
   walking one evolving case along the **Transformation spine**. Beneath each
   heading, write a one-line visual note describing *how layout or geometry
   encodes the idea* on the canvas. Read it end to end: if a peer at the
   learner's level would not feel a real insight click, deepen the explanation
   before touching HTML.
2. **Compile into `build/lecture.tpl.html` and `lecture.html`.** Translate the
   script's paragraphs into stepped `<aside class="transcript">` blocks and draw
   each SVG so its structure carries the visual argument.

## Explaining a concept

Saying a concept's name is not teaching it, and neither is a one-line
dictionary gloss. Every concept the plan marks `new` (LESSON-PLAN.md) gets six
moves, in this order (PEDAGOGY.md sections 5 and 13):

1. **The need.** The concrete case that goes wrong, or the question the
   previous step still cannot answer. The learner should want the concept
   before it has a name.
2. **What it is.** A crisp definition built from words and basics the learner
   already owns, paired with a structured picture, then the name.
3. **Why it works.** The reason underneath the definition: the derivation
   behind a formula, the physical or runtime mechanism, the structural pull in
   a chord or scene, or the principle behind a legal rule. Assertion without a
   reason is trivia.
4. **An example.** The running case (with verified values, code, quotes, or
   measures) transformed by the concept, pointing at the exact feature that
   counts, plus a brief transfer case when one setting could be mistaken for
   the concept.
5. **What it is not.** A realistic near miss or common misconception, why it
   fails, and the one feature that separates them. Show it in the form that
   proves the difference (a side-by-side passage, a short code or score
   contrast, a counterexample row, or a diagram) rather than a generic bullet
   list.
6. **The connection.** How it relates to what they already know, how it updates
   the running case, and what question remains open for the next segment.

A short illustration, from statistics. The need: nine houses sold for about
$300,000 and one for $4 million, and the average says a typical house costs
$670,000, which describes none of them. What it is: sort the prices and take
the middle of the list. The name: that is the median. Why it works: moving the
top house from $4 million to $40 million leaves the fifth house in the same
rank, because rank ignores distance. An example: here, about $300,000. What it
is not: the mean, which the one mansion drags upward; and not "the most common
value," which is the mode. The connection: use the median when a few extreme
values would mislead.

Supporting terms obey the learner's expertise (`<= 4` `gloss` + `refresh` total):

- **Baseline `"Knows well"` vocabulary is `known` without ceremony.** Never
  define everyday basics of a field the learner masters (a loop for an
  experienced programmer, a chord triad for a pianist, a statute citation for a
  lawyer). Glossary-stuffing basic vocabulary talks down to the learner and
  crowds out the hard idea.
- A **`gloss`** term (a tool, library, standard, or source term the lecture
  must name once) gets one natural clause on first mention. If plain words work
  without the label, drop the label.
- A **`refresh`** term (a *specific rule* in a familiar area that today's
  argument turns on) gets one crisp sentence before the step that relies on it.
- An earlier lesson's **`known`** term from `GLOSSARY.md` is used freely.

## The arc

In order. Each line is one slide unless it says otherwise.

1. **Title.** The lesson's promise in one sentence: what they will be able to
   do, in the project's terms. Transcript: where the course is, what they will
   have by the end of the lab.
2. **Last time.** A picture of what already exists (the project so far, or the
   previous idea). Transcript opens with one recall question to answer in
   chat; the step reveals the answer and today's piece of the picture.
3. **The hook.** A concrete failure, puzzle, or case with real values, built
   in two or three steps so the problem lands before it is explained. No
   names for the concept yet.
4. **Predict.** A question the hook raises ("name one more way this goes
   wrong", "what happens if…"). Answer at the last step.
5. **Roadmap.** The two or three questions this lecture answers, in plain
   words, one per concept segment. No new terms: the questions, not their
   answers.
6. **Concept segments**, one per `new` concept, at most three, threaded along
   the plan's **Transformation spine** (one evolving case or artifact tracked
   across the whole lecture). Each segment is two to four slides making the six
   moves above, **varying slide form to fit the argument** (never repeating the
   same `box SVG → two-col bullet list → recall check` template three times in
   a row):
   - *Model and why it works*: a structured figure (proportions and grids,
     flows and filters, pathways and cycles, timelines, argument maps, or state
     graphs) built one layer per step, concrete first, showing *why* the idea
     holds before naming the rule.
   - *Sharp near miss*: a concrete contrast (a short code, score, or passage
     pair, a counterexample row, or an anchor breakdown) revealing the one
     deciding feature.
   - *Productive-struggle predict slide*: placed **before** a surprise is
     revealed or testing **unseen transfer**, never asking the learner to
     repeat a fact shown on the previous slide. Uses the inline commit box,
     with the answer and reason on the final step.

   Close each segment by updating the running case and naming the remaining
   question that opens the next segment.
7. **Worked example** (one or two slides). One case traced end to end, a row
   or a part per step, with verified values, using the concepts together.
   This is the demonstration the lab will ask them to repeat.
8. **The mechanism** (optional, one or two slides). How it works underneath,
   when the lab needs it to make sense.
9. **Code or notation glimpse** (optional). The core of what the lab builds,
   condensed, with the parts highlighted step by step and each part tied
   back to a concept by name. Not for typing; for recognising in the lab.
10. **Summary.** The plan's key points, each as a sentence the learner could
    say themselves, revealed one per step. Nothing new appears here.
11. **The bridge.** Today's lab in four or five steps and the one observable
    result that says it works. Transcript ends: "Any questions before we
    build?"

## Rules

- **Teach the concept, not the project.** The project supplies the examples.
  A transcript paragraph makes a claim about an idea and then shows it in
  the project; it does not walk through files. File paths, line numbers,
  version numbers, counts, and timings belong on the canvas as labels or in
  the lab. One is spoken only when that number is the point being made.
- **Teach the idea, not the preparation.** The transcript never says what the
  professor ran, read, checked, or found while preparing ("I ran this",
  "I verified", "two sources tell us", "reading the reference carefully").
  State the fact and show it on the canvas. The evidence is in
  `build/claims.json` and the lab's sources.
- **A source supports an explanation; it does not replace one.** Give the
  reason first, in your own words. Then a quotation or a name may confirm
  it. "X is so because an authority says so" teaches nothing.
- **Every term is in the inventory.** No technical term, tool, or acronym is
  spoken that the plan's concept inventory does not list, and each is
  handled as its status says.
- **The lecture is not the lab.** No setup instructions, no full listings, no
  troubleshooting. If the learner needs to type it, it is in the lab.
- **Visual structure (no prose-in-boxes SVGs).** If an SVG is just two to four
  rectangles containing centered phrases, it is a bullet list wearing an SVG
  costume. Redraw it so geometry carries meaning: area or grid cells for
  proportions and sets, path width or branching for flows and filters, cycles
  and arrows for pathways and state, timelines or trees for sequences and
  arguments.
- **Predict slides: zero spoilers, real transfer, inline commit.** One after
  the hook and one per concept segment. A predict slide must *precede* the
  surprise it tests (Productive Failure) or apply the model to an unseen case
  where the learner can derive the answer from principles already taught (never
  from unstated tool trivia, and **never from a fact already stated on an
  earlier slide**). Each predict slide uses `deck.js`'s inline commit
  scratchpad (copied to chat at the end of the deck) instead of forcing
  mid-deck window switches.
- **Activation first.** Slide 2 always recalls the previous lesson (or, for
  lesson 1, activates the familiar setting from `MISSION.md` where today's
  problem appears).
- **Separate incidental trivia from boundary conditions of the idea.** Version
  history, peripheral options, and minor exceptions go in the plan's parking
  lot. Boundary conditions that determine whether today's rule actually holds
  belong in the lecture, once the core case is on screen.
- **Every number and line of code comes from `build/`.** When the deck quotes
  computed values or code, write it as `build/lecture.tpl.html` and assemble
  it to `lecture.html` with `fact-check`'s `assemble.py` before running the
  `slides` checker. (`deck-template.html` shows an assembled deck, so its
  values appear as text.) Verified values are there to be available, not to
  be used up: most stay in the lab.
- **Transcript paragraphs belong to steps.** Each step has one to three
  paragraphs about what that step shows (the `slides` skill's
  DECK-FORMAT.md). A definition or a "why" may need the second and third;
  a reveal in a trace needs one.
- **Sources are linked in the transcript**, on the words they support.

## Addendum slides

When office hours produce an explanation worth keeping, add it as a
`slide addendum` after the slide it extends, with an id like
`addendum-why-class`. Re-run the checker. Tell the learner it is there.
