# Security review - seed-skill-eu

Date: 2026-12-14 · branch `sec-review` · HEAD `2f8bdee` · auditor: `sec-sa-security-auditor` (read only, no network).
Scope: 149 tracked files, commit authors from `fde8895` to HEAD, `.github/workflows/`.

## Findings

| # | Severity | Where | Finding | Status |
|---|---|---|---|---|
| 1 | medium | commit authors | Merge commits authored with a personal email | Fixed before this review: authors rewritten to the noreply bot, `main` force-pushed to `3470d21` on 2026-12-14. A remaining hit was a stale local `origin/main` ref; after the fetch, `git log --all` shows 0 personal emails. Upstream base commit `fde8895` keeps the original author's attribution (MIT). |
| 2 | low | `.claude-plugin/plugin.json:6`, `.claude-plugin/marketplace.json:6`, `LICENSE:3` | Original author's name | Intended MIT attribution. |
| 3 | low | `seed-eu-scout/scout.py:62` | Fixed User-Agent with the upstream GitHub URL | Open, non-blocking. |
| 4 | info | `seed-eu-investors/investors.py:582-594` | SEC User-Agent comes from `--ua`, `SEC_USER_AGENT` or `seed/config.json`; refuses to run without it | OK |
| 5 | info | `investors.py:68-72, 615-617`; `invsrc/uk.py`; `scout.py:63-65` | Fixed HTTPS URLs, `urlencode`, timeouts 20-30 s; Companies House key from env | OK |
| 6 | info | `seed-eu-investors/invsrc/news.py:107-109` | Feed URL scheme not checked for https in news.py | Open, non-blocking. |
| 7 | info | `seed-eu-closer/closer.py:4-6, 521-534` | Closer never sends email: writes `.eml`/`.ics`, states drafted → approved → sent, per-inbox cap | OK |
| 8 | info | `closer.py:660-661, 1415, 1462` | `ID_RE` validated on draft; not confirmed on followup/reply paths | Open, non-blocking. |
| 9 | low | `deck.py:820-825`, `update.py:512-520`, `dataroom.py:389` | `--out`/`--dir` can write outside `seed/` by explicit user choice | Accepted. |
| 10 | info | all `*.py` | No subprocess, os.system, eval, exec, pickle, yaml.load, shell=True | OK |
| 11 | info | `.gitignore:1-3` | Covers `seed/` and `.closer-data/` | OK |
| 12 | info | `git grep`, `git log -S` | No secrets, tokens, `.env`, local paths or non-reserved emails in tracked files or history | OK |
| 13 | medium | `.github/workflows/ci.yml` | No `permissions:` block; actions on mutable tags; no secrets, `pull_request` only | Open, non-blocking. |

No critical or high findings.

VERDETTO: PASS
