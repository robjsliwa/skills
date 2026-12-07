# CLAUDE.md

This repo is a set of agent skills. The product is skill files, format files,
small scripts, and docs. Latest work: `docs/planning/verification/design.md`
(read its "As built" section), build order in
`docs/planning/verification/phases.md`. Stories are GitHub issues, never
files in the repo (`docs/agents/profile.md`, Tracker); the phase 1 stories are
#20 to #23, with their proof records under
`docs/planning/verification/proof/`.

## Stack

- Skills: markdown, one folder per skill under `skills/<group>/<name>/` with a
  `SKILL.md` whose front matter `name` equals the folder name and whose
  `description` says when to use it.
- Scripts: Python 3 standard library only, plus `git` as a subprocess with a
  fixed argument list. No Node, no pip packages. They must run on macOS and
  Linux.
- Tests: `unittest`, in `tests/` at the repo root (never inside a skill
  folder), each building its own temp git repo.

This list is closed. A new dependency needs a design change.

## Layering

- A skill refers to another by name ("the `story` skill's `FORMAT.md`"),
  never by path, so it works however it is installed.
- A format is defined once, in the skill that owns it. Other skills point to
  it and do not restate it.
- A script lives in its owning skill's `scripts/`. Skills install one at a
  time, so a script never imports from another skill; shared helpers are
  copied and covered by a parity test.
- `skills/deprecated/` and `skills/learning/` are not changed by this work.

## Writing rules

- No em dashes anywhere. Plain words, short sentences, the glossary's terms.
- A new `SKILL.md` stays under 200 lines; detail goes in format files.
- No skill text may let an agent state a result it did not run. `not run:
  <reason>` is always an allowed answer.
- Every Mermaid block validates with the `visualize` skill's
  `mermaid_check.py`.

## Definition of done (per story)

```bash
python3 scripts/check-skills.py                                 # exit 0
python3 -m unittest discover -s tests                            # all green
python3 skills/kernel/visualize/scripts/mermaid_check.py <changed .md files>
grep -rn "—" <changed files>                                     # no output
```

Plus the story's own Demo, performed, with what was observed written into its
journal. Scripts are built test first, and each new test is seen failing
before the code that makes it pass.

## Working style

- Read the skill you are changing in full before editing it.
- Keep edits to existing skills surgical; do not reflow paragraphs you did not
  change.
- `CHANGELOG.md` gets a line under Unreleased for any user-visible change.
