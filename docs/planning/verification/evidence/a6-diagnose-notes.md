# PR notes

### 2026-12-07 Red proof: voucher (discount code) not applied when buying two mugs
**What:** `test_Total_ValidCodeWithTwoMugs_TakesTenPercentOffBoth` fails without the fix.
**Why:** the regression test must be able to catch this bug coming back.
**How:** `git stash push cart.py` (takes the fix out, leaves the new test), ran
`python3 -m unittest discover -s tests`, then `git stash pop`.
**Evidence:**
```text
FAIL: test_Total_ValidCodeWithTwoMugs_TakesTenPercentOffBoth (test_cart.DiscountTests.test_Total_ValidCodeWithTwoMugs_TakesTenPercentOffBoth)
    self.assertEqual(cart.total(2, "SAVE10"), 180.00)
AssertionError: 200.0 != 180.0
Ran 5 tests in 0.000s
FAILED (failures=1)
```
**Considered:** asserting on the CLI's "Total:" line through `cart.main` (same
signal, but needs stdout capture; `cart.total` is the public function the
existing tests already use and where the bug is cheapest to describe).

### 2026-12-07 Debug: "the voucher thing is broken when I buy two mugs"
**Feature:** Discount code (`docs/features/discount-code.md`; "voucher" is in the
index's Also called column). Lives at `python3 cart.py total --code <CODE>`,
code in `cart.py` (`total`, `CODES`).
**Loop:** scratch `loop.sh` (deleted): ran `python3 cart.py total --qty 2 --code SAVE10`
and compared the last line with `Total: 180.00`; exit 1 on mismatch. Red output:
```text
qty=2 code=SAVE10 expected: Total: 180.00
qty=2 code=SAVE10 got:      Total: 200.00
RED
```
**Minimal repro:** `cart.total(2, "SAVE10")` returns `200.0`, expected `180.0`.
Cuts: qty 1 goes green (90.00); qty 3 stays red (300.00, not 270.00); dropping the
code leaves nothing to observe (200.00 is right); dropping the CLI stays red.
**Hypotheses:**
1. *`total()` skips the discount branch when qty is not 1.* Predicted: for qty 2
   the code is found in `CODES` but the branch is not entered. Observed (tagged
   log lines, since removed): `qty=2 code='SAVE10' in_codes=True qty_is_1=False
   amount_before=200.0`, no "discount branch taken", `amount_after=200.0`; for
   qty 1 the branch is taken and `amount_after=90.0`. **Confirmed.**
2. *The discount is applied but the arithmetic loses it for more than one item.*
   Predicted: branch entered, `amount_after` not 180. Killed by the same run: the
   branch is never entered.
3. *The CLI drops `--code` when `--qty` is given.* Killed in minimisation, before
   instrumenting: calling `cart.total(2, "SAVE10")` directly is still wrong, and
   the log shows `code='SAVE10'` arriving.
**Cause:** the guard `if code in CODES and qty == 1:` in `cart.total`. The CLI
still printed "SAVE10 applied", so the user saw a code accepted and not applied.
**Fix:** the guard is now `if code in CODES:`; the percentage comes off the whole
amount. Loop green (180.00; also 270.00 for three, 90.00 for one), fast tests 5/5.
**Open question, not asked:** `qty == 1` reads like a deliberate "single item
only" rule. Nothing in the repo states one, and the feature file says a valid
code makes "the total 10 percent lower" with no limit, so it was treated as a
bug. If the limit was intended, the fix is wrong and the "applied" line is the bug.
**Feature file:** "How to see it" performed again with the fix in
(`Total: 90.00`); what the user sees is as written, so the file is unchanged
and its status is still `unverified`.
