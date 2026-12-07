"""Country pack: France.

Legal sources are the `verificata` rows of docs/norms.md: BOFiP BOI-IR-RICI-90-20-10 (IR-PME
reduction, version of 2026-08-27) and the CNIL page on commercial email prospecting (CPCE
art. L34-5), all read on 2026-12-07. The registry comes from the `verificata` row of
docs/sources.md (API Recherche d'entreprises, checked 2026-12-07). Nothing else is cited."""
from . import Country

_BOFIP_IR_PME = (
    "https://bofip.impots.gouv.fr/bofip/4379-PGP.html/"
    "identifiant%3DBOI-IR-RICI-90-20-10-20260827"
)
_CNIL_PROSPECTION = (
    "https://www.cnil.fr/fr/la-prospection-commerciale-par-courrier-electronique"
)
_API_RECHERCHE = "https://recherche-entreprises.api.gouv.fr/search?q=bpifrance"

COUNTRY = Country(
    code="fr",
    currency="EUR",
    tz="Europe/Paris",
    language="fr",
    registry={
        "name": "API Recherche d'entreprises (data.gouv.fr)",
        "url": "https://recherche-entreprises.api.gouv.fr/",
        "source": _API_RECHERCHE,  # docs/sources.md, verificata row
        "free_search": True,
        "paid_documents": False,  # docs/sources.md, column "a pagamento": no
        "api": True,
        "note": "The API is REST, free and needs no key.",
    },
    # Empty on purpose: BSA AIR and Code de commerce L228-91 are `esclusa` in N1FR (no readable
    # official source on 2026-12-07). They reopen once Legifrance can be read.
    instruments=(),
    tax_incentives=(
        {
            "id": "ir_pme_reduction",
            "name": "IR-PME income tax reduction (Madelin)",
            "source": _BOFIP_IR_PME,
            "rate_pct": 18,  # BOFiP par. 160
            "annual_cap_single_eur": 50000,  # BOFiP par. 110: single, widowed or divorced
            "annual_cap_joint_eur": 100000,  # BOFiP par. 110: married or PACS, joint filing
            "carry_forward_years": 4,  # CGI art. 199 terdecies-0 A, II al. 2, cited in the row
            "note": "The source is the BOFiP administrative doctrine; the CGI text on "
            "Legifrance was not read. The 25% rate applied only to past periods (up to "
            "2023-12-31) and does not apply.",
        },
    ),
    email_privacy={
        "rules": ["gdpr_legitimate_interest", "eprivacy_unsolicited_email"],
        "national_law": {
            "name": "CPCE art. L34-5",
            "source": _CNIL_PROSPECTION,
            "b2c_prior_consent": True,
            "b2b_opt_out": True,
        },
        "note": "In B2B, prospecting can rest on legitimate interest when the message "
        "concerns the recipient's profession. The rule was read on the CNIL page; the text "
        "of L34-5 was not read.",
    },
    payroll_overhead={
        "value": None,
        "source": "https://entreprendre.service-public.gouv.fr/",
        "note": "The employer contributions depend on sector and contract type. No single "
        "rate is verified, so the user supplies it.",
    },
)
