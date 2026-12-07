"""United Kingdom: SH01 filings (return of allotment of shares) from Companies House.

Source: row `verificata` "Companies House API (Developer Hub)" of docs/sources.md.
Endpoints and fields from the official swagger-2.0 spec, read 2026-12-07:
spec/search.json `searchCompanies` (GET /search/companies?q=&items_per_page=) and
spec/filingHistory.json `filingHistoryItem` (category, date, type, transaction_id, links),
GET /company/{number}/filing-history?category=capital. The `title` field of a search result is
not in the spec's `CompanySearchItems` definition, hence the fallback to company_number.
The free key goes in COMPANIES_HOUSE_API_KEY and is sent as the basic-auth user, empty password.
A filing carries no amount, so a lead has amount None. Standard library only.
"""

import base64
import json
import os
import urllib.error
import urllib.parse
import urllib.request

from . import Source, register, validate_lead

BASE = "https://api.company-information.service.gov.uk"
SITE = "https://find-and-update.company-information.service.gov.uk"
KEY_ENV = "COMPANIES_HOUSE_API_KEY"
USER_AGENT = "seed-eu-investors (feed reader)"
TIMEOUT = 30


def _error(msg):
    from . import edgar
    return edgar.engine().InvError(msg, 1)


@register
class UkCompaniesHouse(Source):
    name = "uk-ch"
    countries = ("uk",)

    def _get_json(self, path, key):
        token = base64.b64encode((key + ":").encode("utf-8")).decode("ascii")
        req = urllib.request.Request(BASE + path, headers={
            "User-Agent": USER_AGENT, "Authorization": "Basic " + token})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                body = r.read()
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                raise _error("uk-ch: Companies House key rejected (HTTP %d); check %s" % (e.code, KEY_ENV))
            if e.code == 429:
                raise _error("uk-ch: Companies House rate limit reached (HTTP 429); wait a few minutes and retry")
            raise _error("uk-ch: Companies House answered HTTP %d for %s" % (e.code, path.split("?")[0]))
        except (urllib.error.URLError, OSError) as e:
            raise _error("uk-ch: cannot reach Companies House (%s)" % (getattr(e, "reason", e),))
        try:
            return json.loads(body.decode("utf-8"))
        except ValueError:
            raise _error("uk-ch: Companies House sent something that is not JSON")

    @staticmethod
    def _read_offline(offline, fname):
        path = os.path.join(offline, fname)
        if not os.path.exists(path):
            return None
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, ValueError) as e:
            raise _error("uk-ch: %s is not readable JSON (%s)" % (path, e))

    def fetch(self, q, since, until, offline=None, **opts):
        q = (q or "").strip()
        if not q:
            raise _error("uk-ch: --q needs the words to search for (company name)")
        key = None
        if not offline:
            key = os.environ.get(KEY_ENV, "").strip()
            if not key:
                raise _error("uk-ch needs a Companies House API key in %s; the key is free at "
                             "https://developer.company-information.service.gov.uk/" % KEY_ENV)
        n = max(1, min(int(opts.get("max") or 20), 100))
        if offline:
            search = self._read_offline(offline, "ch-search.json")
        else:
            search = self._get_json("/search/companies?" + urllib.parse.urlencode(
                {"q": q, "items_per_page": n}), key)
        leads = []
        for item in ((search or {}).get("items") or []):
            number = str(item.get("company_number") or "").strip()
            if not number:
                continue
            title = str(item.get("title") or "").strip() or number
            if offline:
                hist = self._read_offline(offline, "ch-filings-%s.json" % number)
            else:
                hist = self._get_json("/company/%s/filing-history?category=capital&items_per_page=100"
                                      % urllib.parse.quote(number), key)
            for f in ((hist or {}).get("items") or []):
                date = f.get("date")
                if f.get("type") != "SH01" or not date or not (since <= date <= until):
                    continue
                leads.append(validate_lead({
                    "name": title, "amount": None, "currency": "GBP", "date": date,
                    "url": "%s/company/%s/filing-history" % (SITE, number), "source": self.name}))
        return leads
