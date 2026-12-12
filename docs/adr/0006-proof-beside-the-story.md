# 6. Proof lives beside the story, pinned by content, and there is no kernel verify skill

**Status:** accepted
**Date:** 2026-12-07

## Context

Stories could finish with green tests while the promised change did not work,
and nothing recorded what was observed. The verification work
([requirements](../planning/verification/requirements.md),
[design](../planning/verification/design.md)) adds a proof record per story.
Three choices in it are expensive to undo once repos have adopted it,
because every record already written follows them.

## Decision

1. **Proof lives in a sidecar file beside the story**, never inside it:
   `docs/planning/<slug>/proof/NN-MM.md`, with saved outputs in
   `proof/NN-MM/`. A pairing slice uses `docs/pairing/proof/NNNN.md`. The
   story carries a `**Proof:**` link. Local and tracker stories share this one
   format. The requirements proposed a `## Proof` section in the story file;
   the owner chose the sidecar to keep stories short and the scripts on one
   path.
2. **Evidence is pinned to a commit and to content.** `proof_check.py stamp`
   records the HEAD sha (marked `+dirty` when the tree has changes) and the
   git blob hash of every file the story changed since its base. A proof is
   stale when any of those hashes differs from the working tree. The script
   computes the file list; the agent never types it.
3. **There is no kernel skill named `verify`.** On Claude Code, a skill with
   that name installed globally would run before commits in every repo and
   replace the built-in `/verify`. A repo that wants one gets a project-level
   `.claude/skills/verify/SKILL.md` from `repo-setup`.

## Consequences

- Moving proof into stories later means rewriting every record. Moving it
  again is a migration, not an edit.
- A rebase does not invalidate proof, because content hashes survive it. An
  edit to any touched file does, even a comment, which costs a re-stamp.
- Staleness is checked only while a story is open. A merged story's record is
  history; the feature file's status line is the living claim.
- A story kept in a tracker stays there. Only its acceptance lines are saved
  beside the record, so the check has something to count rows against; if the
  issue changes, the record must be stamped again by hand.
- `verify` remains free for each repo to define for itself.
