"""Germany: round headlines from the High-Tech Gruenderfonds news feed.

Source: row `verificata` "High-Tech Gründerfonds, portfolio" of docs/sources.md.
Feed checked 2026-12-07 (HTTP 200, application/rss+xml).
"""

from . import register
from .news import FeedSource


@register
class DeHtgf(FeedSource):
    name = "de-htgf"
    countries = ("de",)
    feed = "https://www.htgf.de/en/feed/"
    offline_file = "htgf.xml"
