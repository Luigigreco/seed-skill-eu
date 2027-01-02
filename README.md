# The Seed skill, European edition

11 Claude skills that help a founder prepare a seed round: competitor research, investor matching, a business plan, a pitch deck and a closer that drafts your investor emails.

Free, MIT, no signup, no API key. The tools are plain Python that read free
public data (public app search and review feeds, SEC EDGAR) and do
the arithmetic. Everything they write lands in a `seed/` folder in your
project, so every skill picks up where the last one stopped.

One finds the weak points of your competitors, straight from their own
one-star reviews. Another researches the best investors for your idea, from
public sources, and ranks them by fit with the reasons and the links. Then one
turns your idea into a business plan, and another turns the plan into a pitch
deck.

Then there is the Closer. It prepares a personalised draft email for each
investor on your list and sends nothing on its own. It keeps track of every
conversation, sorts the replies, and prepares follow-up drafts and calendar
invites for you to review.

**Nothing leaves your inbox until you say yes.** The Closer only drafts. Claude
sends through your own Gmail connector only after you approve the batch, with
a daily cap, an opt-out line in every email, and a thread that stops for good
on a "no".

## Install

Paste this into Claude:

```
https://github.com/Luigigreco/seed-skill-eu

install skill
```

Or as a plugin, in Claude Code:

```
/plugin marketplace add Luigigreco/seed-skill-eu
/plugin install seed-skill-eu@seed-skill-eu
```

Claude Code namespaces plugin skills, so installed as a plugin they show up as
`/seed-skill-eu:seed-eu-scout` and so on. Copy the folders instead if you want plain
`/seed-eu-scout`:

```bash
git clone https://github.com/Luigigreco/seed-skill-eu.git
cp -r seed-skill-eu/seed-eu-* ~/.claude/skills/
```

Project-local instead of global: copy the same folders into your repo's
`.claude/skills/`. No Claude Code at all? Paste any single `SKILL.md` at the
top of a chat and it runs as a mode. You lose the Python tools, but the method
works.

The tools need Python 3.8 or newer. Nothing to pip install. The investor
finder's SEC search asks you to identify yourself, as the SEC requires: put
your name and email in `seed/config.json` (`"sec_user_agent": "Your Name
you@example.com"`) or in the `SEC_USER_AGENT` environment variable.

To send email and book calls, connect Gmail and Google Calendar in Claude
(Customize, Connectors) and set their send tools to "Needs approval".

## The eleven

| command | job | what it does |
| --- | --- | --- |
| `/seed-eu-scout` | Competitor Scout | Finds the weak points of your competitors: reads up to 500 of each rival app's latest public app reviews and counts the themes in the one- and two-star ones. |
| `/seed-eu-investors` | Investor Finder | Researches the best investors for your idea from public sources and SEC Form D filings, then ranks them by fit with the reasons and the links. |
| `/seed-eu-plan` | Business Planner | Turns your idea into a business plan: the nine sections, with the unit economics worked out and every number cross-checked. |
| `/seed-eu-deck` | Pitch Deck Designer | Turns the plan into a 10-slide pitch deck, one self-contained file you can present or print to PDF. |
| `/seed-eu-closer` | The Closer | Prepares personalised draft emails to investors and sends nothing on its own; tracks the conversations, drafts follow-ups and prepares calendar invites. |
| `/seed-eu-market` | Market Sizer | Sizes your market top-down and bottom-up, TAM, SAM and SOM, with a source on every input. |
| `/seed-eu-model` | Financial Modeler | Builds the 36-month model: revenue, burn, runway, the month you break even and where the money goes. |
| `/seed-eu-coach` | Pitch Coach | Drills you on the hard questions this investor will ask, tailored to your numbers and your competitors. |
| `/seed-eu-terms` | Term Sheet Reader | Reads a SAFE or a term sheet in plain English, does the dilution math and flags the clauses to ask a lawyer about. |
| `/seed-eu-dataroom` | Data Room Builder | Builds the data room investors ask for and tells you what is missing. |
| `/seed-eu-updates` | Investor Updates | Writes the monthly update that keeps investors, and the ones who said "not now", warm. |

## How to use it

Everything lands in a `seed/` folder in your project, and each skill reads
what the last one wrote:

