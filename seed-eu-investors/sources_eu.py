"""EU-wide sources for seed-eu-investors.

Only rows `verificata` of region `eu` in docs/sources.md, checked 2026-12-07.
PUBLIC_FUNDERS are HTML pages without an API: a reference list shown to the user, never fetched.
PRESS is read through invsrc/eu.py.
Standard library only.
"""

PUBLIC_FUNDERS = [
    {"name": "European Investment Fund (EIF)", "url": "https://www.eif.org/", "kind": "public-funder",
     "note": "equity products, InvestEU mandates, portfolio stories; HTML, no API"},
    {"name": "European Innovation Council, funding opportunities",
     "url": "https://eic.ec.europa.eu/eic-funding-opportunities_en", "kind": "public-funder",
     "note": "Accelerator and Pathfinder calls; HTML, no API"},
]

PRESS = [
    {"name": "EU-Startups, notizie", "url": "https://www.eu-startups.com/", "kind": "press",
     "feed": "https://www.eu-startups.com/feed/",
     "note": "round articles; items tagged Funding and <Country>-Startups"},
]
