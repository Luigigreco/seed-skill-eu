"""Country pack: United Kingdom.

Legal sources are the `verificata` rows `uk` of docs/norms.md: ITA 2007 s. 257AB, Part 5A
(s. 257DL and s. 257HF) and s. 158, HMRC VCM33025 and PECR 2003 reg. 22, all read on
2026-12-07. The registry comes from the `verificata` rows of docs/sources.md (Companies House
web search and Developer Hub, checked 2026-12-07). Nothing else is cited."""
import os

from . import Country

_LEG = "https://www.legislation.gov.uk/"
_ITA_257AB = _LEG + "ukpga/2007/3/section/257AB"
_ITA_PART_5A = _LEG + "ukpga/2007/3/part/5A"
_ITA_158 = _LEG + "ukpga/2007/3/section/158"
_PECR_22 = _LEG + "uksi/2003/2426/regulation/22"
_VCM33025 = (
    "https://www.gov.uk/hmrc-internal-manuals/venture-capital-schemes-manual/vcm33025"
)
_CH_WEB = "https://find-and-update.company-information.service.gov.uk/"
_CH_DEV = "https://developer.company-information.service.gov.uk/get-started"
_CH_API = "https://api.company-information.service.gov.uk/"
_KEY_ENV = "COMPANIES_HOUSE_API_KEY"


def registry_access(environ=None) -> dict:
    """How to reach Companies House now. The key value is never returned."""
    env = os.environ if environ is None else environ
    if (env.get(_KEY_ENV) or "").strip():
        return {"mode": "api", "url": _CH_API, "auth": "basic", "key_env": _KEY_ENV}
    return {
        "mode": "web",
        "url": _CH_WEB,
        "how_to_enable_api": "Register a free account at "
        + _CH_DEV
        + " to get an API key, "
        "then set it in the environment variable " + _KEY_ENV + ".",
    }


COUNTRY = Country(
    code="uk",
    currency="GBP",
    tz="Europe/London",
    language="en",
    registry={
        "name": "Companies House",
        "url": _CH_WEB,
        "source": _CH_WEB,  # docs/sources.md, verificata row: free web search, no login
        "api_source": _CH_DEV,  # docs/sources.md, verificata row: Developer Hub
        "free_search": True,
        "paid_documents": False,  # docs/sources.md, column "a pagamento": no
        "api_key_env": _KEY_ENV,
        "note": "REST API with a free key after registering an account; without a key "
        "api.company-information.service.gov.uk answers 401.",
    },
    instruments=(
        {
            "id": "asa",
            "name": "Advance Subscription Agreement (ASA)",
            "summary": "A contract under which the investor pays now for shares issued later. "
            "For SEIS and EIS the payment must not be refundable, the terms cannot be varied, "
            "cancelled or assigned, it bears no interest and it is not a loan. HMRC expects a "
            "longstop date of no more than 6 months. This comes from an HMRC manual, which is "
            "guidance and not a norm.",
            "source": _VCM33025,
            "contractual": True,
            "longstop_max_months": 6,  # VCM33025
        },
    ),
    tax_incentives=(
        {
            "id": "seis",
            "name": "Seed Enterprise Investment Scheme (SEIS)",
            "source": _ITA_257AB,
            "company_cap_source": _ITA_PART_5A,
            "rate_pct": 50,  # ITA 2007 s. 257AB: the SEIS rate
            "max_investment_gbp": 200000,  # s. 257AB(2)(b): per investor per year
            "max_raise_gbp": 250000,  # Part 5A, s. 257DL(1): per company
            "max_trade_age_years": 3,  # Part 5A, s. 257HF(1)(a): trade not older than 3 years
        },
        {
            "id": "eis",
            "name": "Enterprise Investment Scheme (EIS)",
            "source": _ITA_158,
            "rate_pct": 30,  # ITA 2007 s. 158: the EIS rate
            "max_investment_gbp": 1000000,  # s. 158(2ZA): per investor per year
            "max_investment_kic_gbp": 2000000,  # s. 158: with knowledge-intensive company shares
            "note": "The company cap of GBP 10 million in any 12 months comes from the HMRC "
            "guidance on the EIS, not from the statute text read here.",
        },
    ),
    email_privacy={
        "rules": ["gdpr_legitimate_interest", "eprivacy_unsolicited_email"],
        "national_law": {
            "name": "PECR 2003 reg. 22",
            "source": _PECR_22,
            "individual_prior_consent": True,
            "corporate_subscribers_in_scope": False,
        },
        "note": "Reg. 22 requires prior consent for marketing email to individual "
        "subscribers. That corporate subscribers fall outside reg. 22 is a reading of the "
        "text of paragraph (1), not ICO guidance. Personal data stay under UK GDPR.",
    },
    payroll_overhead={
        "value": None,
        "source": "https://www.gov.uk/national-insurance-rates-letters",
        "note": "The employer National Insurance rate and its thresholds change with the tax "
        "year. They are not verified here, so the user supplies the rate.",
    },
)
