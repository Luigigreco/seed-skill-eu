"""France: round headlines from Maddyness.

Source: row `verificata` "Maddyness, notizie startup e levées de fonds" of docs/sources.md.
Feed checked 2026-12-07 (HTTP 200, RSS items; the server declares content-type text/html
but the body is RSS).
"""

from . import register
from .news import FeedSource


@register
class FrNews(FeedSource):
    name = "fr-news"
    countries = ("fr",)
    feed = "https://www.maddyness.com/feed/"
    offline_file = "maddyness.xml"
