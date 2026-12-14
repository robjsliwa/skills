# Review: the Cold Read

The author of a lesson cannot see its gaps: they know what every term means
and what comes next. So before delivery, a fresh agent that has seen nothing
but what the learner will see reads the lesson as the learner, and reports
where it got lost. Then the author checks the structure.

## 1. The cold read

Spawn one agent (the Agent tool; if none, do it inline and say so) with this
brief and nothing else from the session. It does not get the plan, and it
does not get the concept inventory: it has to find the concepts in the
lecture itself.

> You are checking a lesson before a learner sees it. The learner already
> has exactly these terms: {`GLOSSARY.md`'s terms with their definitions, or
> "none yet"}. They describe their background like this: {MISSION.md's
> Starting point and Anchors, verbatim}. Earlier lessons: {done lessons, by
> title and one-line idea}.
>
> You know this subject better than the learner does, so you cannot trust
> your own sense of what is clear. Work from the text only. Do Part A on the
> lecture before you read the lab.
>
> {The transcript of lecture.html slide by slide, each with its id and a
> one-line description of its picture. Then, marked as the lab, the text of
> lab.html.}
>
> **Part A: the lecture alone.**
>
> A1. *Term and calibration audit.* Respect the learner's `"Knows well"`
> baseline above as native vocabulary.
> (i) List every technical term, tool, standard, or formal symbol *outside*
> their `"Knows well"` everyday vocabulary, in order of first use. For each
> give: the slide; the sentence that explains it (or "none"); and one of
> `explained`, `late`, `listed` (in `GLOSSARY.md` above), or `unexplained`.
> (ii) Quote any sentence that condescendingly defines an elementary basic from
> their `"Knows well"` baseline (for example, defining a loop to a veteran
> programmer, a measure to a musician, or a plaintiff to a lawyer) or packs
> three or more inline dictionary definitions into one paragraph
> (`glossary-stuffed`).
>
> A2. *Concepts and reasons.* Name the two or three concepts this lecture
> exists to teach. For each, quote the transcript where it gives: (a) the
> problem or gap that makes it necessary, (b) what it is in plain words, (c)
> *why it works or holds* (the underlying reason, mechanism, or derivation, not
> a bare assertion), (d) a concrete example, (e) a sharp near miss or common
> misconception and the deciding feature, and (f) how it updates the running
> case and opens the next question. Write "missing" where there is nothing to
> quote.
>
> A3. *Reports.* Quote every sentence that (i) tells what the author ran,
> read, checked, or found while preparing, (ii) gives a reason only by
> naming an authority or quoting a source, or (iii) lists file paths, line
> numbers, versions, counts, or timings without making a claim about an
> idea.
>
> A4. In two sentences, what is the lesson's main idea? Then answer without
> looking back: could a reader who never opens the lab explain that idea to
> a colleague? What would they be unable to say?
>
> **Part B: lecture and lab, read in order as the learner would.** Report as
> a table (location, problem, severity: blocking or minor):
> 1. Any code, table, or figure discussed before it was shown.
> 2. Any sentence you had to read twice.
> 3. Any step where you would not know what to do or what to expect.
> 4. Any jump: two new ideas at once, or a missing step between two.
> 5. Any edge case or aside that interrupted the main line.
> 6. Any predict question that (a) could not be derived from what came before
>    it (such as unstated tool defaults), (b) **was already answered or spoiled
>    on an earlier slide** (zero-distance recall instead of productive struggle
>    or unseen transfer), or (c) asks for a project detail to be recalled
>    instead of an idea to be used.
> 7. Any figure whose description is merely two to four boxes of centered text
>    labels rather than a spatial diagram encoding the idea, or repetitive slide
>    structures across segments.
> 8. Any claim that sounded uncertain or unsupported.

Reading the report. These are blocking:

- A1: any novel/non-baseline term `unexplained` or `late`, any non-baseline
  term missing from the plan's concept inventory, OR any `glossary-stuffed` or
  condescending definition of a `"Knows well"` basic.
- A2: any "missing" (including missing reason/mechanism `(c)`) for a concept
  the plan marks `new`, or a mismatch with the plan's `new` rows or
  `Research-to-lecture carryover`.
- A3: every sentence of kind (i). Kinds (ii) and (iii) wherever they stand
  in for an explanation.
- A4: the two-sentence summary does not match the plan's idea, or the
  reader names something the learner could not say.
- Part B: any unattemptable or spoilered predict slide (6a, 6b), any
  prose-in-boxes figure (7), or whatever else the reader marked blocking.

## 2. The structural check (the author)

- [ ] `build/lecture-script.md` was written before `lecture.tpl.html`, and every
      item in `plan.md`'s **Research-to-lecture carryover** landed on its slide.
- [ ] `render_deck.py` prints `Clean.` and every screenshot was viewed (no
      clipped transcript lines, no prose-in-boxes SVGs, no staggered columns).
- [ ] `assemble.py --strict-numbers` wrote the deck and lab with no warnings
      left unexplained.
- [ ] Every predict slide's answer is the last step, *zero* prior slides spoil
      that answer, and `deck.js` renders its inline commit-before-reveal prompt.
- [ ] The lab reads correctly with every Under the hood box closed.
- [ ] Every lab step has Do, Run, Expect; every Expect came from `build/run/`.
- [ ] No challenge solution appears on the page.
- [ ] The parking lot's every item landed where the plan said.
- [ ] Every row of the plan's concept inventory is handled as its status
      says: each `new` concept has its six moves on named slides, each
      `gloss` its clause, each `refresh` its sentence.
- [ ] The summary slide restates the plan's key points and adds nothing.
- [ ] A concept check follows every concept segment.
- [ ] No sentence in the transcript has "I" as the subject of ran, checked,
      verified, read, found, or tried.
- [ ] VOICE.md: no headline fragments, no "simply", no "just" meaning "easily", no ornament the
      learner's `NOTES.md` did not ask for.

## 3. Fix and re-read

Fix every blocking finding, rebuild both pages, re-run the checks, and give
the cold reader the changed parts once more. A missing explanation is fixed by
writing the explanation, and by a new slide when it needs one. It is not fixed
by deleting the term from the audit's reach or by adding a parenthesis. Minor findings: fix the cheap
ones, list the rest in the session log. Done when the second read finds
nothing blocking.
