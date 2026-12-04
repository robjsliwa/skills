# GLOSSARY.md Format (teaching workspace)

`GLOSSARY.md` is the canonical language of a teaching workspace: every lecture,
lab, prompt, and record uses its terms. It also answers a question every
lesson plan asks: has this term been taught yet? So a term has two states.
**Introduced** means a delivered lesson explained it; a later lesson may use
it after a short reminder. **Owned** means the learner has used it correctly
in their own words; a later lesson may use it freely. Building the glossary
is part of learning: compressing an idea into a tight definition is evidence
of understanding. (In
a code repo the `glossary` skill owns a different `GLOSSARY.md`, the
product's language. A workspace may render this one as
`reference/glossary.html` for printing; the markdown stays the source.)

## Template

```md
# {Topic} Glossary

{One or two sentences on what the topic covers.}

## {Cluster, e.g. Observation}

**Observable object**:
A class whose stored properties record each read and announce each write, so
SwiftUI knows which views depend on it.
_Avoid_: model object, store, view model
_Introduced:_ L2, lecture slide `observe`.
_Owned:_ L2, after the learner explained why typing re-runs only KeypadView.
```

## Rules

- **Introduce a term when the lesson that teaches it is delivered**, with the
  definition that lesson used. Only terms the lesson explained are added
  (its `new` concepts), never every word it mentioned.
- **Mark a term owned only when the learner uses it correctly**, in their own
  words, not when they first read it. An entry with no `_Owned:_` line is
  introduced, not learned: it is not evidence, and it never substitutes for
  a learning record.
- **Refine on ownership.** If the learner's own wording is better, rewrite
  the definition with it.
- **Be opinionated.** Several words for one idea: pick one, list the rest under
  `_Avoid_`.
- **Define what it is**, in one or two sentences, using earlier glossary terms.
- **Flag field ambiguity.** "In this workspace, 'state' always means
  `TimerState`; SwiftUI's `@State` is spelled with the `@`."
- **Revise in place** as understanding deepens.
