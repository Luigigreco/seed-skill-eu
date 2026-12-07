"""Acceptance test for task D1: the data room checklist per country.

With a country (--country cc, else startup.country in <dir>/config.json) the checklist reads the
pack of seed-eu-core; without one it stays the checklist of today. In country mode:
- "registry_extract" (01 Company, stage before): label "Company register extract (<registry name>)",
  source = the pack's registry url. Keywords include "register extract" and the registry name before
  any "(", lowercased (de: "handelsregister").
- one "tax_<id>" item per pack tax incentive (07 Legal, stage after): label contains the incentive
  name, source = its source; the keywords include the acronym in parentheses when the name has one
  (uk: "seis").
- "safes" becomes "instruments" (08 Cap table): label "Signed investment instruments", followed by
  the pack instrument names in parentheses when the pack has any; keywords include each instrument id
  with "_" as a space (de: "wandeldarlehen").
- no label with the US-only terms "PIIA", "CIIAA", "SAFE" or "Certificate of incorporation".
An unknown country exits non-zero without a traceback. No legal claim is added: labels and sources
come from the pack. All files here are fictional."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tests"))
sys.path.insert(0, os.path.join(REPO, "seed-eu-core"))
from _load import load  # noqa: E402
from eu_core.countries import load as pack  # noqa: E402

room = load("seed-eu-dataroom", "dataroom")
TODAY = "2026-10-26"
US_ONLY = ("PIIA", "CIIAA", "SAFE", "Certificate of incorporation")


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = room.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class D1(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.assertEqual(run(["init", "--dir", self.d])[0], 0)

    def tearDown(self):
        shutil.rmtree(self.d)

    def put(self, folder, name):
        with open(os.path.join(self.d, "dataroom", folder, name), "w") as fh:
            fh.write("x")

    def items(self, *extra):
        code, out, err = run(["check", "--dir", self.d, "--today", TODAY, "--json"] + list(extra))
        self.assertNotIn("Traceback", err)
        return {i["key"]: i for i in json.loads(out)["items"]}

    def test_registry_extract_from_the_pack(self):
        self.put("01 Company", "Handelsregister 2026-10-01.pdf")
        it = self.items("--country", "de")
        reg = it["registry_extract"]
        p = pack("de")
        self.assertEqual(reg["label"], "Company register extract (%s)" % p.registry["name"])
        self.assertEqual(reg["source"], p.registry["url"])
        self.assertEqual((reg["folder"], reg["stage"], reg["state"]), ("01 Company", "before", "present"))
        for i in it.values():
            for word in US_ONLY:
                self.assertNotIn(word, i["label"], i["key"])

    def test_tax_items_one_per_incentive(self):
        self.put("07 Legal", "SEIS advance assurance 2026-10-01.pdf")
        it = self.items("--country", "uk")
        for t in pack("uk").tax_incentives:
            i = it["tax_" + t["id"]]
            self.assertIn(t["name"], i["label"])
            self.assertEqual(i["source"], t["source"])
            self.assertEqual((i["folder"], i["stage"]), ("07 Legal", "after"))
        self.assertEqual(it["tax_seis"]["state"], "present")

    def test_instruments_from_the_pack(self):
        self.put("08 Cap table", "Wandeldarlehen signed 2026-10-01.pdf")
        it = self.items("--country", "de")
        self.assertNotIn("safes", it)
        ins = it["instruments"]
        for x in pack("de").instruments:
            self.assertIn(x["name"], ins["label"])
        self.assertEqual(ins["state"], "present")
        self.assertEqual(self.items("--country", "fr")["instruments"]["label"], "Signed investment instruments")

    def test_country_from_config_and_default_unchanged(self):
        with open(os.path.join(self.d, "config.json"), "w") as fh:
            json.dump({"startup": {"name": "Lumeo Labs", "country": "it"}}, fh)
        it = self.items()
        self.assertIn("Registro Imprese", it["registry_extract"]["label"])
        self.assertIn("tax_startup_irpef_deduction", it)
        os.remove(os.path.join(self.d, "config.json"))
        us = self.items()
        self.assertIn("safes", us)
        self.assertNotIn("registry_extract", us)

    def test_unknown_country_and_share_list(self):
        code, out, err = run(["check", "--dir", self.d, "--today", TODAY, "--country", "zz"])
        self.assertNotEqual(code, 0)
        self.assertNotIn("Traceback", err)
        code, out, err = run(["share-list", "--dir", self.d, "--today", TODAY, "--country", "uk", "--json"])
        self.assertEqual(code, 0, out + err)
        self.assertIn("Companies House", out)


if __name__ == "__main__":
    unittest.main()
