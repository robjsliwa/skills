---
name: repo-setup
description: >-
  Set a repo up for these skills, once: explore what is already there, ask only
  what remains (one question per turn, with a recommendation), and write
  docs/agents/profile.md with the tracker, docs locations, test and run
  commands, diagram settings, and what counts as proof, which every other
  skill reads. Migrates v1 repos (the v1 docs/agents/issue-tracker.md, a
  glossary-style CONTEXT.md). Re-running edits the profile in place, and after
  an upgrade it switches on the feature map and proof for a repo already in
  phase N without redoing finished work. Use when the user says "set up this
  repo," "configure the skills," "/repo-setup," "adopt proof," after upgrading
  these skills, or when a skill finds no profile and the user wants one.
argument-hint: "Nothing. Re-run any time to change an answer; the profile is edited in place."
---

# Repo Setup

Every skill in this repo needs the same handful of facts: where issues go, where
docs live, how to run the fast tests, the full check, and the app, whether
Mermaid diagrams get validated, how to review a change for security, where the
feature map lives, and what counts as proof that a story works. This skill
finds them once and writes them to `docs/agents/profile.md`. Everything
else reads that file.

Run it once per repo. Running it again is safe: it reads the existing profile,
shows what it holds, and edits only what changes. Never delete fields the user
filled in by hand.

## The rules

1. **Explore first, ask second.** Anything the repo already answers is not a
   question. Read the manifest before asking for the test command.
2. **One question per turn, with a recommendation.** State what you found, what
   you recommend, and why. The user confirms or overrides. No questionnaires.
3. **Edit in place, never clobber.** `CLAUDE.md`, `AGENTS.md`, `.gitignore`, and
   an existing profile keep everything you did not write.

## Step 1: Explore

Read, quietly, before saying anything:

- **Manifests and build files:** `package.json` scripts, `pyproject.toml`,
  `go.mod`, `Cargo.toml`, `Makefile`, `justfile`, `Taskfile.yml`, `build.gradle`,
  `pom.xml`, `*.csproj`. These give the test, check, and run commands.
- **CI:** `.github/workflows/*`, `.gitlab-ci.yml`, `Jenkinsfile`, and similar. CI
  usually holds the real full check (lint, typecheck, tests) in one place.
- **Remote:** `git remote -v`. A `github.com` remote suggests GitHub, a GitLab
  host suggests GitLab. Check whether `gh` or `glab` is installed and logged in
  (`gh auth status`, `glab auth status`).
- **Existing agent docs:** `docs/agents/profile.md` (a re-run), the v1
  `docs/agents/issue-tracker.md` (v1), `CLAUDE.md`, `AGENTS.md`, `REVIEW.md`.
- **The spine:** `CONTEXT.md`, `GLOSSARY.md`, `docs/adr/`, `docs/planning/`,
  `docs/pairing/`, `docs/code-along/`, `docs/features/`.
- **Work already done:** the `Status` of every story under the planning
  folder and of every pairing slice. Done stories with no `## Proof` section
  in the profile mean this is an adoption (step 3b).
- **The host:** a `.claude/` folder or `CLAUDE.md` means Claude Code is in
  use here, which decides whether the host glue in step 2 is offered.
- **Diagram tooling:** `node --version`, `npx --version`, and `mmdc --version`.

Then give the user a short summary: what you found, what you will propose, and
how many questions remain. A typical repo needs three to five.

## Step 2: Ask what remains

Walk these in order and skip any the exploration settled beyond doubt. Even then,
show the value you will write so the user can catch a wrong guess.

1. **Tracker.** Kind: `github`, `gitlab`, `jira`, `linear`, `local`, or `other`
   (described freeform). Recommend from the remote and the installed CLIs: a
   GitHub remote with `gh` logged in means `github`. No remote, or the user
   does not want issues, means `local` (stories stay as files under the
   planning folder). For `jira`, `linear`, or `other`, ask how they file an
   issue today (CLI, MCP tool, web only) and write that down as the Notes.
2. **How to file, link, and label.** Propose the Notes recipe for the chosen
   kind from [PROFILE-FORMAT.md](PROFILE-FORMAT.md): how to create an issue,
   how to mark one blocked by another, how to apply a label. Confirm it works
   if you can do so read-only (`gh label list`, `glab label list`).
