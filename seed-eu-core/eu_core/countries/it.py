"""Country pack: Italy.

Legal sources are the `verificata` rows of docs/norms.md: DL 179/2012 art. 26 and art. 29,
current text read on Normattiva on 2026-12-07. The registry comes from the `verificata` row
of docs/sources.md (Registro Imprese, checked 2026-12-07). Nothing else is cited: civil code
and privacy code provisions are not verified, so they are not named here."""
from . import Country

_NORMATTIVA = (
    "https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legge:2012-10-18;179~"
)
_ART26 = _NORMATTIVA + "art26"
_ART29 = _NORMATTIVA + "art29"

COUNTRY = Country(
    code="it",
    currency="EUR",
    tz="Europe/Rome",
    language="it",
    registry={
        "name": "Registro Imprese (InfoCamere)",
        "url": "https://www.registroimprese.it/",
        "free_search": True,  # "Ricerca Imprese Gratuita"
        "paid_documents": True,  # official visure and documents are paid
    },
    instruments=(
        {
            "id": "equity_increase_premium",
            "name": "Capital increase with share premium",
            "summary": "New quota capital subscribed above par value; governed by the "
            "investment contract, no startup-specific norm is cited.",
            "source": None,
            "contractual": True,
        },
        {
            "id": "convertible_shareholder_loan",
            "name": "Convertible shareholder loan",
            "summary": "Loan from a shareholder or investor that can convert into equity; "
            "terms are set by contract, no startup-specific norm is cited.",
            "source": None,
            "contractual": True,
        },
        {
            "id": "sfp",
            "name": "Participating financial instruments (SFP)",
            "summary": "An innovative SME srl may issue instruments with economic rights "
            "or also administrative rights, against a contribution that can "
            "include work or services; no vote on shareholder decisions.",
            "source": _ART26,
            "paragraphs": [7],
        },
        {
            "id": "quota_categories",
            "name": "Quota categories with different rights",
            "summary": "An innovative SME srl may create quota categories with different "
            "rights, including quotas without voting rights or with a vote "
            "not proportional to the holding.",
            "source": _ART26,
            "paragraphs": [2, 3],
        },
    ),
    tax_incentives=(
        {
            "id": "startup_irpef_deduction",
            "name": "IRPEF deduction for investments in innovative startups",
            "source": _ART29,
            "rate_pct": 30,  # art. 29 c. 7-bis: from 2017 the rate is 30%
            "max_investment_eur": 1000000,  # art. 29 c. 3-bis: from 2017 the cap is EUR 1,000,000
            "holding_years": 3,  # art. 29 c. 3: investment kept for at least three years
            "max_years_from_registration": 5,  # art. 29 c. 7-bis, second paragraph
            "max_stake_pct": 25,  # art. 29 c. 7-bis, second paragraph: qualified stake above 25% excluded
            "note": "Rate and cap as in force from 2017; the 40% rate for 2019 only is not "
            "modelled. Eligibility depends on the startup being in the special "
            "section of the Registro Imprese.",
        },
    ),
    email_privacy={
        "rules": ["gdpr_legitimate_interest", "eprivacy_unsolicited_email"],
        "national_law": None,
        "note": "The Italian transposition of the ePrivacy rules is not verified in this "
        "project: only the EU rules apply here, check national law before sending.",
    },
    payroll_overhead={
        "value": None,
        "source": "https://www.inps.it/",
        "note": "The employer contribution rate depends on sector and contract type. No "
        "single rate is verified, so the user supplies it.",
    },
)