```
scout -> market -> model -> plan -> deck            (the story and the numbers)
investors -> closer -> coach                         (the raise: who, the outreach, the call)
terms -> dataroom                                    (when an investor says yes)
updates                                              (every month, before and after)
```

Say what you want in plain words ("find my competitors' weak points", "who
should I pitch", "write the deck", "follow up with everyone who hasn't
replied") and Claude picks the skill.

## Example: the reel

The startup in the reel is made up: **Leashly**, "a dog-walking app with flat
prices and a backup walker on every walk", raising a $1.5M seed. The
competitors and the market numbers are real.

1. **`/seed-eu-scout`** read the 500 most recent public app reviews of Rover and of
   Wag! on October 25, 2026. Rover (4.9 stars, 515,771 ratings): 106 of its 341
   one- and two-star reviews mention fees. Wag! (4.8 stars, 67,447 ratings): 81
   of its 324 mention cancellations. Those are the weak points: fees, and
   walkers who cancel at the last minute.
2. **`/seed-eu-market`** sized it from APPA's 2026 report: $158 billion of US pet
   spending in 2025, and 71 million US homes (53%) with a dog.
3. **`/seed-eu-model`** ran 36 months at $25 a walk and a 15% take rate, with the
   $1.5M raise (the example assumptions in `seed-eu-model/`): $467,400 of revenue
   in year 1 and $2,993,520 in year 3, $2.23 of contribution per walk, LTV:CAC
   of 4.24x, peak burn $82,801 in month 5, break-even in month 29, and cash
   that never runs out (its low point is $252,553).
4. **`/seed-eu-plan`** and **`/seed-eu-deck`** turned that into the nine-section plan
   and the 10-slide deck that ends on "$1.5M seed to launch in 3 cities".
5. **`/seed-eu-investors`** ranked the investors who back pet and local-services
   marketplaces at seed (the reel's names, like Maya Chen of Northlight
   Ventures, are fictional too).
6. **`/seed-eu-closer`** drafted one email per investor, each with its own first
   line ("Saw you led two pet-care seed rounds..."). After the yes, it
   drafted follow-ups on day 3 and day 7 for the ones that went quiet, sorted the
   replies, answered Maya's take-rate question from the plan, and when she
   wrote "Thursday 10am works", wrote the invite: Leashly x Northlight
   Ventures, Thursday November 5, 10:00 AM ET.
7. **`/seed-eu-coach`** prepared the 20-minute call, and **`/seed-eu-terms`** and
   **`/seed-eu-dataroom`** are there for what comes after it.

## Fine print

**No promise of funding.** This is software that drafts, researches and does
arithmetic. Investors decide whether to invest, based on your business. A
better deck and a faster follow-up help; they do not guarantee a check.

**Nothing sends without your yes.** Only `/seed-eu-closer` can lead to an email,
and only after you approve that batch in the chat. Set your Gmail connector's
send tool to "Needs approval" (Customize, Connectors, tool permissions), never
"Always allow", so Claude's own "Allow once / Deny" card is a second check.
Every email carries your real name and an opt-out line. A "no", an opt-out or
a bounce ends that thread for good. Default cap: 20 new emails a day.

**Public sources only.** The investor finder reads public pages (a firm's own
site, public profiles found through search, SEC EDGAR, the press) and keeps
the link for every fact. It never logs in anywhere, never scrapes behind a
login and never scrapes LinkedIn. Check a fact before you lean on it in an
email.

**Not legal advice.** `/seed-eu-terms` explains the common clauses and does the
dilution math. Have a startup lawyer read anything before you sign it.

**Not investment advice.** The model and the market size are only as good as
the assumptions you give them. They are there to make your thinking visible to
you and to an investor, not to predict the future.

**The data is free and public.** The public app search and review feeds are
not an official API and can change or rate-limit. SEC EDGAR asks every
automated request to say who is asking.
Public app reviews belong to the platform that hosts them and to the people
who wrote them: the scout only reads them, counts themes and keeps a local
copy in `seed/reviews/`. Use them within that platform's terms and do not
republish review text.

## Credits

This is a European adaptation of "The Seed skill" by Jake Schincariol (https://github.com/Jakeschincariol/seed-skill), released under the MIT License (see LICENSE, unchanged).
The adaptation adds the European core `seed-eu-core` (GDPR, EUR) and the country packs IT, DE, FR and UK.
The skills are renamed `seed-eu-*`.
