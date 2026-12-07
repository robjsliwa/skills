# Feature map format

```text
docs/features/            the profile's Docs / Features path
  README.md               the index: one row per feature
  discount-box.md         one file per feature, named by its slug
  order-total.md
```

A slug is the file name without `.md`: lowercase, hyphens, taken from the
feature's name. Stories refer to features by slug.

## The index

```markdown
# Features

| Feature | Where | Also called |
|---|---|---|
| [Discount box](discount-box.md) | `/cart`, "Discount code" | coupon, promo code, voucher |
| [Order total](order-total.md) | `/cart`, "Total" at the bottom | sum, amount due |
```

- **Feature** links to the file. Every row links to a file that exists, and
  every feature file has a row.
- **Where** is the short version: the route, screen, command, or endpoint, and
  the label a person would recognise.
- **Also called** holds the words people actually use for it. This column is
  what lets "the coupon thing" find the Discount box. Add to it whenever a
  request used a word that was not there.

Status is not repeated in the index, so the index cannot drift from the files.

## The feature file

```markdown
# Discount box

**Status:** verified 9c41e07
**Stories:** 01-02, 02-05

## Where
Route `/cart`, the field labelled "Discount code" under the order total, and
the "Apply" button beside it.

## Code
- `web/templates/cart.html` (the field and its error text)
- `src/shop/discount.py` (`apply_code`)

## Setup
`make seed` creates the cart `demo` with one item at 100.00 and the code
`SAVE10`.

## What the user sees
- A valid code: the total drops to 90.00 and "SAVE10 applied" shows under it.
- An unknown code: "That code isn't valid" in red; the total is unchanged.
- An expired code: "SAVE10 expired on 1 Dec"; the total is unchanged.

## How to see it
1. Run `make run`, then `make seed`.
2. Open `http://localhost:8080/cart/demo`.
3. Type `SAVE10` in "Discount code" and press "Apply".
4. Expect: the total reads `90.00`.
```

| Part | Required | Holds |
|---|---|---|
| `# <Name>` | yes | the name a user would use, in glossary words |
| `**Status:**` | yes | `verified <sha>` or `unverified: <reason>` |
| `**Stories:**` | no | the stories that built or changed it, for a reader |
| `## Where` | yes | the route, screen, command, or endpoint, with the visible labels quoted |
| `## Code` | yes | the paths behind it, one per list item, the path first in backticks. A file, a folder, or a glob |
| `## Setup` | yes | seed data, flags, accounts, or "none" |
| `## What the user sees` | yes | each outcome, unhappy paths included, with exact text and values |
| `## How to see it` | yes | numbered steps a person or an agent can perform, at least one saying what to expect |

The five sections appear in that order. Other `##` sections may follow them.

## Status

- `verified 9c41e07`: someone performed "How to see it" on that commit and saw
  what the file says. Written by the builder after the story's proof passes,
  with the commit the proof was stamped on, or at a phase close. Only for a
  feature whose steps were actually performed. `verified 9c41e07+dirty` means
  on that commit plus uncommitted work; refresh it once the work is
  committed.
- `unverified: <reason>`: nobody has, or it stopped being true. Reasons seen
  in practice: `backfilled from 01-02, 01-04`, `new, not yet performed`,
  `conflicting stories 01-02, 02-05`, `demo failed 2026-12-07, see diagnose`.

A feature a story touches goes back to `unverified: changed by <story id>`
until that story's proof passes, then to `verified <sha>`.

## Stories and slices

A story header line, a pairing slice's front matter key, and a story with
nothing a user can see:

```markdown
**Features:** discount-box, order-total
```

```yaml
features: discount-box
```

```markdown
**Features:** none (spike, nothing to see)
```

Written with the story by `to-story`, `light`, or `pair-slice`. A story may
name a feature with no file yet while it is `ready`; the builder creates the
file. Once the story is past `ready` (a slice: `shipping` or later), every
name must have a file.

## What the check enforces

`feature_map_check.py` prints one line per problem and a summary, and exits 1
on any problem.

| Line | Means |
|---|---|
| `FAIL index: "Order total" points at a missing file: order-total.md` | a dead index row |
| `FAIL index: docs/features/README.md is missing` | feature files with no index |
| `FAIL order-total: not in the index` | a feature file with no row |
| `FAIL discount-box: no title` | no `# Name` heading |
| `FAIL discount-box: bad status line` | not `verified <sha>` or `unverified: <reason>` |
| `FAIL discount-box: missing section "Setup"` | a required section is absent |
| `FAIL discount-box: sections out of order` | the five are all there, in another order |
| `FAIL discount-box: How to see it has no numbered step` | prose where steps should be |
| `FAIL 02-04: no Features line` | a covered story or slice without one |
| `FAIL 02-04: Features none needs a reason` | `none` without `(<reason>)` |
| `FAIL 02-04: names a missing feature: gift-cards` | past `ready`, and the file does not exist |

The summary reads `checked 14 features, 9 stories covered, 0 failures`. Exit
codes: 0 pass, 1 a check failed, 2 cannot run.

Which stories are covered comes from the profile's `## Proof` section, shared
with the `prove` skill's check: `Since:` is the adoption baseline and
`Exempt:` skips single stories. With no `Since:` line the script prints a
notice and exits 0.

## touching

```text
$ python3 docs/agents/checks/feature_map_check.py touching src/shop/discount.py web/static/site.css
discount-box  docs/features/discount-box.md  (src/shop/discount.py)
order-total  docs/features/order-total.md  (web/static/site.css)
$ python3 docs/agents/checks/feature_map_check.py touching --record docs/planning/shop/proof/01-02.md
discount-box  docs/features/discount-box.md  (src/shop/discount.py, web/templates/cart.html)
```

A path matches a `Code` entry when it is that file, sits under that folder, or
fits that glob. It prints `no feature lists these files` when nothing matches,
and always exits 0.
