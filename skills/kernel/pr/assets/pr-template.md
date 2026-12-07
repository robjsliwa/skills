# PR body template

Built from the journal (a pairing slice's or a story's), the ADRs, and the
diff, by the `pr` skill. Brief prose, no preamble, the glossary's domain
language throughout. Remove a section that has nothing to say rather than
writing "n/a", except `Testing`, `Risk`, and `How to revert`, which every PR
carries. The `Summary` visual is one Mermaid diagram of what the change
did, its type picked from the table in the `pr` skill (a sequence when the
interaction changed, before/after when the structure did, a state diagram
for a lifecycle, and so on), drawn per the `visualize` skill's notation and
validated before it goes in the body.

Title: `<type>(<scope>): <what this change makes true>` per the repo's
commit convention (the working agreement or `CLAUDE.md`), e.g. `feat(invoice): totals in cents with half-even rounding`.

```markdown
## Why

<One to three sentences: the piece of the spec this serves, the problem it
solves, in the user's words where possible.>

Slice: `docs/pairing/slices/0003-invoice-totals.md` · Source: S1 §3.2
<or> Story: `docs/planning/invoicing/stories/01-02-owner-sees-totals.md`

## Summary

<one Mermaid diagram of the type that fits the change, e.g. a
sequenceDiagram with the new hop in a `rect`, or before/after subgraphs,
then one caption sentence saying what changed. Or one line saying why there
is no diagram.>

## What changed

Grouped by concern, not by file. One row per concern.

| Concern | What | Why | How |
|---|---|---|---|
| Totals | `Invoice.Total()` returns integer cents | the spec's example only matches exact arithmetic | sums sub-cent amounts, rounds once (`invoice/total.go`) |
| Validation | negative quantities rejected | S1 §3.2 rule 4 | `NewLine` returns `ErrNegativeQuantity` (`invoice/line.go`) |

## Rationale journal

The path we took, condensed from the slice journal, oldest first. Keep the
dead ends: they answer "why didn't you just...". In pairing, the mode shows
who wrote it; in tdd, the entry names the task.

1. **Line total as integer cents** (driver). Chose cents over float64 to make
   rounding explicit. 3f2a91c
2. **Rounding per line, abandoned** (navigator). Drifted a cent on the spec's
   example; moved rounding to the invoice total. See ADR 0004. 7b10e2d
3. **Debug: flaky table test.** Map iteration order; hypothesis held on the
   first try; sorted the fixture keys. 91ac4f0
4. **Review round 1.** D1 fixed (renamed `Amount` to `Subtotal` per the
   glossary); S2 deferred to the roadmap.

Full journal: the slice or story file above.

## Decisions

- ADR 0004 (new): round half-even, once, at the invoice level.
- Glossary: added **Subtotal**; **Amount** is now an _Avoid_ word.
- Drift: S1 §3.2 says half-up; we chose half-even (ADR 0004). <Spec updated
  in this PR | not yet, tracked in ROADMAP>.

## Testing

Copied from the proof record (`docs/planning/invoicing/proof/01-02.md`), one
row per acceptance line. `not run` rows stay, with their reason.

| # | Acceptance | Check performed | Expected | Observed |
|---|---|---|---|---|
| A1 | A three-line invoice totals to the sum of its lines | `invoice show examples/s1-3-2.json` | `Total 10.00` | `Total 10.00` |
| A2 | Halves round to even | `invoice show examples/halves.json` | `Total 10.00` | `Total 10.00` |
| A3 | The total prints on the PDF | open the PDF from the mail client | `Total 10.00` | not run: needs a mail client. Step: send the invoice to yourself, open the PDF, expect Total 10.00 |

- Proof stamped on <sha>. `proof_check.py`: `checked 6 stories, 2 covered, 1 not run rows, 0 failures`.
- Red proof: `TestTotal/halves` got 1001, want 1000 without the fix; passes with it.
- Full check: `make check` green on <sha>.
- **Would not catch:** rounding against the live payment provider (tested
  with a fake); invoices in currencies other than USD.

With no proof record, the first line reads `No proof record`, followed only by
the commands that actually ran and what they returned.

## Review

| Finding | Axis | Tag | Disposition |
|---|---|---|---|
| D1 `Amount` conflicts with glossary | Decisions | Important | fixed, 5d2e8aa |
| S2 `total.go` exceeds 60 lines | Standards | Nit | deferred, ROADMAP |
| X1 unsigned webhook accepted | Security | Important | dismissed: signature checked at the gateway, `infra/gateway.tf:41` |
| S3 stale cache key in `cart.go` | Standards | Pre-existing | deferred, ROADMAP |

Depth: standard. Rounds: 2. Verifiers dropped 3 findings.

## Risk

**Door:** <one-way | two-way>. <What would be hard to undo, if anything:
migrations, public API, data written.>
**Blast radius:** <one word>. <Who or what notices if this is wrong, and how
they would notice.>

## How to revert

<The exact steps: usually `git revert <merge sha>`, then anything a revert
alone does not undo, such as a migration to roll back, a flag to flip, or data
already written. If it cannot be fully undone, say what stays.>

## Follow-ups

- <Parked and deferred items, each now a ROADMAP row.>
```

The working agreement's or profile's PR footer, if one is named, goes after the last section.
