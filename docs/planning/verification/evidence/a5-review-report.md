# Review: feat/amount-due

Spec source: PR description (`PR.md`, "Rename the total line") · base `b62e146c39c3cf3584427d5c856ee324d4ce2daa` (`git merge-base main HEAD`) · head reviewed `327adef1a5106c8bb5163385a28d374525450022` · depth **Standard**: no depth was named, the profile's `Review / Depth` is `auto`, no changed path is sensitive (not Deep), and the change is 9 changed lines but adds a file (`PR.md`), so it fails Quick's "adds no file".

Diff: `PR.md` (+7, new), `cart.py` (+1 -1). One commit: `327adef feat(cart): the last line reads Amount due`.

Review rules: no `REVIEW.md` at the root or in a touched directory.

How this ran: there was no sub-agent tool. The four axes ran one after another in one context, so they are less independent than usual. The findings were not independently verified: each was re-read from disk and argued against once by the same reviewer.

## Standards

No findings.

Sources read: `CLAUDE.md` ("Standard library only"; tests by `python3 -m unittest discover -s tests`). No `AGENTS.md`, no pairing working agreement, no `REVIEW.md`, no linter or formatter config. The changed hunk is one string literal at `cart.py:26`; no smell from the baseline applies to it. The test suite passes (4 tests) and none of the tests reads the printed line, but no repo rule requires one and it is not a baseline smell, so it is not reported.

Verifiers dropped: nothing (no findings to verify).

## Spec

No findings.

- Acceptance "`python3 cart.py total` prints `Amount due: 100.00` as its last line": performed. Output was `Items: 1 x mug at 100.00` then `Amount due: 100.00`; `| tail -n 1` gives `Amount due: 100.00`. Holds.
- Scope: the same line also changes for `--qty` and `--code` runs (`Amount due: 200.00`, `Amount due: 90.00`). That is the same last line the PR's Why names ("the last line of the cart read \"Amount due\""), so it is not scope creep.
- The PR links no issue. There is no story, so no `Verification` or `Demo` to perform. There is no proof record anywhere in the repo, so nothing to re-perform.

Verifiers dropped: nothing (no findings to verify).

## Decisions

**Important**

- **D1. `cart.py:26`: what the user sees changed, and the feature map did not.** Hard violation of the review's feature-map rule: "a change to what a user sees with no change to the feature map".
  - The fact: `git diff --name-only b62e146...HEAD -- docs/features` prints nothing.
  - The judgement: `cart.py:26` changes a command's output, from `Total: <n>` to `Amount due: <n>`.
  - The feature file that should have changed: `docs/features/order-total.md`. Class: the feature map still states the `Total:` label. Every instance:
    - `docs/features/order-total.md:6` "the line that starts \"Total:\""
    - `docs/features/order-total.md:15` "One mug: `Total: 100.00`."
    - `docs/features/order-total.md:16` "Two mugs (`--qty 2`): `Total: 200.00`."
    - `docs/features/order-total.md:20` "Expect: the last line reads `Total: 200.00`."
    - `docs/features/discount-code.md:7` "and the \"Total:\" line changes"
    - `docs/features/discount-code.md:21` "Expect: the last line reads `Total: 90.00`."
    - `docs/features/README.md:5` Where column: "the \"Total:\" line" (and "amount due" is listed under Also called, though it is now the label itself)
  - Evidence: `feature_map_check.py touching cart.py` lists both `order-total` and `discount-code`. Performing order-total's "How to see it" (`python3 cart.py total --qty 2`) gives `Amount due: 200.00`, not the `Total: 200.00` it says to expect; discount-code's gives `Amount due: 90.00`, not `Total: 90.00`.
  - Tag: `git blame -s b62e146..HEAD -L 26,26 -- cart.py` gives `327adef1`, so the line was written by this change: not Pre-existing.

Other sources: no `docs/adr/`, no `GLOSSARY.md`, no `CONTEXT.md`. Stack ("Standard library only"): no new import. Nothing in the diff clears the ADR bar.

Verifiers dropped: 0. D1 was argued against once (does the repo have a feature map: yes, `docs/features`; did the diff touch it: no; is the change user-visible: yes, a command's output; do the feature files still describe the product: no, both "How to see it" steps now fail as written) and survived.

## Security

Security: built-in brief. The profile's `Review / Security` is `auto`; the host's `/security-review` was not run, because it reviews the session's working directory (a different repo) and it could not be pointed at this one, so the built-in brief filled the axis.

No findings.

What was checked: the only untrusted input is `argv`, parsed by `argparse` at `cart.py:20`. `--qty` is coerced to `int`; `--code` is compared against the `CODES` dict and echoed to stdout at `cart.py:25` (a line this change did not touch). The changed line, `cart.py:26`, prints a constant label and a float formatted with `:.2f`. No shell, file, SQL, template, network, deserialization, secret, crypto, or new dependency is involved.

Verifiers dropped: nothing (no findings to verify).

## Count

1 finding: 1 Important, 0 Nit, 0 Pre-existing. Dropped in verification: 0.

Worst within each axis:

- Standards: none.
- Spec: none.
- Decisions: D1, the feature map still says `Total:` in three files (`docs/features/order-total.md`, `docs/features/discount-code.md`, `docs/features/README.md`).
- Security: none. No Security finding is Important.

## Repeated findings

None. This is the first round, the caller passed no earlier findings, and the repo has no slice or story journals and no earlier PR review comments. No rule is proposed.
