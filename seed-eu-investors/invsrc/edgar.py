"""SEC EDGAR Form D adapter: the one source for "us". Used only when asked for (--source edgar).

The Form D logic (Sec, collect, parse_form_d, ...) stays in investors.py, where the `formd`
command and its tests use it; this adapter calls it, so nothing is duplicated.
"""

import datetime
import importlib.util
import os

from . import Source, register

_ENGINE = None


def bind(engine):
    """investors.py hands over itself (or a live view of its globals)."""
    global _ENGINE
    _ENGINE = engine


def engine():
    global _ENGINE
    if _ENGINE is None:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "investors.py")
        spec = importlib.util.spec_from_file_location("seed_investors_engine", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _ENGINE = mod
    return _ENGINE


def _date(text):
    try:
        return datetime.datetime.strptime(str(text), "%Y-%m-%d").date().isoformat()
    except ValueError:
        return None


@register
class Edgar(Source):
    name = "edgar"
    countries = ("us",)

    def fetch(self, q, since, until, offline=None, **opts):
        inv = engine()
        if not (q or "").strip():
            raise inv.InvError("--q needs the words to search for")
        ua = None if offline else inv.sec_user_agent(opts.get("ua"), opts.get("dir") or "seed")
        filings, _ = inv.collect(inv.Sec(ua, offline), q, since, until, opts.get("max", 40))
        leads = []
        for f in filings:
            sold = f.get("amount_sold")
            if not f.get("company") or not str(f.get("url") or "").startswith("https://"):
                continue
            leads.append({"name": f["company"],
                          "amount": sold if isinstance(sold, int) and not isinstance(sold, bool) and sold >= 0 else None,
                          "currency": "USD", "date": _date(f.get("filed")), "url": f["url"], "source": "edgar"})
        return leads
