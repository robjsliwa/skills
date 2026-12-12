---
name: feature-map
description: >-
  Own the repo's feature map: a list of every feature from the user's point of
  view (docs/features/README.md) and one file per feature saying where it
  lives, the labels a person sees, the code behind it, the setup it needs, what
  the user sees including the unhappy paths, and numbered steps to see it
  working. Use when a request names part of the product in the user's words
  ("the discount box is broken," "that thing in the left sidebar") and the
  exact feature must be named before touching code, when a story changes what
  a user sees and the map must change with it, when writing a story's Features
  line, when backfilling a map for a repo that already has done stories, or
  when the user says "map the features," "what features do we have," or
  "update the feature map."
argument-hint: "Nothing to look a feature up or update one. 'backfill' to build the map from done stories."
---

# Feature map

People talk about a product by what they see: "the discount box," "the thing
in the left sidebar." Code is organised by something else. Without a map from
one to the other, an agent guesses which part is meant, and a wrong guess
looks like progress until someone opens the page. The feature map is that
map, written from the user's side, with the steps to see each feature working.

`<skill-dir>` is the folder this `SKILL.md` was loaded from.

- [FORMAT.md](FORMAT.md): the index and the feature file, field by field.
- [BACKFILL.md](BACKFILL.md): building the map for a repo that already has
  done stories, and verifying what was backfilled.
- `scripts/feature_map_check.py`: `check` rules on the map's structure and on
  every covered story's `Features:` line; `touching` names the features a set
  of files belongs to. Python 3 standard library only.

The map lives at the profile's `Docs / Features` path, `docs/features` by
default. Run the script as the profile's `Proof / Check` line says when the
repo has its own copy (`docs/agents/checks/`), else
`python3 <skill-dir>/scripts/feature_map_check.py`.

## Look a feature up

When someone refers to part of the product in their own words, before reading
or changing any code:

1. Read the index, `docs/features/README.md`. Match the words against the
   `Feature`, `Where`, and `Also called` columns.
2. **One match:** name it back in one line, with where it lives ("the Discount
   box: `/cart`, the field labelled 'Discount code'"), then open its file. Its
   `Code` section says where to look and its `How to see it` says how to
   reproduce what the person described.
3. **Several matches:** show them, each with its `Where`, and ask which.
4. **No match:** say so plainly and ask. Never pick the nearest-sounding
   feature. If the answer is a feature the map lacks, add it (below) before
   going on, marked `unverified: new, not yet performed`.
5. Add the words the person used to `Also called` when they were not there.
   The next vague request then matches.

No map in this repo? Say once that `/repo-setup` would start one, and fall
back to asking where the thing lives.

## Name a story's features

A story's `**Features:**` line (a slice's `features:` key) lists the slugs of
the features it changes or creates: `discount-box, order-total`. A story may
name a feature that has no file yet; the builder creates it. A story with
nothing for a user to see, such as a spike, writes `none (<reason>)`.

## Update the map with the change

When a story changes what the user sees, the feature file changes in the same
change, before the story is marked done:

1. **A new feature:** create `<slug>.md` per FORMAT.md and add its index row.
2. **A changed feature:** update `Where` (labels, routes), `What the user
   sees` (every new or changed outcome, unhappy paths included), `Code`, and
   `How to see it` so a person who never saw the story can still follow it.
3. **Describe what is true now.** A later story overrides an earlier one. The
   file is not a history; git is.
4. **Status.** After the story's proof passes (the `prove` skill), set
   `**Status:** verified <sha>` with the commit the proof was stamped on. If
   the steps were not performed, write `unverified: <reason>`. Never write
   `verified` for steps nobody ran.
5. Run the check. It must exit 0.

When the feature file and the code disagree, the code is ground truth: fix
the file and journal a `Decision` entry saying what was wrong.

## What makes a good feature file

- **The user's words.** "Discount box," not "CouponController." Visible
  labels are quoted exactly as they appear on screen.
- **Unhappy paths are part of the feature.** What does the person see with a
  wrong code, an empty cart, no network?
- **`How to see it` is runnable by someone with no context**: numbered steps,
  the seed data named, and at least one step that says what to expect, with
  the exact value. These steps are what `prove` performs and what a phase
  close re-runs, so a vague step is a check nobody can do.
- **One feature per file.** If "and" joins two things a user would name
  separately, split it.
- **Small.** A feature file that needs a scroll is two features or a design
  document.

## Neighbours

`feature_map_check.py touching <paths>` (or `--record <proof record>`) lists
every feature whose `Code` section names one of the changed files. A change
to shared code can break a feature the story never mentions, so `prove`
performs those features' steps too. Keep `Code` paths honest for that reason:
list the files and folders that really implement the feature.

## Rules

- **Name the feature before touching code.** A vague reference is resolved
  through the index or by asking, never by guessing.
- **The map changes in the same change** as the behaviour.
- **Current behaviour only.** No history, no plans.
- **`verified` means performed**, on the commit named. Anything else is
  `unverified: <reason>`.
- **The script rules on structure.** Missing sections, dead index rows, and
  stories without a `Features:` line are its facts, not yours.
- No em dashes in the map.
