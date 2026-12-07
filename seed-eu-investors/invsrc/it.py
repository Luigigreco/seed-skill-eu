"""Italy: round headlines from EconomyUp.

Source: row `verificata` "EconomyUp, notizie startup" of docs/sources.md.
Feed checked 2026-12-07 (HTTP 200, application/rss+xml).
"""

from . import register
from .news import FeedSource


@register
class ItNews(FeedSource):
    name = "it-news"
    countries = ("it",)
    feed = "https://www.economyup.it/feed/"
    offline_file = "economyup.xml"
