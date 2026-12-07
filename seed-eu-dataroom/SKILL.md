---
name: seed-eu-dataroom
description: >-
  Data Room Builder. Assembles the data room investors ask for and tells you
  what is missing. Lays out the nine standard folders (01 Company, 02 Pitch
  deck, 03 Financials, 04 Market, 05 Product, 06 Team, 07 Legal, 08 Cap table,
  09 Customers), checks the files against a 25-item checklist (present,
  missing, or stale by the date in the file name or its last change), writes
  seed/dataroom/INDEX.md describing every file, and lists what to share before
  a term sheet and what only after one. Flags what must never be in a data
  room: passwords, keys, ID documents, raw customer lists. It never uploads or
  shares anything. Use when the user says "build my data room", "what goes in
  a data room", "what am I missing for diligence", "the investor asked for
  the data room", "what can I share now", "make an index of my documents", or
  after a /seed-eu-closer call goes well or /seed-eu-terms reads a term sheet.
argument-hint: "[init | check | index | share-list]"
---

# seed-eu-dataroom

The Data Room Builder gets the documents in order before an investor asks
for them, so the answer to "can you send the data room?" is a link the same
day, not a week of digging. It sets up the standard folders, checks what is
there against the list investors work through, warns when a file is too old
to send (a cap table from last quarter, metrics from June), and writes an
index so the investor can find everything. It also keeps the sequence
straight: the deck and the model go out after a first meeting; the cap table,
contracts and bank statements wait for a signed term sheet.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/dataroom.py" init                        # the nine folders in seed/dataroom/
python3 "${CLAUDE_SKILL_DIR}/dataroom.py" check --today 2026-10-26    # present / missing / stale
python3 "${CLAUDE_SKILL_DIR}/dataroom.py" check --stage before        # only what goes out before a term sheet
python3 "${CLAUDE_SKILL_DIR}/dataroom.py" index                       # writes seed/dataroom/INDEX.md
python3 "${CLAUDE_SKILL_DIR}/dataroom.py" share-list --stage before   # what to send now, and what waits
```

Every command takes `--dir` (default `./seed`) and `--today`; `check` and
`share-list` take `--json`.

## What it reads and writes

| file | what |
| --- | --- |
| `seed/dataroom/01 Company/` ... `09 Customers/` | the folders `init` creates; the user (or Claude, on request) puts files in them |
| `seed/config.json` | the startup's name, for the index title (optional) |
| `seed/dataroom/INDEX.md` | written by `index`: every file, what it is, its date, size, and when to share it |

## The checklist

| folder | before a term sheet | after a signed term sheet |
| --- | --- | --- |
| 01 Company | one-pager (90 days), business plan (90) | |
| 02 Pitch deck | the deck as a PDF (90) | |
| 03 Financials | the 36-month model (60), use of funds (90) | historical P&L and balance sheet (45), bank statements (45) |
| 04 Market | market sizing (180), competitor analysis (90) | |
| 05 Product | a demo (90), traction and KPIs (45), roadmap (120) | |
| 06 Team | founder bios (365) | org chart and hiring plan (180), IP assignments |
| 07 Legal | | incorporation and bylaws, board consents, IP, material contracts |
| 08 Cap table | | the cap table (30), signed SAFEs and notes, the option plan |
| 09 Customers | testimonials and reviews (180) | references (180), waitlist, pilots and LOIs as counts (90) |

The number is how many days old a file can be before it is stale. A file
matches an item when its name has one of the item's keywords ("deck",
"cap table", "model" ...) and it sits in that item's folder. Its date is the
date in the name (`Cap table 2026-10-01.xlsx`, `Metrics 2026-10.pdf`) when
there is one, else the day it was last changed, read in UTC so the
computer's time zone never moves it.

## The checklist per country

`check`, `index` and `share-list` take `--country cc`. Without it the country is
`startup.country` in `<dir>/config.json`; with neither, the checklist is the
one above. In country mode the items come from that country's pack in
seed-eu-core: the company register extract, one tax-incentive evidence item
per incentive, and the signed investment instruments, each with its source
shown. The US-only wording (PIIA, CIIAA, SAFE, certificate of incorporation)
is replaced. An unknown country is an error. Labels come from the pack; this is not legal advice.

## Rules

- Files that look like a password, a key or token, a personal ID document,
  or a raw customer list are flagged "DO NOT SHARE" and left out of the index.
  Share counts of customers, never their names and emails.
- Files outside the nine folders are listed as loose; files the checklist
  does not know are listed as "other" (they still go in the index).
- Nothing is shared by this skill. The user picks the tool (Google Drive,
  Dropbox, DocSend, Notion) and who gets the link. Prefer one view-only link
  per investor; ask for an NDA before the "after" folders.

## Steps

1. `dataroom.py init`. Tell the user what goes in each folder.
2. Fill it from the pack: /seed-eu-deck's `seed/deck.html` printed to PDF into
   02 Pitch deck, /seed-eu-plan's `seed/plan.md` into 01 Company, /seed-eu-model's
   export into 03 Financials, /seed-eu-market and /seed-eu-scout's results into 04
   Market. The rest (legal, bank, cap table) comes from the user; ask, never
   invent a document.
3. `dataroom.py check`. Read back what is missing and what is stale, most
   urgent first (the stage the user is at). Remove anything flagged DO NOT
   SHARE before going further.
4. `dataroom.py index` once the "before" items are in.
5. `dataroom.py share-list --stage before` when an investor asks after a
   first call; `--stage after` once a term sheet is signed (/seed-eu-terms).
   The user shares the link themselves.

## Example: the reel

Lumeo Labs (fictional, Italy) right after `init`, with nothing filed yet.
`dataroom.py check --stage before` prints:

```
Lumeo Labs data room, 2026-12-07: 0 of 13 items present (before a term sheet).
01 Company
  MISSING One-pager / executive summary [before]
  MISSING Business plan [before]
  MISSING Company register extract (Registro Imprese (InfoCamere)) [before]
          source: https://www.registroimprese.it/
02 Pitch deck
  MISSING Pitch deck (PDF) [before]
03 Financials
  MISSING Financial model (36 months) [before]
  MISSING Use of funds [before]
04 Market
  MISSING Market sizing (TAM / SAM / SOM) [before]
  MISSING Competitor analysis [before]
05 Product
  MISSING Product demo (video, link or screenshots) [before]
  MISSING Traction and KPIs [before]
  MISSING Product roadmap [before]
06 Team
  MISSING Founder and team bios [before]
09 Customers
  MISSING Testimonials and reviews [before]
13 to fix: One-pager / executive summary missing; Business plan missing; Company register extract (Registro Imprese (InfoCamere)) missing; Pitch deck (PDF) missing; Financial model (36 months) missing; Use of funds missing; Market sizing (TAM / SAM / SOM) missing; Competitor analysis missing; Product demo (video, link or screenshots) missing; Traction and KPIs missing; Product roadmap missing; Founder and team bios missing; Testimonials and reviews missing.
```

The company register line comes from the Italy pack. File each item, remove
anything flagged DO NOT SHARE, run `index`, then `check` again. A stale item
is listed with its age and the limit in days.

## What it never does

- Never uploads, shares or emails a file, and never opens one's contents.
- Never creates a document to fill a gap: a missing item stays missing until
  the user provides it.
- Never promises that a complete data room gets a deal closed.
