# Agent profile

## Tracker
Kind: github
Notes: stories are GitHub issues in robjsliwa/skills, never files in the repo
  Create: gh issue create --title "<title>" --body-file <story.md>
  State:  an open issue is ready or in progress; closed is done. The repo has no triage labels yet.
  Close:  "Closes #<n>" in the PR body, or gh issue close <n> --comment "Done in #<pr>"
  Blocked by: "Blocked by #<m>" in the story's header lines
  Journal: a comment on the issue
  Proof: gh issue view <n> --json title,body --jq '"# " + .title + "\n\n" + .body' > <temp file>, then
          proof_check.py stamp <slug>/<n> --acceptance-from <temp file> --base <sha>
          (only the acceptance lines are saved in the repo)
Labels: ready-for-agent, in-progress, done

## Docs
Planning: docs/planning
ADRs: docs/adr
Features: docs/features
Inventory: off

## Commands
Fast tests: python3 -m unittest discover -s tests
Full check: python3 scripts/check-skills.py && python3 -m unittest discover -s tests
Run the app: none   # this repo ships skills; a story's Demo is a walk-through in a scratch repo

## Diagrams
Validate: npx -y @mermaid-js/mermaid-cli
Viewer port: 4178

## Review
Security: auto
Depth: auto

## Proof
Since: all   # stories live in GitHub issues; a proof record is docs/planning/<slug>/proof/<issue>.md
Exempt:
Check: python3 skills/kernel/feature-map/scripts/feature_map_check.py && python3 skills/kernel/prove/scripts/proof_check.py
CLI: the command and the asserted line of its output
Library: the test's result line, or the asserted line a walk-through in a scratch repo saved
