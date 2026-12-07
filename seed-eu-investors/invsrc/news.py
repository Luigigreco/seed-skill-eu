"""Shared RSS reader for the news adapters: a headline that reports a round becomes a lead.

The amount is the one in the headline, rounded to an integer; nothing else is inferred.
Standard library only.
"""

import datetime
import email.utils
import os
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from . import Source, validate_lead

USER_AGENT = "seed-eu-investors (feed reader)"
TIMEOUT = 30

_NUM = r"(\d+(?:[.,]\d+)?)"
_UNIT = r"(billion|miliardi|milliarden|mrd|million|milioni|millionen|mio)\b"
_EUR = r"(?:€\s*|EUR\s*)?"
_PATTERNS = [
    re.compile(r"^(?P<c>.+?)\s+raises\s+(?:(?:a|an|additional|oversubscribed)\s+)*" + _EUR + _NUM + r"\s*" + _UNIT, re.I),
    re.compile(r"^(?P<c>.+?)\s+raccoglie\s+" + _EUR + _NUM + r"\s*" + _UNIT, re.I),
    re.compile(r"^(?P<c>.+?)\s+chiude\s+un\s+round\s+da\s+" + _EUR + _NUM + r"\s*" + _UNIT, re.I),
    re.compile(r"^(?P<c>.+?)\s+sammelt\s+" + _EUR + _NUM + r"\s*" + _UNIT, re.I),
    re.compile(r"^(?P<c>.+?)\s+erh[aä]lt\s+" + _EUR + _NUM + r"\s*" + _UNIT, re.I),
]
_FR = re.compile(r"^(?P<c>.+?)\s+l[eè]ve\s+" + _EUR + _NUM + r"\s*(milliards?|millions?)\s+d['\u2019]euros?\b", re.I)
_BILLION = ("billion", "miliardi", "milliarden", "mrd", "milliard", "milliards")


def funding_from_title(title):
    """Return (company, amount_eur_int) when the title announces a round, else None."""
    text = re.sub(r"\s+", " ", str(title or "")).strip()
    for pat in _PATTERNS + [_FR]:
        m = pat.match(text)
        if not m:
            continue
        company = m.group("c").strip()
        if not company:
            continue
        unit = 1e9 if m.group(3).lower() in _BILLION else 1e6
        return company, int(round(float(m.group(2).replace(",", ".")) * unit))
    return None


def _date(text):
    try:
        return email.utils.parsedate_to_datetime((text or "").strip()).date().isoformat()
    except (TypeError, ValueError, IndexError):
        return None


def parse_feed(xml_text, source, q, since, until):
    """Leads from RSS text: round headlines inside [since, until] that match q (any word)."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as e:
        raise ValueError("%s: feed is not valid XML (%s)" % (source, e))
    words = [w.lower() for w in (q or "").split()]
    leads = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        hit = funding_from_title(title)
        date = _date(item.findtext("pubDate"))
        if not hit or not date or not (since <= date <= until) or not link.startswith("https://"):
            continue
        if words and not any(w in title.lower() for w in words):
            continue
        leads.append(validate_lead({"name": hit[0], "amount": hit[1], "currency": "EUR", "date": date,
                                    "url": link, "source": source}))
    return leads


class FeedSource(Source):
    feed = ""
    offline_file = ""

    def _read(self, offline):
        if offline:
            path = os.path.join(offline, self.offline_file)
            if not os.path.exists(path):
                return None
            with open(path, "rb") as fh:
                return fh.read()
        req = urllib.request.Request(self.feed, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return r.read()
        except (urllib.error.URLError, OSError) as e:
            raise self._error("%s: cannot read %s (%s)" % (self.name, self.feed, getattr(e, "reason", e)))

    @staticmethod
    def _error(msg):
        from . import edgar
        return edgar.engine().InvError(msg)

    def fetch(self, q, since, until, offline=None, **opts):
        data = self._read(offline)
        if data is None:
            return []
        try:
            return parse_feed(data, self.name, q, since, until)
        except ValueError as e:
            raise self._error(str(e))
