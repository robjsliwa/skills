---
name: pair-ship
description: >-
  Ship the active slice: verify acceptance and the full check, update from
  main, open a PR whose body carries the rationale journal and a what, why,
  and how of every change, run review-change on its four axes (standards,
  spec, decisions, security), address findings over at most three rounds,
  close out the memory bank, merge on an explicit yes with no open Security
  finding, and wrap up. Resumable at any stage. Use when the slice's
  plan is done, or the user runs /pair-ship.
argument-hint: "Nothing. The stage is read from the slice and the PR."
---

# Pair Ship

Every change reaches `main` the same way: slice branch, PR, review, merge. The
PR is the permanent record of the pairing, so its body is built from the
slice's journal: why this piece exists, what changed and why, the path we took
including the dead ends, the decisions, and the evidence. A reviewer who was
not in the room should be able to agree or disagree with every choice.

Call the Skill tool with `pairing` and read its MEMORY-BANK.md. The PR body
is written and opened by the `pr` skill, from the slice's journal; the review
is the `review-change` skill, with the slice as its spec.

`WORKING-AGREEMENT.md` decides the PR mode (GitHub, GitLab, or local), draft
or ready, the merge strategy, whether reviews are posted, and who merges. In
GitLab mode use the `glab` equivalents of each `gh` command. In local mode
there is no remote: the PR body is the file `slices/NNNN-<slug>.pr.md`, the
review is journaled, and the merge is `git merge --no-ff` with the body as the
message. In the stage table below, local mode reads "PR open" as: the
`.pr.md` file exists and the branch is not merged; "PR merged" as:
`git branch --merged <default>` lists the branch.

After any rebase onto the default branch, push with
`git push --force-with-lease`, to the slice branch only.

## Which stage

Read the slice, `STATE.md`, and (when the slice has a `pr`) `gh pr view`.
Start at the first stage that is not done; each stage is safe to re-enter.

| State | Start at |
|---|---|
| No PR, plan steps open | Stop. Back to `pairing`; name what is open |
| No PR, plan done | 1. Preflight |
| PR open, no review round journaled | 4. Review |
| PR open, findings without dispositions, unresolved human threads, or the default branch moved | 5. Address |
| PR open, every finding settled, last round had a Fix now, fewer than three rounds | 4. Review (next round) |
| PR open, every finding settled, no more rounds due, close-out commit not yet made | 6. Close out and merge |
| PR open, close-out commit made (`Phase: merging`) | 6, from step 2 (checks, then ask) |
| PR merged | 7. Wrap |

## 1. Preflight

1. Read the slice's proof record (`docs/pairing/proof/NNNN.md`, the `prove`
   skill). If there is none, or a row is empty, go back to the `pairing`
   loop's close-out and record it. Tick each acceptance line whose row holds
   a matching observed value, and name every `not run` row to the user. Set
   the slice and `STATE.md` to `shipping` and commit, e.g.
   `chore(pairing): acceptance verified`, so the tree is clean for the update
   in step 3.
2. Run the agreement's full check (tests, lint, format, typecheck), then both
   check scripts: the `prove` skill's `proof_check.py` and the `feature-map`
   skill's `feature_map_check.py` (the profile's `Proof / Check` line runs
   both). Treat a failure of either like a failed check: missing proof, a
   value that disagrees, stale proof, or a broken feature map sends the work
   back to the `pairing` loop. Nothing is reviewed on evidence that does not
   hold.
3. Update from the default branch per the agreement (`git fetch`, then rebase
   or merge), set `base` to the new merge base, and run the full check
   again. Resolve conflicts as a pairing step, journaled.
4. Sweep: no `[DEBUG-` tags, no stray files, every `Parked` item copied to
   `ROADMAP.md` as a `later` row, glossary and ADR changes on this branch.
5. If the agreement squashes, leave `wip` commits; otherwise offer to tidy
   them with the user before pushing.

If the update in step 3 changed a stamped file, the proof check reports the
record stale: re-perform the affected rows and stamp again, as `prove` says.

Done when the full check and both check scripts pass at HEAD on top of the
current default branch, and every acceptance box is ticked or its `not run`
reason is in front of the user.

## 2. Write the PR body

Call the Skill tool with `pr`, passing the slice file. It builds the body
from the journal, the ADRs, and `git diff <default>...HEAD`, with the picture
type that fits the change. In local mode, tell it to write the body to
`slices/NNNN-<slug>.pr.md`. Done when every template section is filled or
removed, and every claim in it traces to a journal entry, a commit, or a run.

## 3. Open the PR

The `pr` skill shows the user the title and body and, on their yes, pushes
and runs `gh pr create` (with `--draft` and `--reviewer` per the agreement).
Record the PR number in the slice's `pr` and in `STATE.md` (`Phase:
in-review`), commit that as `chore(pairing): record PR #N`, and push. Done
when the PR exists and the memory bank points at it.

## 4. Review

Call the Skill tool with `review-change`, passing the slice file as the spec
source and the slice's `base` as the fixed point (recompute it with
`git merge-base <default> HEAD` if the branch was rebased). It runs
the axes for the change's depth (standards, spec, decisions, and security) as
parallel sub-agents against `<base>...HEAD`, has fresh verifiers vote on every
finding, and presents the reports side by side, unmerged. Its Decisions axis
reads the working
agreement's `Stack` and `Layout` along with the ADRs, `GLOSSARY.md`, and
`CONTEXT.md`.

