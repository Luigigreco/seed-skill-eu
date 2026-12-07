"""Country pack: Germany.

Legal sources are the `verificata` rows of docs/norms.md: GmbHG par. 55, BGB par. 488, the
INVEST page of the BAFA, the Foerderrichtlinie INVEST of 6 March 2024 and UWG par. 7 Abs. 2
Nr. 2 and Abs. 3, all read on 2026-12-07. The registry comes from the `verificata` row of
docs/sources.md (Handelsregister, checked 2026-12-07). Nothing else is cited."""
from . import Country

_GESETZE = "https://www.gesetze-im-internet.de/"
_GMBHG_55 = _GESETZE + "gmbhg/__55.html"
_BGB_488 = _GESETZE + "bgb/__488.html"
_UWG_7 = _GESETZE + "uwg_2004/__7.html"
_BAFA_INVEST = (
    "https://www.bafa.de/DE/Wirtschaft/Beratung_Finanzierung/Invest/invest_node.html"
)
_INVEST_RL = (
    "https://www.bafa.de/SharedDocs/Downloads/DE/Wirtschaft/invest_richtlinie.pdf"
    "?__blob=publicationFile&v=4"
)

COUNTRY = Country(
    code="de",
    currency="EUR",
    tz="Europe/Berlin",
    language="de",
    registry={
        "name": "Handelsregister (Registerportal)",
        "url": "https://www.handelsregister.de/",
        "source": "https://www.handelsregister.de/",  # docs/sources.md, verificata row
        "free_search": True,  # "Normale Suche" and "Erweiterte Suche" on the portal
        "paid_documents": False,  # docs/sources.md, column "a pagamento": no
    },
    instruments=(
        {
            "id": "gmbh_capital_increase",
            "name": "GmbH capital increase (Erhoehung des Stammkapitals)",
            "summary": "Each new share is taken by a notarised or certified declaration of "
            "the subscriber (Uebernahmeerklaerung); existing shareholders or other persons "
            "who declare their accession to the company may subscribe.",
            "source": _GMBHG_55,
            "paragraphs": [1, 2],
        },
        {
            "id": "wandeldarlehen",
            "name": "Convertible loan (Wandeldarlehen)",
            "summary": "A loan with a conversion right agreed in the contract and executed "
            "through a capital increase under GmbHG par. 55; BGB par. 488 governs only the "
            "loan. Abs. 3: without an agreed maturity the notice period is three months.",
            "source": _BGB_488,
            "contractual": True,
        },
    ),
    tax_incentives=(
        {
            "id": "invest_grant",
            "name": "INVEST Zuschuss fuer Wagniskapital (BAFA)",
            "source": _BAFA_INVEST,
            "deadline_source": _INVEST_RL,
            "rate_pct": 15,  # BAFA page, Erwerbszuschuss; Richtlinie Nr. 5.1
            "min_investment_eur": 10000,  # BAFA page: minimum investment EUR 10,000
            "holding_years": 3,  # BAFA page: minimum holding three years
            "max_grant_per_person_eur": 100000,  # BAFA page FAQ; Richtlinie Nr. 5.1
            "max_grant_per_investment_eur": 50000,  # Richtlinie Nr. 5.1: per single investment
            "exit_grant_pct": 25,  # BAFA page: Exitzuschuss 25% of the capital gain
            "applications_until": "2026-12-31",  # Richtlinie Nr. 10, Erwerbszuschuss (Nr. 7.1)
            "note": "A grant (Zuschuss) paid back to the private investor, not a tax "
            "deduction. With a Wandeldarlehen the application is made only after the "
            "conversion. The application window of the Richtlinie closes on 2026-12-31.",
        },
    ),
    email_privacy={
        "rules": ["gdpr_legitimate_interest", "eprivacy_unsolicited_email"],
        "national_law": {
            "name": "UWG par. 7 Abs. 2 Nr. 2, Abs. 3",
            "source": _UWG_7,
            "prior_consent_required": True,
            "existing_customer_exception": True,
        },
        "note": "UWG par. 7 Abs. 2 Nr. 2 does not distinguish between consumers and "
        "businesses: a B2B pitch email also needs the explicit prior consent of the "
        "addressee. Abs. 3 allows an exception for existing customers under four "
        "cumulative conditions.",
    },
    payroll_overhead={
        "value": None,
        "source": "https://www.deutsche-rentenversicherung.de/",
        "note": "The employer contribution depends on the health fund and on the "
        "contribution ceilings. No single rate is verified, so the user supplies it.",
    },
)
