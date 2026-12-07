# Adopting proof and the feature map in a repo at phase N

A repo that upgrades these skills in the middle of its life has stories that
are done, one or two in flight, and more waiting. Adoption switches the new
rules on for work from here forward and leaves finished work exactly as it
is. Nothing already `done` is redone, re-proven, or edited.

`repo-setup` runs this when the profile has no `## Proof` section and the
repo has stories or pairing slices that are already done. It is safe to
re-run: every step checks what is already there first.

## The order

Write the baseline first, so finished work is never held to a rule it was not
built under. The checks are run at the end, once the open stories and the map
are connected.

1. **Find the baseline.** For each planning slug, list its stories in id
   order with their `Status`. The baseline for that slug is the first story
   that is not `done`. For pairing, it is the first slice that is not
   `merged` or `dropped`; if every slice is merged, the next number. A slug
   whose stories are all done gets the id after its last one (`03-01` if the
   next phase is not written yet, the next `MM` otherwise).
2. **Find the exemptions.** Any story already `done` that sorts after its
   slug's baseline (finished out of order) goes on the `Exempt:` line.
3. **Show the user the result** as a small table (slug, baseline, how many
   done stories it leaves out, exemptions) and ask once: "Proof starts here.
   Right?" They may move a baseline later, never earlier than a done story
   without knowing it will need proof.
4. **Write the profile**: `Docs / Features`, the `## Proof` section with
   `Since:` (`<slug>/<id>` per slug, plus `pairing/<NNNN>` only when the repo
   has pairing slices), `Exempt:`, `Check:`,
   and the evidence lines, per [PROFILE-FORMAT.md](PROFILE-FORMAT.md). Keep
   every line already in the profile.
5. **Copy the check scripts** to `docs/agents/checks/`.
6. **Connect the open stories** (the table below): a `Features:` line on each
   story and slice at or after the baseline.
7. **Hand over to `feature-map`** to backfill (its `BACKFILL.md`): group the
   done stories into features, write each file from their Acceptance, Demo,
   Verification, and `As built` notes, current behaviour only, every file
   `unverified`. The user picks whether to verify them all now or lazily, the
   first time a story touches each feature. A demo that no longer works goes
   to `diagnose`. If a story that is already `in-progress` names a feature
   that does not exist yet, write that feature's file now from the story,
   marked `unverified: being built by <story id>`, so the map check holds
   while the story is finished.
8. **Offer retro proof, narrowly.** Only for done stories that touch a path
   listed under `## Always deep` in `REVIEW.md`. List them and ask. For each
   yes, follow the `prove` skill on the code as it stands today and take the
   story off the exempt side: move the baseline or drop its `Exempt:` entry.
   For every other done story, do not offer.
9. **Run both checks again** and show the output. Exit 0, or fix what the
   check names before handing off.

## What happens to each story

| Story state at adoption | What happens |
|---|---|
| `done` | Untouched, byte for byte. It is before the baseline, or on the `Exempt:` line. No proof, no `Features:` line. |
| `in-progress` (or `in-lesson`) | Gets its `**Features:**` line now, after `**Serves:**`. Gets `**Base:**` if it has none: the short sha of the commit its work started from. On a story branch that is `git merge-base HEAD <default branch>`. On the default branch it is the parent of the story's first commit; if `git log` does not make that clear, ask. Its proof is recorded when it reaches "Perform the Demo" (the debrief, for `code-along`). |
| `ready` | Gets its `**Features:**` line now, after `**Serves:**`. Everything else happens when it is built. |
| A pairing slice that is `building` or later, not merged | Gets `features:` in its front matter now, and its proof at the end of the step loop. |
| A v1 story (no `## Tasks`) | The same as its state above. Proof rows map to its `## Acceptance criteria` lines. |

A `Features:` line may name a feature the backfill did not create, when the
story is the one that will create it.

## Closing the phase you adopted in

The first phase to close after adoption is where the backfilled map earns
its keep. `elaborate-current-phase` performs every feature's "How to see it"
next to the phase's definition-of-done script and reports what failed, so
features left `unverified` by a lazy backfill get performed at the latest
then.

## What to tell the user at the end

- The baseline per slug, and that everything before it is left alone.
- How many feature files were written, how many are `unverified`, and which
  option they chose for verifying them.
- The open stories that gained a `Features:` line.
- The one command that runs both checks, ready for CI or a pre-commit hook.
- That the next story built ends with a proof record, and what that will
  look like in its PR.

## Rules

- **Baseline first.** Adoption ends with both checks passing.
- **Done stories are never edited.** Not their status, not their headers, not
  a single line.
- **No retro proof outside `## Always deep`**, and there only on a yes.
- **Backfilled means unverified** until someone performs the steps.
- **Re-running changes nothing that is already right.** An existing `Since:`
  is kept; adoption never moves a baseline on its own.
