"""Instrument registry for seed-eu-terms. Standard library only.

An instrument is a way to put money into a company: a convertible (SAFE-like, it converts at a priced
round) or an equity instrument. Each has an id, a label, a kind and the country whose pack owns it
(None = generic, no country). terms.py registers the generic post-money SAFE (US form) as "safe-post-us";
the country packs add their own instruments to the same registry.
"""

KINDS = ("convertible", "equity", "advance-subscription", "hybrid", "unclassified")


class Instrument:
    """Base class. A convertible implements ownership() and the conversion hooks used by the round solver."""

    def __init__(self, id, label, kind, country=None):
        if kind not in KINDS:
            raise ValueError("kind must be one of %s, got %r" % (", ".join(KINDS), kind))
        self.id, self.label, self.kind, self.country = id, label, kind, country

    def ownership(self, investment, cap):
        """Share of the company one convertible owns at its cap (Fraction)."""
        raise NotImplementedError("%s has no ownership math" % self.id)

    def cap_price(self, cap, capitalization):
        """Conversion price at the cap, given the company capitalization."""
        raise NotImplementedError("%s has no cap price" % self.id)

    def discount_price(self, round_price, discount):
        """Conversion price at the discount, given the round's price per share."""
        raise NotImplementedError("%s has no discount price" % self.id)

    def converts_at_cap(self, safe, capitalization, round_price):
        """True when the cap price is no higher than the discount price (the lower price wins)."""
        if safe["cap"] is None:
            return False
        return self.cap_price(safe["cap"], capitalization) <= self.discount_price(round_price, safe["discount"])

    def as_dict(self):
        return {"id": self.id, "label": self.label, "kind": self.kind, "country": self.country}


class CountryInstrument(Instrument):
    """A descriptive instrument read from a country pack: no conversion math, the contract sets the terms.

    Extra pack fields (for example longstop_max_months) become attributes of the same name."""

    CORE = ("id", "name", "source", "summary", "paragraphs", "contractual")

    def __init__(self, cc, entry, kind):
        Instrument.__init__(self, "%s-%s" % (cc, entry["id"]), entry["name"], kind, cc)
        self.source = entry.get("source")
        self.summary = entry.get("summary")
        self.paragraphs = tuple(entry.get("paragraphs") or ())
        self.contractual = bool(entry.get("contractual", False))
        self.extra = {k: v for k, v in entry.items() if k not in self.CORE}
        for k, v in self.extra.items():
            setattr(self, k, v)

    def as_dict(self):
        d = Instrument.as_dict(self)
        d.update(source=self.source, summary=self.summary, paragraphs=list(self.paragraphs),
                 contractual=self.contractual)
        d.update(self.extra)
        return d


_REGISTRY = {}


def register(inst):
    _REGISTRY[inst.id] = inst
    return inst


def get_instrument(id):
    if id not in _REGISTRY:
        raise KeyError(id)
    return _REGISTRY[id]


def instruments(country=None):
    """All instruments sorted by id; with country=cc only those owned by that country's pack."""
    return [_REGISTRY[k] for k in sorted(_REGISTRY) if country is None or _REGISTRY[k].country == country]