**Rounds after the first** review only what the last round's fixes changed.
Count the `Review round` entries in the journal; pass `review-change` the
`Reviewed` sha and every finding from those entries with its disposition, so
it reviews from that sha, runs only the axes that are due, and repeats nothing.

**The cap is three rounds.** Do not start a fourth. If round 3 reports any
Important finding, stop before fixing it and tell the user that review is not
converging, then ask how to step back: rethink the approach through `pairing`,
split the slice with `pair-slice`, or settle what is left by hand, in which
case say in the PR that those fixes had no agent review. A rework that replaces
the approach starts a new count; say so in the journal.

If the agreement says to post reviews, write the reports to a scratch
file and post it with `gh pr comment <n> --body-file <file>`. In local mode,
the reports go in the `Review round N` journal entry instead. Done when the
reports are in front of the user.

## 5. Address

Gather the findings: the agent review's, plus every unresolved human review
thread, which `gh pr view` cannot tell apart from resolved ones. Query them:

```
gh api graphql -f query='query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){reviewThreads(first:100){nodes{isResolved path line comments(first:20){nodes{author{login} body}}}}}}}' -F o=<owner> -F r=<repo> -F n=<n>
```

If the default branch moved since preflight, updating from it is the first
finding: rerun preflight step 3.

Take each finding one at a time. The user picks a disposition:

- **Fix now**: run it through the `pairing` step loop (propose, build, prove,
  journal, commit), and push. When the finding names a class of bug, fix every
  instance in this one step, not just the line it cites. A fix changes
  stamped files, so re-perform the proof rows it could affect, stamp again,
  and run both check scripts before the next round.
- **Defer**: a `later` row in `ROADMAP.md`, linked from the PR. An Important
  Security finding cannot be deferred.
- **Dismiss**: one line of reason. For a Security finding that reason goes in
  the PR, so a false positive is cleared on the record.

**Fix it at the source.** `review-change` now names repeated findings itself
and proposes a home for each (a lint rule or test first, then a hook, then
`REVIEW.md`, then `CLAUDE.md`). Give it what it needs to see the repeat: pass
the `Review round` entries of this slice and of past slices along with the
findings. On the user's yes, make the rule as its own journaled step. A new
lint rule, test, or hook is run against the offending code and seen failing
before it counts; journal that as a `Red proof` entry.

Journal one `Review round N` entry with the head sha it reviewed as
`Reviewed: <sha>` and its depth, listing every finding, its tag, and its disposition.
Then regenerate the PR body with the `pr` skill so its journal and review
sections include the round, and update it with `gh pr edit <n> --body-file <file>`. If waiting on a
human reviewer, run `pair-checkpoint` and stop; `/pair` resumes here later.
Done when every finding has a disposition and every fix is pushed. If this
round pushed fixes and fewer than three rounds have run, go back to 4;
otherwise go to 6.

## 6. Close out and merge

1. **Close-out commit**, so `main` receives the finished memory bank with the
   merge: slice `status: merging` with its `pr`, roadmap row `merging` with
   the PR number, `STATE.md` with `Phase: merging`, and `Next step` naming
   the next roadmap piece if one is agreed. Commit as
   `chore(pairing): close slice NNNN` and push. `merging` stays honest if the
   merge is delayed; once the PR shows merged, every skill reads it as
   shipped, and the next `pair-slice` records it as `merged`. If fixes land
   after this commit, keep it; the state is still true.
2. Wait for checks: `gh pr checks <n> --watch` when CI exists.
3. **Security gate.** Read the journal's `Review round` entries. If any
   Important Security finding is neither fixed nor dismissed with a reason,
   stop and go back to 5. No yes in chat overrides this; dismissing it with a
   reason does. If the security axis did not run at all, say so before asking.
4. **Ask, explicitly**: "Merge #N into main with <strategy>?" Merge only on a
   clear yes in chat, and only if the agreement lets the agent merge;
   otherwise hand the user the command.
5. `gh pr merge <n> --delete-branch` with `--squash`, `--merge`, or
   `--rebase` for the agreement's squash, merge commit, or rebase. For
   squash or merge, add `--subject "<PR title> (#<n>)"` so the commit on
   `main` points at the PR, whose body keeps the full rationale.

Done when the PR shows merged.

## 7. Wrap

`git checkout <default> && git pull --ff-only`, delete the local branch if it
remains, and confirm `STATE.md` on the default branch shows `Phase: merging`
for this slice. If the close-out commit was missed, nothing breaks: the next
`pair-slice` reconciles the memory bank from the PR state in its first commit.
Never commit to `main`. Tell the user in two lines: what merged, and the
next piece from `ROADMAP.md`, with `/clear` then `/pair-slice` (or `/pair`).

## Rules

- **The journal is the source of the PR body.** If the PR needs a reason the
  journal lacks, add the journal entry first, then the PR line.
- **Every claim has evidence**: a run, a commit, or a link. The proof record
  holds the evidence for acceptance, and both check scripts pass before
  review.
- **Merging and opening PRs need a yes in chat.** Each time, not once per
  session.
- **Never commit to the default branch**, and never force-push it.
- **Review findings are dispositioned, not argued.** Fix, defer, or dismiss
  with a reason; the user decides.
- **Review converges.** Three rounds at most, each after the first reviewing
  only the new diff, and no finding reported twice.
- **An open Security finding blocks the merge.** Fix it or dismiss it with a
  reason on the record.
