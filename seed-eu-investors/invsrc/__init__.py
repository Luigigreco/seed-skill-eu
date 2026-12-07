"""Source adapters for seed-eu-investors.

An adapter is a Source subclass with a name, the countries it covers (lowercase ISO codes) and
fetch(q, since, until, offline=None), which returns leads in one shape:
{name, amount, currency, date, url, source}. Register it with @register; any module dropped in
this package (invsrc/<cc>.py, invsrc/eu.py, ...) is imported below, so the registry stays open.
Standard library only.
"""

import datetime
import importlib
import pkgutil
import re

CURRENCY = re.compile(r"^[A-Z]{3}$")
_REGISTRY = {}


class Source(object):
    name = ""
    countries = ()

    def fetch(self, q, since, until, offline=None, **opts):
        """Return a list of leads. With offline=DIR read only files there, never the network."""
        raise NotImplementedError("%s.fetch" % type(self).__name__)


def register(cls):
    if not getattr(cls, "name", ""):
        raise ValueError("a source needs a name")
    _REGISTRY[cls.name] = cls()
    return cls


def get(name):
    if name not in _REGISTRY:
        raise KeyError(name)
    return _REGISTRY[name]


def names():
    return sorted(_REGISTRY)


def for_country(cc):
    cc = str(cc or "").strip().lower()
    return sorted(n for n, s in _REGISTRY.items() if cc in [c.lower() for c in s.countries])


def validate_lead(d):
    """Raise ValueError unless d is a well-formed lead; return d."""
    if not isinstance(d, dict):
        raise ValueError("a lead is a dict, not %s" % type(d).__name__)
    for k in ("name", "amount", "currency", "date", "url", "source"):
        if k not in d:
            raise ValueError("lead has no %r" % k)
    if not isinstance(d["name"], str) or not d["name"].strip():
        raise ValueError("lead name must be a non-empty string")
    a = d["amount"]
    if a is not None and (isinstance(a, bool) or not isinstance(a, int) or a < 0):
        raise ValueError("lead amount must be an int >= 0 or None, not %r" % (a,))
    if not isinstance(d["currency"], str) or not CURRENCY.match(d["currency"]):
        raise ValueError("lead currency must be 3 capital letters, not %r" % (d["currency"],))
    if d["date"] is not None:
        try:
            if not isinstance(d["date"], str) or not re.match(r"^\d{4}-\d{2}-\d{2}$", d["date"]):
                raise ValueError
            datetime.datetime.strptime(d["date"], "%Y-%m-%d")
        except ValueError:
            raise ValueError("lead date must be YYYY-MM-DD or None, not %r" % (d["date"],))
    if not isinstance(d["url"], str) or not d["url"].startswith("https://") or len(d["url"]) <= 8:
        raise ValueError("lead url must start with https://, not %r" % (d["url"],))
    if not isinstance(d["source"], str) or not d["source"].strip():
        raise ValueError("lead source must be a non-empty string")
    return d


for _m in pkgutil.iter_modules(__path__):
    importlib.import_module("%s.%s" % (__name__, _m.name))
