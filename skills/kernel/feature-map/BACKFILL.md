# Backfill

A repo that adopts the feature map in the middle of its life already has
features, built by stories that are done. Backfill writes the map from those
stories without redoing or changing any of them. `repo-setup` hands over here
after it has written the adoption baseline (its `ADOPTION.md`).

Nothing in a done story is edited. The map is new files only.

## 1. Gather

Read every `done` story (and every `merged` pairing slice): its Scenario,
Demo, Acceptance, Verification, and `## As built` notes. Read them in id
order. With a tracker, read the closed issues the profile's Tracker Notes
reach. Read the code the stories name closely enough to copy the routes, labels, and
messages exactly as they are today: a story's wording and the shipped text
often differ by a word.

## 2. Group into features

Group the stories by what a user would call the thing, not by phase or by
layer. Several stories usually build one feature ("Owner applies a discount,"
"Owner sees why a code was refused," "Expired codes say when they expired"
are all the Discount box). A story that only set something up belongs to the
feature it set up.

Show the user the grouping as a short table before writing files:

```markdown
| Feature | Stories | Where |
|---|---|---|
| Discount box | 01-02, 01-04, 02-05 | `/cart`, "Discount code" |
| Order total | 01-01, 02-05 | `/cart`, "Total" |
```

Ask one question: what is wrong with this list? Merge, split, and rename on
their answer. Names are theirs to choose.

## 3. Write each file

Per the format in FORMAT.md, from the stories' own words:

- `Where` and `What the user sees` from the Acceptance lines and Demos.
- `How to see it` from the Demo and Verification, rewritten as numbered steps
  with the expected value.
- `Setup` from the Verification commands and `As built`.
- `Code` from the task Designs and `As built`, checked against the tree: a
  path that no longer exists is not written down.
- `**Stories:**` lists the group.

**Current behaviour only.** When two stories disagree, the later one wins: if
01-02 says the total drops by 10 and 02-05 changed it to 15, the file says 15.
An `As built` note overrides the story's own design, and the code overrides
both. List every place where you wrote something other than what a story
said in your hand-off summary, since backfill has no journal to record it
in.

**Cannot tell which is current?** Two stories contradict each other and
neither the ids, the `As built` notes, nor the code settle it. Write the file
with what is certain, mark it `unverified: conflicting stories <ids>`, and
ask the user. Never guess.

**Every backfilled file is `unverified`**: `**Status:** unverified:
backfilled from <story ids>`. Reading a story is not seeing the feature work.

Write the index with an `Also called` cell seeded from the words the stories
and the user used. Then run `feature_map_check.py`; it must exit 0.

## 4. Verify: now, or as you go

Ask the user to pick, with a recommendation:

- **All at once** (recommended for a small map, or before a release): for
  each feature, perform "How to see it" for real, with the profile's `Run the
  app` command. What you see matches the file: set `**Status:** verified
  <sha>` with `git rev-parse --short HEAD`. It does not match: fix the file if
  the file was wrong; if the feature is broken, leave it `unverified: demo
  failed <date>` and hand the failing steps to `diagnose` as the reproduction.
- **Lazily** (recommended mid-phase, when the next story is waiting): leave
  everything `unverified`. The first story that names a feature performs its
  steps as part of that story's proof, and stamps it then.

Either way, report a count: how many verified, how many unverified and why,
how many handed to `diagnose`. A step that needs a person (a phone, a
sign-in) leaves the file `unverified: needs <what>` with the step named for
them.

## 5. Open stories

Not backfill's job to prove, only to connect:

| Story state | What it gets |
|---|---|
| `done` | nothing; it stays byte for byte as it was |
| `in-progress` or `in-lesson` | a `**Features:**` line now; its proof when it reaches "Perform the Demo" |
| `ready` | a `**Features:**` line |

A `Features:` line may name a feature this backfill did not create, because
the story will create it. For a `ready` story that is enough. For a story
already `in-progress`, write the new feature's file now from the story,
marked `unverified: being built by <story id>`: the check requires every
feature a started story names to have a file. This is the one case where a
feature file describes behaviour that is not there yet, and its status line
says so; the builder rewrites it from what was built.

## Rules

- **Done stories are read, never written.**
- **Unverified until performed.**
- **Later overrides earlier; the code overrides both.**
- **A conflict is asked, not guessed.**
