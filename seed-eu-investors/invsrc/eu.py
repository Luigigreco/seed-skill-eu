"""EU-wide: round headlines from EU-Startups, filtered by country.

Source: row `verificata` "EU-Startups, notizie" of docs/sources.md (list in sources_eu.PRESS).
Feed checked 2026-12-07 (HTTP 200, RSS items tagged Funding and "<Country>-Startups").
With country=it|de|fr|uk, fetch keeps items tagged Funding and that country; without, all Funding items.
"""

from . import register
from .news import FeedSource

_TAG = {"it": "Italy-Startups", "de": "Germany-Startups", "fr": "France-Startups", "uk": "UK-Startups"}


@register
class EuStartups(FeedSource):
    name = "eu-startups"
    countries = ("eu",)
    feed = "https://www.eu-startups.com/feed/"  # same value as sources_eu.PRESS[0]["feed"]; no import, the package stays standalone
    offline_file = "eu-startups.xml"

    def categories(self, country=None, **opts):
        tag = _TAG.get(str(country or "").strip().lower())
        return ("Funding", tag) if tag else ("Funding",)
