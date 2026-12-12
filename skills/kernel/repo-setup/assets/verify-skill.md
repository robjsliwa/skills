# Project verify skill (Claude Code only)

`repo-setup` writes the block below to `.claude/skills/verify/SKILL.md` in the
project, on a yes, with `<full check>` and `<proof check>` replaced by the
profile's `Commands / Full check` and `Proof / Check` lines. It is written at
project level only. A skill named `verify` in the user's global skills folder
would run in every repo and replace the host's built-in `/verify`, so
`repo-setup` never installs one there, and this kernel ships no skill by that
name.

If `.claude/skills/verify/SKILL.md` already exists, show the user the
difference and ask before changing it.

````markdown
---
name: verify
description: >-
  Verify this repo before a commit or a PR: run the full check, then the
  feature map and proof checks, and report what each returned. Use before
  committing, before opening a PR, or when asked to "verify."
---

# Verify (this repo)

Run these in order from the repo root and report the real result of each. Do
not summarise a command you did not run.

1. The full check:

   ```bash
   <full check>
   ```

2. The feature map and the proof records:

   ```bash
   <proof check>
   ```

   `FAIL <id>: ...` lines name the story and the problem: a missing or
   mismatched row, a stale record, a feature file missing a section. Fix them
   with the `prove` and `feature-map` skills. Re-perform the checks a stale
   line names before stamping again.

3. If the change is visible to a user, perform "How to see it" for each
   feature it touched (`docs/features/`), with the app running, and say what
   you saw.

Report: each command, its exit code, and the lines that matter. If a step
could not run here, say `not run` and why. Verifying is not done until every
step has a result or a stated reason.
````
