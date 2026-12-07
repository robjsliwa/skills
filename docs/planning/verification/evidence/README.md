# Evidence for phases 2 to 4

Phases 2 to 4 were built straight from the design, with no stories, so they
have no proof records. These are the saved outputs for the acceptance
criteria those phases carry. They are not checked by `proof_check.py`.

| Criterion | What was done | File |
|---|---|---|
| A4 | A fresh agent re-ran `repo-setup` in a scratch repo with phase 1 done and a phase 2 story in progress | `a4-adoption-checks.txt`, `a4-story-hashes-before.txt`, `a4-story-hashes-after.txt` |
| A5 | A fresh agent ran `review-change` on a label change with no map diff | `a5-review-report.md` |
| A6 | A fresh agent ran `diagnose` on a seeded bug | `a6-diagnose-notes.md`, `a6-red-proof.txt` |
| A7 | The README's commands, run as written in a scratch repo | `a7-readme-commands.txt` |
| A9 | Tests for `feature_map_check.py` and the parity test, seen failing | `feature-map-tests-red-first-run.txt`, `parity-tests-red-by-mutation.txt` |
| Review rounds 1 to 3 | Tests for the review findings, seen failing before the fixes | `review-round-1-tests-red-first-run.txt`, `review-round-2-tests-red-first-run.txt`, `review-round-3-tests-red-first-run.txt` |

`after-review-tests-red.txt` holds the failing runs for three gaps found after
round 3 (a dangling symlink, renamed files, an ambiguous short sha), and
`set-base-tests-red.txt` those for how `stamp` treats a story's or slice's
base. `letter-case-tests-red.txt` is the failing run for a proof link typed in
another letter case on a case-insensitive disk.

A5 was run before the Quick-depth map check was added; its report explains
why the finding only fired at Standard depth, which is what prompted that
change. It has not been re-run at Quick depth.
