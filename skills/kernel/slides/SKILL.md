---
name: slides
description: >-
  Build a lecture deck as one HTML page: a 16:9 canvas per slide (the picture)
  above a transcript (what a warm, precise lecturer would say), with diagrams
  and lists revealed one step at a time, keyboard navigation, and a handout
  view for printing. A checker lays the deck out in headless Chrome, flags
  overflow, crowded canvases, step gaps and overlapping labels, and
  screenshots every step for you to look at. Use when a teaching skill
  (professor) needs a lecture, or when the user says "make slides," "turn this
  into a lecture," "a deck that explains X," or "walk me through this visually."
argument-hint: "What the lecture explains, and where the deck should go."
---

# Slides

A lecture is pictures and talk arriving together, one small piece at a time.
Mayer's multimedia principles say why that shape works: words and pictures
beat words alone, corresponding words and pictures belong together on the
screen, learner-paced segments beat one continuous stream, extraneous material
hurts, and a conversational voice helps ([Mayer 2020](https://ugc.futurelearn.com/uploads/files/7d/d6/7dd6188d-c343-4311-b064-ac98d2c95abc/Multimedia_Principles._R._E._Mayer__2020.pdf)).
A deck built here pairs a 16:9 canvas (carrying a spatially structured picture
and almost no prose) beside a full-height transcript column on desktop (carrying
the spoken explanation), with steps that bring the two in together and an
inline commit-before-reveal scratchpad on predict slides.

`<skill-dir>` is the folder this `SKILL.md` was loaded from.

- [DECK-FORMAT.md](DECK-FORMAT.md): the HTML contract, every slide kind, steps,
  figures, and the canvas word budget.
- `assets/deck.css`, `assets/deck.js`: the runtime. Seed them into the
  workspace's `assets/` once; every deck links them.
- `assets/deck-template.html`: a worked eleven-slide lecture showing every
  slide kind but the addendum. It is shown assembled, so its values appear as
  text. Copy it and replace the slides.
- `scripts/render_deck.py`: the checker and screenshotter.

## Steps

1. **Have the content first.** A deck is a rendering of a plan, not a way to
   find one. The caller hands over the lecture arc (for `professor`, the
   lesson plan): each slide's one idea, its picture, its transcript points, and
   where the learner is asked to predict. Without that, ask for it or write it
   to a scratch file before any HTML. Done when every slide has one idea that
   fits in a sentence.

2. **Seed the assets.** If the workspace's `assets/` lacks `deck.css` or
   `deck.js`, copy them from `<skill-dir>/assets/`. Done when the deck's
   relative links resolve.

3. **Write the deck** from `deck-template.html`, per DECK-FORMAT.md. Draw each
   diagram once, in its final form, then give its parts `data-step` numbers in
   the order the transcript introduces them. Every quoted number, code line,
   and source on a slide comes from the caller's verified material; a slide
   never introduces a fact of its own. When it quotes computed values or code,
   write the deck as `build/lecture.tpl.html` with the `fact-check` skill's
   slots and assemble it to `lecture.html` before step 4. Done when every slide has an id, a canvas, and at least one
   transcript paragraph per step.

4. **Check and look.**

   ```bash
   python3 <skill-dir>/scripts/render_deck.py lessons/NNNN-slug/lecture.html
   ```

   Fix every FAIL and re-run until it prints `Clean.` Then open the
   screenshots: every step of every slide that builds, the last step of the
   rest. (`--page` screenshots an ordinary page, such as a lab, in chunks.) Read each as the learner will. The checker finds collisions; you find
   a diagram that is correct but confusing, a reveal order that gives the
   answer away, a transcript paragraph that talks about something not yet on
   the canvas. Done when you have looked at every screenshot after the last
   fix.

5. **Hand back** the deck's path, its slide count, and which slides ask the
   learner to predict, so the caller can pause there in chat.

## Rules

- **One idea per slide.** If the title needs "and," it is two slides.
- **The canvas shows; the transcript tells.** At most 32 words of HTML on a
  canvas (45 on a predict slide), and at most 48 words of concise labels inside
  an `<svg>` (at most 12 words in any single non-`.hand` `<text>` node). Full
  sentences, citations, and caveats go in the transcript; never bypass the
  canvas word limit by stuffing prose paragraphs into `<svg><text>`.
- **Visual structure (no prose-in-boxes).** A diagram's geometry (proportions,
  grid cells, flow width, pathways, timelines, branching arrows, containment)
  must encode the structure of the idea. Two or three big rectangles filled
  with centered phrases are a bullet list in disguise; redraw them so the shape
  proves the point.
- **Keep each slide's transcript scannable at once.** On wide viewports
  (`>= 1120px`), the canvas and transcript sit side by side; keep a slide's
  total transcript concise enough (about 110 to 190 words across steps) that
  all steps fit cleanly in the side pane without clipping (`?check` flags
  transcript overflow).
- **Build, don't dump.** A diagram with more than four parts arrives in steps,
  in the order the transcript explains them. The finished picture is the last
  step, never the first.
- **Words beside their picture.** A transcript paragraph is tied to the step
  that shows what it talks about. Never describe something the canvas has not
  revealed yet.
- **Signal, don't decorate.** Colour means the same thing on every slide:
  accent for the thing the slide is about, green for computed or correct, red
  for broken, dashed for not built yet. No clip art, no logos, no gradients.
- **Code is cut, not retyped.** Code on a slide is a slice of verified code.
  Eliding a body with `…` is fine; changing a line is not. Highlight with
  `data-hl`; never hide code the learner needs to read.
- **Predict slides stop the lecture inline.** The question is on the canvas,
  the answer is `data-step="1"`, and `deck.js` renders an inline scratchpad in
  the transcript pane so the learner commits to an answer in-browser before
  revealing Step 1 (with a one-click `"Copy predictions"` summary on the final
  slide to paste into chat).
- **Self-contained enough.** No network fonts or scripts are required; the deck
  opens from disk.
