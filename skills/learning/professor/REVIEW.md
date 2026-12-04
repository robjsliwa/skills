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
> A1. *Term audit.* List every technical term, tool or product name,
> standard, acronym, and symbol in the transcript, in order of first use.
> For each give: the slide; the sentence in the transcript that says what
> it is, quoted exactly, or "none"; and one of `explained` (the sentence
> comes at or before first use), `late` (it comes after), `listed` (it is
> in the learner's terms above), `assumed` (covered only by their general
> background), or `unexplained`. A sentence that only uses the term, or
> only says what it is called, is not an explanation.
>
> A2. *Concepts.* Name the two or three concepts this lecture exists to
> teach. For each, quote the transcript where it gives: (a) the problem
> that makes the concept necessary, (b) what it is in plain words, (c) an
> example, (d) a case that is not one, or what it is confused with, and
> (e) how it connects to something the learner already knew. Write
> "missing" where there is nothing to quote.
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
> 6. Any predict question that could not be attempted from what came before
>    it, or that asks for a detail to be recalled instead of an idea to be
>    used.
> 7. Any claim that sounded uncertain or unsupported.

Reading the report. These are blocking:

- A1: any term `unexplained` or `late`. Any term `assumed` that today's idea
  depends on: it needs its one-sentence reminder (a `refresh` in the plan).
  Any term in the audit that the plan's concept inventory does not list.
- A2: any "missing" for a concept the plan marks `new`. Also blocking: the
  reader's list of concepts does not match the plan's `new` rows. Either the
  lecture taught something else, or the plan did.
- A3: every sentence of kind (i). Kinds (ii) and (iii) wherever they stand
  in for an explanation.
- A4: the two-sentence summary does not match the plan's idea, or the
  reader names something the learner could not say.
- Part B: whatever the reader marked blocking.

## 2. The structural check (the author)

- [ ] `render_deck.py` prints `Clean.` and every screenshot was viewed.
- [ ] `assemble.py --strict-numbers` wrote the lab with no warnings left
      unexplained.
- [ ] Every predict slide's answer is the last step, and the transcript asks
      the learner to commit first.
- [ ] The lab reads correctly with every Under the hood box closed.
- [ ] Every lab step has Do, Run, Expect; every Expect came from `build/run/`.
- [ ] No challenge solution appears on the page.
- [ ] The parking lot's every item landed where the plan said.
- [ ] Every row of the plan's concept inventory is handled as its status
      says: each `new` concept has its five moves on named slides, each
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
