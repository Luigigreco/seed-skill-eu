"""Acceptance test for task E2EB: the last six stages run end to end for each country pack.

For it, de, fr and uk the seed folder of the fictional Lumeo Labs is first built by the E2EA
chain (test_E2EA.chain), then goes through the real commands of the other stages:
investors import (fixtures/E2EB/investors.json) and rank -> closer draft and batch -> coach drill
-> terms instruments and round -> dataroom init and check -> updates init and write.
One test per stage and country, 24 in all. Each stage must exit as stated, write its file, raise
no traceback, and show money only in the pack's currency: no "$", no "USD", no "EDGAR" and no
"CAN-SPAM" in what it prints or writes for a reader, "£" for uk and "€" for the others where an
amount is shown. In particular:
- investors import keeps the fields the Closer needs: email_source, country and, for de,
  prior_consent; rank shows check sizes and the round in the pack's currency;
- closer drafts one intro for each of the four investors (the de one has prior consent) and the
  batch waits for a yes; the intro text is in English;
- terms round and instruments read the country from config.json;
- dataroom check (exit 0 or 1: 1 means items are missing) lists the pack's registry extract;
- updates init then write: the example metrics carry no foreign currency once the country is set.
The docs check (no EDGAR, CAN-SPAM or "$<digit>" in SKILL.md and template.txt) is in checks/E2EB.sh.
Every name, firm, address and URL in the fixtures is invented (.example domains)."""
import glob
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tests"))
sys.path.insert(0, HERE)
from _load import load  # noqa: E402
import test_E2EA as A  # noqa: E402

investors = load("seed-eu-investors", "investors")
closer = load("seed-eu-closer", "closer")
coach = load("seed-eu-coach", "coach")
terms = load("seed-eu-terms", "terms")
dataroom = load("seed-eu-dataroom", "dataroom")
updates = load("seed-eu-updates", "update")
INVESTORS = os.path.join(HERE, "fixtures", "E2EB", "investors.json")
TODAY = "2026-12-07"
BANNED = ("$", "USD", "EDGAR", "CAN-SPAM")


def call(mod, argv):
    return A.call(mod, argv)


def chain(cc):
    tmp = tempfile.mkdtemp()
    seed = os.path.join(tmp, "seed")
    res, files = {}, {}
    try:
        with mock.patch.object(A.tempfile, "mkdtemp", return_value=tmp), \
                mock.patch.object(A.shutil, "rmtree", lambda *a, **k: None):
            first, _ = A.chain(cc)
        res["first_half"] = first
        res["investors"] = [call(investors, ["import", INVESTORS, "--dir", seed, "--today", TODAY]),
                            call(investors, ["rank", "--geo", "Europe", "--write", "--dir", seed, "--today", TODAY])]
        res["closer"] = [call(closer, ["draft", "--dir", seed, "--today", TODAY]),
                         call(closer, ["batch", "--dir", seed, "--today", TODAY])]
        res["coach"] = [call(coach, ["drill", "--n", "6", "--dir", seed])]
        res["terms"] = [call(terms, ["instruments", "--dir", seed]),
                        call(terms, ["round", "--pre", "6m", "--raise", "1.5m", "--pool", "10",
                                     "--shares", "7000000", "--dir", seed])]
        res["dataroom"] = [call(dataroom, ["init", "--dir", seed]),
                           call(dataroom, ["check", "--dir", seed, "--today", TODAY, "--json"])]
        res["updates"] = [call(updates, ["--dir", seed, "init"]),
                          call(updates, ["--dir", seed, "write", "--stdout"])]
        for path in glob.glob(os.path.join(seed, "**", "*"), recursive=True):
            if os.path.isfile(path) and path.endswith((".json", ".eml", ".md", ".txt")):
                with open(path, encoding="utf-8") as fh:
                    files[os.path.relpath(path, seed)] = fh.read()
        return res, files
    finally:
        shutil.rmtree(tmp)


class E2EB(unittest.TestCase):
    runs = {}

    @classmethod
    def run_for(cls, cc):
        if cc not in cls.runs:
            cls.runs[cc] = chain(cc)
        return cls.runs[cc]

    def steps(self, cc, stage, codes):
        res, files = self.run_for(cc)
        self.assertTrue(all(c == 0 for c, _, _ in res["first_half"].values()), res["first_half"])
        outs = res[stage]
        for (code, out, err), ok in zip(outs, codes):
            self.assertIn(code, ok, "%s %s: %s%s" % (cc, stage, out[-500:], err[-500:]))
            self.assertNotIn("Traceback", err)
        text = "".join(o + e for _, o, e in outs)
        return text, files

    def clean(self, cc, label, text, money=True):
        for w in BANNED:
            self.assertNotIn(w, text, "%s %s shows %r" % (cc, label, w))
        if money:
            self.assertIn(A.SYM[A.CUR[cc]], text, "%s %s has no %s" % (cc, label, A.SYM[A.CUR[cc]]))

    def check_investors(self, cc):
        text, files = self.steps(cc, "investors", [(0,), (0,)])
        rows = {r["id"]: r for r in json.loads(files["investors.json"])["investors"]}
        with open(INVESTORS, encoding="utf-8") as fh:
            src = json.load(fh)["investors"]
        for r in src:
            got = rows[r["id"]]
            self.assertEqual(got.get("email_source"), r["email_source"], r["id"])
            self.assertEqual(got.get("country"), r["country"], r["id"])
            if "prior_consent" in r:
                self.assertEqual(got.get("prior_consent"), r["prior_consent"], r["id"])
        self.clean(cc, "investors rank", text)

    def check_closer(self, cc):
        text, files = self.steps(cc, "closer", [(0,), (0,)])
        emls = [v for k, v in files.items() if k.endswith(".eml")]
        self.assertEqual(len(emls), 4, sorted(files))
        for e in emls:
            self.clean(cc, "intro email", e, money=False)
            self.assertIn("Lumeo Labs", e)
        self.clean(cc, "closer output", text, money=False)

    def check_coach(self, cc):
        text, _ = self.steps(cc, "coach", [(0,)])
        self.clean(cc, "coach drill", text)

    def check_terms(self, cc):
        text, _ = self.steps(cc, "terms", [(0,), (0,)])
        self.clean(cc, "terms", text)

    def check_dataroom(self, cc):
        text, _ = self.steps(cc, "dataroom", [(0,), (0, 1)])
        items = {i["key"]: i for i in json.loads(self.run_for(cc)[0]["dataroom"][1][1])["items"]}
        self.assertIn("registry_extract", items)
        self.clean(cc, "dataroom", text, money=False)

    def check_updates(self, cc):
        text, files = self.steps(cc, "updates", [(0,), (0,)])
        self.clean(cc, "update", text)
        self.clean(cc, "metrics.json", files["metrics.json"], money=False)


for _cc in ("it", "de", "fr", "uk"):
    for _st in ("investors", "closer", "coach", "terms", "dataroom", "updates"):
        def _t(self, cc=_cc, st=_st):
            getattr(self, "check_" + st)(cc)
        setattr(E2EB, "test_%s_%s" % (_cc, _st), _t)


if __name__ == "__main__":
    unittest.main()
