---
name: seed-eu-terms
description: >-
  Term Sheet Reader. Reads a SAFE or a term sheet in plain English, does the
  dilution math and flags the clauses to ask a lawyer about. Works out what a
  post-money SAFE owns at its cap and what it converts into at a priced round
  (cap price vs discount price, whichever is lower), builds a priced round's
  cap table with the option-pool shuffle (price per share, new shares, the
  pool top-up, the effective pre-money, everyone's dilution), and scans a
  pasted term sheet for the traps: liquidation preference over 1x,
  participating preferred, full ratchet, redemption, cumulative dividends,
  board control, operating vetoes, pay-to-play, drag-along, long no-shops,
  exploding deadlines, founder vesting resets, super pro rata and MFN, each
  with a severity and a question for the lawyer. Not legal advice. Writes
  seed/terms/ with --write. Use when the user says "read this term sheet",
  "is this a good deal", "what does this SAFE mean", "how much do I own
  after", "how much dilution", "what's the option pool shuffle", "what is a
  post-money cap", "any red flags in this", or when an investor sends terms
  after a /seed-eu-closer call.
argument-hint: "[safe | round | instruments | scan FILE]"
---

# seed-eu-terms

The Term Sheet Reader is for the day an investor says yes and sends paper.
It does two jobs. First the arithmetic: what a SAFE really owns, what a
priced round does to the cap table, and how much of "the valuation" is
quietly paid by the founders through a bigger option pool. Then the reading:
it walks through the document and flags the clauses founders most often
regret, in plain words, with the exact question to put to a lawyer.

**Not legal advice, and not investment advice.** It is arithmetic and a
keyword reader. A startup lawyer should read every document before the user
signs anything, and the scanner only flags clauses it knows.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/terms.py" safe --investment 500k --cap 10m                      # 5.00% at the cap
python3 "${CLAUDE_SKILL_DIR}/terms.py" instruments                                          # the instruments the engine knows
python3 "${CLAUDE_SKILL_DIR}/terms.py" safe --investment 500k --cap 10m --other 1m@10m       # the whole SAFE round
python3 "${CLAUDE_SKILL_DIR}/terms.py" safe --investment 500k --cap 10m --discount 20 --round-pre 24m --round-raise 6m --pool 10
python3 "${CLAUDE_SKILL_DIR}/terms.py" round --pre 6m --raise 1.5m --pool 10 --shares 7000000
python3 "${CLAUDE_SKILL_DIR}/terms.py" round --pre 24m --raise 6m --pool 10 --cap-table seed/terms/cap-table.json
python3 "${CLAUDE_SKILL_DIR}/terms.py" scan term-sheet.txt                                  # exit 3 = a high flag
```

Amounts: `500k`, `1.5m`, `1,500,000`. Percentages: `20` or `20%`. A SAFE:
`[name=]investment[@cap][:discount]`, like `Northlight=500k@10m` or
`250k@8m:20`. Add `--write` to save `seed/terms/safe.json`,
`seed/terms/round.json` or `seed/terms/scan-<name>.md`; `--json` on scan.

## What it reads and writes

| file | what |
| --- | --- |
| a term sheet or SAFE as text | for `scan`: paste the PDF's text into a .txt file first |
| `--cap-table FILE.json` | optional: `{"holders": [{"name", "shares"}], "pool_unissued", "safes": [{"name", "investment", "cap", "discount"}]}` |
| `seed/terms/safe.json`, `round.json` | with `--write`: every input and every number shown |
| `seed/terms/scan-<name>.md` | with `--write`: the flags, the excerpts and the questions |

## The method

- **Post-money SAFE (US form)**, instrument id `safe-post-us`: a generic instrument, owned by no
  country (Y Combinator's standard form). The country packs add their own instruments to the
  same engine; `instruments` lists them (`--country cc`, or the country in `config.json`).
- **Country instruments** come from the packs (`seed-eu-core`), id `<cc>-<entry id>`. They are
  descriptive: each shows its source and a summary, and the terms are set by the contract. The
  engine has conversion math only for `safe-post-us`, so `safe` and `round` with a country
  instrument stop with exit 2. The fr pack has no verified instrument for now.
  Ownership at the cap =
  investment / post-money cap. It converts at the lower of the cap price
  (cap / company capitalization: every share, option, the unissued pool and
  all converting SAFEs, but not the new money or a pool top-up made for the
  round) and the discount price (the round price x (1 - discount)). With
  post-money caps, every extra SAFE dilutes the founders, not the other SAFE
  holders.
- **Priced round.** Price per share = pre-money / fully diluted pre-money
  shares, where that count already includes the converted SAFEs and the new
  pool. The pool target is the unissued pool as a share of the post-money
  count. That is the option-pool shuffle: the pool is carved out before the
  money comes in, so only existing holders pay for it. The tool prints the
  effective pre-money (pre-money minus the pool top-up at the round price).
- The math is exact (fractions), shares are rounded down to whole shares at
  the end. Real documents round the price first; expect a few shares of drift.
- **The scanner** splits the text into clauses and flags, by rules: a
  liquidation preference over 1x, participating preferred (capped or not),
  full-ratchet or narrow-based anti-dilution, redemption rights, cumulative
  dividends, investor control of the board (it counts the seats), protective
  provisions that reach into the budget, hiring or debt, pay-to-play, a
  drag-along the preferred alone can trigger, a no-shop over 30 days (60 or
  more is high), a deadline of 48 hours or less, a founder vesting reset,
  super pro rata, MFN, and a new pool counted in the pre-money. Severity is
  high (push back), medium (understand it, likely negotiate) or low (common,
  know it). The standard versions (1x non-participating, broad-based weighted
  average, no redemption, founder board majority, a 30-day no-shop) are listed
  as standard.

## Steps

1. Ask for the document and the numbers (the raise, the valuation or cap,
   the pool, the current shares). For a PDF, extract the text into a .txt.
2. `terms.py scan FILE`. Read every flag back in plain words: what it means,
   then the question for the lawyer. Never tell the user a clause is fine to
   sign; say what is standard and what is not.
3. Run the math: `safe` for a SAFE (with `--other` for the rest of the round),
   `round` for a priced round. Show the founders' percentage before and after
   and the effective pre-money. Try the counter-offer too (a smaller pool, a
   higher cap) so the user sees what each ask is worth.
4. Write the questions into a short list for the lawyer. Recommend a startup
   lawyer before signing, every time.
5. Hand off: /seed-eu-dataroom for the confirmatory diligence that follows a
   signed term sheet (`share-list --stage after`), and /seed-eu-updates to keep
   the other investors posted.

## Example: the reel

Lumeo Labs (fictional, Italy) raises its 1,500,000 seed. As post-money SAFEs
at an illustrative 10,000,000 cap, `safe --investment 500k --cap 10m --name
Northlight --other 1m@10m` prints:

```
Post-money SAFE: 500.000 € at a 10.000.000 € post-money cap
  At the cap: 500.000 € / 10.000.000 € = 5.00% of the company when it converts, before the next round's new money and any new option pool dilute everyone.
All SAFEs together: 1.500.000 € for 15.00%:
  Northlight     500.000 € at 10.000.000 € = 5.00%
  SAFE           1.000.000 € at 10.000.000 € = 10.00%
Existing holders keep 85.00% of the company (from 100.00%) once they convert.
With post-money caps each SAFE's percentage is fixed, so every SAFE you add dilutes you, not the other SAFE holders.
Not legal advice and not investment advice: a startup lawyer should read the documents before you sign. The numbers are only as good as the inputs.
```

Priced instead, at 6,000,000 pre-money with a 10% pool: `round --pre 6m
--raise 1.5m --pool 10 --shares 7000000` prints:

```
Priced round: 1.500.000 € of new money at 6.000.000 € pre-money (7.500.000 € post-money)
  Price per share  0,7500 €  (6.000.000 € / 8,000,000 fully diluted pre-money shares)
  New shares       2,000,000 for the new investors (20.00% of the company after)
  Option pool      1,000,000 new shares, so the unissued pool is 10.00% after the round

                                         before                    after         
  Founders and existing holders       7,000,000  100.00%       7,000,000   70.00%
  Option pool (unissued)                      0    0.00%       1,000,000   10.00%
  New investors                               -        -       2,000,000   20.00%
  Total                               7,000,000  100.00%      10,000,000  100.00%

The option-pool shuffle: the new pool is counted in the pre-money, so its 1,000,000 shares (750.000 € at the round price) come out of the existing holders' side, not the new investors'. Effective pre-money: 6.000.000 € - 750.000 € = 5.250.000 €.
Ask for the pool to be sized to a real 18-month hiring plan, not a round number.
Existing holders go from 100.00% to 70.00% (diluted by 30.00% of what they had).
Not legal advice and not investment advice: a startup lawyer should read the documents before you sign. The numbers are only as good as the inputs.
```

A tough (synthetic) term sheet with a 2x participating preference, a full
ratchet, investor board control, a 60-day no-shop and a 48-hour deadline comes
back with 11 high flags; the founder-friendly version comes back with standard
terms and two low notes.

## What it never does

- Never says "sign it", never calls a term sheet good or bad overall.
- Never presents its math as the official cap table: the company's lawyer and
  cap-table records are the source of truth.
- Never treats a clause it did not flag as safe. Not legal advice; not
  investment advice.