3. **Triage labels.** Recommend `ready-for-agent, in-progress, done`. If the
   tracker already has labels that mean the same, use those names instead and
   say which maps to which.
4. **Docs locations.** Recommend the defaults: `docs/planning`, `docs/adr`,
   `docs/pairing`, `docs/code-along`, `docs/research`, `docs/spikes`,
   `docs/detours`. Only ask
   if the repo already keeps
   planning or ADRs somewhere else.
5. **Commands.** Fast tests (seconds, run after every change), full check (what
   CI runs), and run the app (what a person uses to see a story's Demo). Propose
   each from the manifest and CI. If there is no app to run (a library), say so
   and recommend the command that best shows behaviour to a person, such as an
   example script or a REPL line.
6. **Diagram validation.** If `npx` works, recommend
   `npx -y @mermaid-js/mermaid-cli`, or `mmdc` if it is already installed. If
   Node is missing, recommend `off` and say diagrams will be written and marked
   unvalidated. Viewer port defaults to `4178`; ask only if that port is taken.
7. **Security review.** Recommend `auto`, which needs nothing installed: it
   uses the agent's own security review if it has one and a built-in brief if
   not. If the repo already runs a scanner (semgrep, CodeQL, gosec, bandit,
   brakeman), recommend adding its command as the value, so its results reach
   the review. Meanings are in [PROFILE-FORMAT.md](PROFILE-FORMAT.md).
8. **REVIEW.md.** If the repo has none, offer one from
   [assets/review-template.md](assets/review-template.md), and draft its first
   lines from what you found in step 1. Recommend it for any repo more than one
   person reviews, and say it can wait until the first repeated review comment.
   Propose `## Always deep` entries for any sensitive paths you saw whose names
   would not give them away.
   If the user declines, leave it out; `review-change` runs without it.
9. **Proof.** Show the evidence defaults from
   [PROFILE-FORMAT.md](PROFILE-FORMAT.md) (`UI`, `API`, `CLI`, `Job`,
   `Library`), trimmed to the kinds of change this repo has, and ask once:
   "This is what will count as proof that a story works. Change anything?"
   Recommend the defaults. A screenshot never stands alone; a row needs an
   asserted value. The feature map goes to `docs/features` unless the repo
   already keeps one elsewhere.
10. **Doors** (optional). Ask whether the repo has one-way actions an agent
    must never take without a person: deploy, production migration, sending
    mail or messages, deleting data, publishing, paying. Propose the ones you
    saw in the Makefile, scripts, and CI. Write each as `name: command` under
    `## Doors`. No doors is a fine answer.
11. **Host glue** (Claude Code only, optional; skip on any other agent). Two
    offers, each its own question, each written only on a yes, and only at
    project level:
    - **A project `verify` skill.** Offer to write
      `.claude/skills/verify/SKILL.md` from
      [assets/verify-skill.md](assets/verify-skill.md), filled in with the
      profile's `Full check` and `Proof / Check` commands. Never install a
      skill named `verify` in the user's global skills folder: there it would
      run in every repo and replace the host's built-in `/verify`.
    - **Rules for the doors.** For each `## Doors` line, offer a rule in
      `.claude/settings.json`: `permissions.ask` (a person approves each
      time) or `permissions.deny` (a hard block), as
      `"Bash(<command> *)"` plus the bare `"Bash(<command>)"`. Recommend
      `deny` for anything that cannot be undone and `ask` for the rest. Read
      the file first, merge into the existing arrays, and show the exact
      rules before writing. The skills already ask for a yes before these
      actions; a rule holds even when the model does not.

## Step 3: Migrate v1 artifacts

Do this between the questions above where it fits, still one question per turn.

**docs/agents/issue-tracker.md (v1).** If it exists, its content becomes the Tracker
section: kind, the commands it describes as Notes, labels. Write the profile,
then replace the old file's content with one line:

```markdown
Moved to [profile.md](profile.md) (Tracker section).
```

**A glossary-style CONTEXT.md.** v1 wrote term definitions to `CONTEXT.md`. If
it is mostly bold terms with definitions and has no picture of the system, its
actors, or its boundary, offer the split (ADR 0002 in this repo's design):

- Move the terms into `GLOSSARY.md` in the format owned by `glossary`
  (the `glossary` skill's `GLOSSARY-FORMAT.md`). Merge with an existing
  `GLOSSARY.md` rather than overwrite; flag any term defined differently in the
  two files and settle it with the user.
- Redraw `CONTEXT.md` as system context in `glossary`'s CONTEXT format, with the
  C4 level 1 diagram drawn through `visualize`. You will need the actors and the
  external systems: propose them from the code and the old file, then use a
  "show, then ask" turn (see `interview`) to correct the picture.

Recommend doing the split now when the file is small, and deferring it to the
first `interview` align session when the system context is unclear. Either way,
record the choice in the summary.

**Proof and the feature map, after an upgrade (step 3b).** When the profile
has no `## Proof` section and the repo has stories or slices that are already
done, follow [ADOPTION.md](ADOPTION.md): set the baseline to the first story
not yet done, leave done stories untouched, give open stories their
`Features:` line, and hand over to `feature-map` to backfill the map. A repo
with no done work skips this and gets `Since: all`.

## Step 4: Write

1. **`docs/agents/profile.md`**, exactly in the format in
   [PROFILE-FORMAT.md](PROFILE-FORMAT.md). On a re-run, change only the fields
   that changed. A re-run after an upgrade adds only `Docs / Features`, the
   `## Proof` section, and `## Doors` if the user named any, and keeps every
   existing line; it does not add other keys the old profile lacks. Under
   `## Proof`, write the evidence lines for the kinds of change this repo
   has, not all five.
2. **The check scripts.** Copy the `prove` skill's `scripts/proof_check.py`
   and the `feature-map` skill's `scripts/feature_map_check.py` into
   `docs/agents/checks/`, so CI, a pre-commit hook, and people without the
   skills installed can run them. Write the `Proof / Check` line to match.
   Overwrite older copies on a re-run; they are generated files.
3. **The feature map**, if `docs/features/README.md` does not exist: an empty
   index per the `feature-map` skill's `FORMAT.md` in a new repo, or the
   backfill from ADOPTION.md in a repo with done work.
4. **Host glue**, for each offer the user accepted in step 2.
5. **`.gitignore`**: append `.viewer/` if it is not already there. Create the
   file if the repo has none.
6. **The agent contract file.** Use `CLAUDE.md` if it exists, else `AGENTS.md`
   if that exists, else create `CLAUDE.md`. Add or replace one block, matched by
   its heading, and leave everything else byte for byte:

   ```markdown
   ## Agent skills

   - Profile (tracker, commands, diagrams): [docs/agents/profile.md](docs/agents/profile.md)
   - System context: [CONTEXT.md](CONTEXT.md)
   - Language, terms to use and avoid: [GLOSSARY.md](GLOSSARY.md)
   - Decisions: [docs/adr/](docs/adr/)
   - Review rules: [REVIEW.md](REVIEW.md)
   - Feature map (what the product does, from the user's side): [docs/features/](docs/features/)
   - Done means proven: every story ends with a proof record that passes
     the profile's `Proof / Check` command
   ```

   Keep the links even if a target does not exist yet; the next skills create
   them.
7. **`REVIEW.md`**, if the user said yes in step 2. Never overwrite one that
   exists.
8. If diagram validation is on and the repo already has Mermaid blocks, offer to
   run `python3 the visualize skill's scripts/mermaid_check.py` over them and
   report failures. Do not fix them unasked.

9. **Run the `Proof / Check` command**, last, once the map and the story
   lines are written, and show its output. It must exit 0 before you hand
   off; fix what it names.

Do not commit. Show the user `git status --short` and the diff of every file
you touched, new files included.

## Step 5: Hand off

End with a short recap of the profile (one line per section), the baseline and
what it leaves out, how many feature files exist and how many are
`unverified`, and the next step: run `/start`, which reads the repo state and
recommends a mode. Mention that the `Proof / Check` command is ready for CI
or a pre-commit hook; do not add it to either unasked.

## When another skill finds no profile

Skills fall back to the defaults in the profile format and say once that
`/repo-setup` would make them explicit. If the user says yes, run this skill,
then return to the caller.
