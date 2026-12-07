"""EU rules cited by the tool.

Source: docs/norms.md, rows of level `eu` with status `verificata` (task N1EU, texts read on
2026-12-07). Nothing else enters this module.

The Prospectus Regulation thresholds of 2017 (EUR 1 000 000 under art. 1(3) and EUR 8 000 000
under art. 3(2) of Reg. (EU) 2017/1129) are excluded: the row is `esclusa` because Reg. (EU)
2024/2809 deleted art. 1(3) and replaced art. 3(2), with application from 2026-06-05.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    id: str
    act: str
    article: str
    kind: str  # "regulation" or "directive"
    summary: str
    values: dict
    source: str


RULES = (
    Rule(
        id="gdpr_legitimate_interest",
        act="Regulation (EU) 2016/679 (GDPR)",
        article="art. 6(1)(f)",
        kind="regulation",
        summary=(
            "Legitimate interests of the controller are a legal basis for processing, "
            "unless the interests or rights of the data subject override them."
        ),
        values={},
        source="https://eur-lex.europa.eu/eli/reg/2016/679/oj",
    ),
    Rule(
        id="eprivacy_unsolicited_email",
        act="Directive 2002/58/EC (ePrivacy)",
        article="art. 13 as replaced by Directive 2009/136/EC",
        kind="directive",
        summary=(
            "Direct marketing email needs the prior consent of the recipient, with an "
            "exception for own customers and similar products; as a directive it applies "
            "through the national transposition."
        ),
        values={},
        source="https://eur-lex.europa.eu/eli/dir/2002/58/oj",
    ),
    Rule(
        id="prospectus_exemption",
        act="Regulation (EU) 2017/1129 (Prospectus)",
        article="art. 3(2)(b) and 3(2a) as replaced by Regulation (EU) 2024/2809",
        kind="regulation",
        summary=(
            "Offers below EUR 12 000 000 per issuer or offeror over 12 months are exempt "
            "from the prospectus; member states may apply EUR 5 000 000 instead."
        ),
        values={
            "threshold_eur": 12000000,  # art. 3(2)(b), as replaced by Reg. (EU) 2024/2809
            "national_option_eur": 5000000,  # art. 3(2a), as inserted by Reg. (EU) 2024/2809
            "period_months": 12,  # art. 3(2)(b), calculated over a period of 12 months
            "applies_from": "2026-06-05",  # art. 4(3) of Reg. (EU) 2024/2809
        },
        source="https://eur-lex.europa.eu/eli/reg/2024/2809/oj",
    ),
    Rule(
        id="crowdfunding_ecsp",
        act="Regulation (EU) 2020/1503 (crowdfunding)",
        article="art. 1(2)(c)",
        kind="regulation",
        summary=(
            "The regulation does not apply to crowdfunding offers above EUR 5 000 000 "
            "per project owner over 12 months."
        ),
        values={
            "max_offer_eur": 5000000,  # art. 1(2)(c)
            "period_months": 12,  # art. 1(2)(c), calculated over a period of 12 months
        },
        source="https://eur-lex.europa.eu/eli/reg/2020/1503/oj",
    ),
)

_BY_ID = {r.id: r for r in RULES}


def get(rule_id: str) -> Rule:
    """Return the rule with the given id; raise KeyError if it does not exist."""
    return _BY_ID[rule_id]
