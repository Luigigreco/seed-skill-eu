"""Country pack interface.

Each country is one module, eu_core/countries/<cc>.py (cc = two lowercase letters).
The module defines COUNTRY, an instance of the frozen dataclass Country, with COUNTRY.code == cc.
Skills read currency and time zone only from here, never from their own constants.
payroll_overhead always carries its source, an https:// URL: no number without a source.
Use available() to list the packs present and load(cc) to get one."""
import importlib
import os
import re
from dataclasses import dataclass

FIELDS = ("code", "currency", "tz", "language", "registry", "instruments",
          "tax_incentives", "email_privacy", "payroll_overhead")

_CODE_RE = re.compile(r"^[a-z]{2}$")


@dataclass(frozen=True)
class Country:
    code: str
    currency: str  # ISO 4217, e.g. "EUR"
    tz: str  # IANA, e.g. "Europe/Rome"
    language: str
    registry: dict
    instruments: tuple
    tax_incentives: tuple
    email_privacy: dict
    payroll_overhead: dict  # keys: value, source

    def __post_init__(self):
        po = self.payroll_overhead
        source = po.get("source") if isinstance(po, dict) else None
        if not isinstance(source, str) or not source.startswith("https://"):
            raise ValueError("payroll_overhead needs a 'source' starting with https://")


def available() -> list:
    pkg = os.path.dirname(os.path.abspath(__file__))
    return sorted(f[:-3] for f in os.listdir(pkg)
                  if f.endswith(".py") and not f.startswith("_"))


def load(cc: str) -> Country:
    if not isinstance(cc, str) or not _CODE_RE.fullmatch(cc):
        raise ValueError(f"invalid country code {cc!r}: expected two lowercase letters")
    name = "eu_core.countries." + cc
    try:
        mod = importlib.import_module(name)
    except ModuleNotFoundError as exc:
        if exc.name != name:
            raise
        listed = ", ".join(available()) or "none"
        raise ValueError(f"unknown country {cc!r}; available: {listed}") from None
    country = getattr(mod, "COUNTRY", None)
    if not isinstance(country, Country):
        raise ValueError(f"module {name} does not define COUNTRY as a Country")
    if country.code != cc:
        raise ValueError(f"module {name} defines code {country.code!r}, expected {cc!r}")
    return country
