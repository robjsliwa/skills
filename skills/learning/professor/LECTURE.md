# Lecture

Twenty to thirty minutes, twelve to eighteen slides, built with the `slides`
skill. **The lecture teaches the lesson's concepts; the lab applies them.**
It is not a tour of the project and not a report on how the lesson was
prepared.

The test of a lecture: a learner who read only its transcript, and never
opened the lab, could explain each of the lesson's concepts to a colleague.
They could say what it is, why it exists, give an example, and say what it is
not.

The `slides` skill's `deck-template.html` is a complete example of this arc
(the kitchen timer lesson).

## Explaining a concept

Saying a concept's name is not teaching it. Every concept the plan's concept
inventory marks `new` (LESSON-PLAN.md) gets all five moves, in this order
(PEDAGOGY.md sections 5 and 13):

1. **The need.** The case that goes wrong, or the question that cannot be
   answered, without it. The learner should want the concept before it has a
   name.
2. **What it is.** A definition in plain words, built only from words the
   learner already has. Then the picture. Then the name, attached to something
   they now understand.
3. **An example.** A specific case with real values, and what makes it an
   example: point at the feature that counts. When one is available, a second
   example from a different setting, so the learner does not mistake the
   setting for the concept.
4. **What it is not.** A near miss: a case that looks like the concept and is
   not, or the thing it is usually confused with, and the one feature that
   makes the difference. If the research note lists a common misconception,
   name it here and correct it.
5. **The connection.** How it relates to what they already know (the anchor,
   an earlier lesson's concept) and what it now lets them do.

A short illustration, from statistics. The need: nine houses sold for about
$300,000 and one for $4 million, and the average says a typical house costs
$670,000, which describes none of them. What it is: sort the prices and take
the middle of the list. The name: that is the median. An example: here,
about $300,000. What it is not: the mean, which the one mansion drags upward;
and not "the most common value," which is the mode. The connection: use the
median when a few extreme values would mislead.

Supporting terms get less, but never nothing:

- A **`gloss`** term (a tool, a library, a standard, an acronym the lecture
  must mention but is not teaching) gets one clause saying what it is, the
  first time it is spoken: "pandas, the Python library for working with
  tables." If the lecture can do without the term, use plain words instead.
- A **`refresh`** term (the learner already knows it, and today's idea
  depends on it) gets one sentence of reminder before it is used. Do not
  skip it because `MISSION.md` says they know the field.
- A **`known`** term is used freely.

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
6. **Concept segments**, one per `new` concept, at most three. Each is two to
   four slides that make the five moves above:
   - *What it is*: the picture, built one layer per step, concrete first,
     the name and the rule on the final step. The first segment's need is
     usually the hook; later segments open with their own.
   - *Example and near miss*: two columns, the example and the case that is
     not one, with the deciding feature revealed last. If an anchor helps,
     the familiar idea and the new one, and where they differ.
   - *Concept check*: a predict slide that applies the concept to a case
     the lecture has not shown. Answer at the last step.

   Close each segment with one sentence that says what the learner now has
   and what it still does not answer; that question opens the next segment.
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
- **Predict slides: one after the hook, one per concept segment.** A concept
  check asks the learner to use the idea on a new case. It never asks them
  to recall a detail of the project.
- **Activation first.** Slide 2 always recalls the previous lesson (or, for
  lesson 1, what the learner told you they already know).
- **No edge cases.** They are in the plan's parking lot.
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
