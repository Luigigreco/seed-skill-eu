"""Acceptance test for task C2: the country interface and eu_core.countries.load(cc).

Contract (plan v3, section 3): every country pack is a module eu_core/countries/<cc>.py
that defines COUNTRY, an instance of the frozen dataclass Country with the fields in FIELDS.
Skills read currency and time zone only from here. payroll_overhead carries its source."""
import dataclasses
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "seed-eu-core"))
from eu_core import countries  # noqa: E402
from eu_core.countries import FIELDS, Country, available, load  # noqa: E402

EXPECTED_FIELDS = ("code", "currency", "tz", "language", "registry", "instruments",
                   "tax_incentives", "email_privacy", "payroll_overhead")


def make(code="zz", **over):
    kw = dict(code=code, currency="EUR", tz="Europe/Rome", language="it",
              registry={"name": "Test registry", "url": "https://example.org/registry"},
              instruments=(), tax_incentives=(), email_privacy={},
              payroll_overhead={"value": "0.30", "source": "https://example.org/payroll"})
    kw.update(over)
    return Country(**kw)


def inject(code, country):
    mod = types.ModuleType("eu_core.countries." + code)
    mod.COUNTRY = country
    sys.modules["eu_core.countries." + code] = mod
    return mod


class C2(unittest.TestCase):
    def tearDown(self):
        for k in [k for k in sys.modules if k.startswith("eu_core.countries.z")]:
            del sys.modules[k]

    def test_fields_in_order(self):
        self.assertEqual(tuple(FIELDS), EXPECTED_FIELDS)
        self.assertEqual(tuple(f.name for f in dataclasses.fields(Country)), EXPECTED_FIELDS)

    def test_country_is_frozen(self):
        c = make()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            c.currency = "GBP"

    def test_payroll_overhead_needs_https_source(self):
        with self.assertRaises(ValueError):
            make(payroll_overhead={"value": "0.30"})
        with self.assertRaises(ValueError):
            make(payroll_overhead={"value": "0.30", "source": "example.org"})

    def test_unknown_code_is_a_clear_error(self):
        with self.assertRaises(ValueError) as cm:
            load("xx")
        msg = str(cm.exception)
        self.assertIn("xx", msg)
        self.assertIn("available", msg)

    def test_malformed_code_is_refused_before_import(self):
        for bad in ("IT", "../it", "ita", "", "i"):
            with self.assertRaises(ValueError):
                load(bad)

    def test_load_returns_the_pack(self):
        c = make("zz")
        inject("zz", c)
        self.assertIs(load("zz"), c)

    def test_code_mismatch_is_refused(self):
        inject("zy", make("zz"))
        with self.assertRaises(ValueError):
            load("zy")

    def test_available_lists_only_real_packs(self):
        got = available()
        self.assertIsInstance(got, list)
        self.assertEqual(got, sorted(got))
        self.assertTrue(all(len(c) == 2 and c.isalpha() and c.islower() for c in got), got)
        pkg = os.path.dirname(countries.__file__)
        self.assertEqual(got, sorted(f[:-3] for f in os.listdir(pkg)
                                     if f.endswith(".py") and not f.startswith("_")))


if __name__ == "__main__":
    unittest.main()
