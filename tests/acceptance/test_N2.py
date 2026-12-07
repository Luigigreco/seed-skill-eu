"""Acceptance test for task N2: every `esclusa` row of docs/norms.md stays out of the country packs.

A new module seed-eu-core/eu_core/norms.py reads docs/norms.md (the table rows: level | entry |
status | source | note) and exposes:
- excluded(path=None): the rows with status `esclusa`, each a dict with level, entry, source and
  markers. markers are read from the entry text before " - ": act numbers like 2017/1129, article
  references like L228-91, and upper-case acronyms of 3 or more letters (BSA, AIR).
- violations(packs=None, path=None): every place where a pack cites an excluded row. packs maps a
  country code to a pack (a Country, or a dict with the same fields); None means every pack of
  eu_core.countries. A pack cites a row when a value anywhere in its fields (nested dicts and lists
  included) equals the row's source URL, or contains one of its markers as a whole word with the
  same case. Each violation is a dict with country, entry and where (the path of the value, for
  example "instruments[0].name"). Comments in the pack files are not data and are not read.
The real packs give no violation."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "seed-eu-core"))


class N2(unittest.TestCase):
    def test_excluded_rows_stay_out_of_the_packs(self):
        from eu_core import norms
        rows = norms.excluded()
        self.assertEqual(sorted(r["level"] for r in rows), ["eu", "fr", "fr"])
        by_marker = {m: r for r in rows for m in r["markers"]}
        for m in ("2017/1129", "BSA", "AIR", "L228-91"):
            self.assertIn(m, by_marker, m)
        self.assertEqual(norms.violations(), [])
        bsa = by_marker["BSA"]
        fake = {"xx": {"instruments": [{"id": "x", "name": "BSA AIR note", "source": None}],
                       "tax_incentives": [],
                       "email_privacy": {"rules": [], "note": "fine"},
                       "registry": {"name": "x", "url": "https://registry.example/"}}}
        v = norms.violations(packs=fake)
        self.assertIn({"country": "xx", "entry": bsa["entry"], "where": "instruments[0].name"}, v)
        eu = [r for r in rows if r["level"] == "eu"][0]
        fake2 = {"yy": {"instruments": [], "tax_incentives": [{"id": "p", "name": "prospectus",
                                                                "source": eu["source"]}],
                        "email_privacy": {}, "registry": {}}}
        self.assertIn({"country": "yy", "entry": eu["entry"], "where": "tax_incentives[0].source"},
                      norms.violations(packs=fake2))
        fake3 = {"zz": {"instruments": [{"id": "a", "name": "fresh air fund", "source": None}],
                        "tax_incentives": [], "email_privacy": {}, "registry": {}}}
        self.assertEqual(norms.violations(packs=fake3), [])


if __name__ == "__main__":
    unittest.main()
