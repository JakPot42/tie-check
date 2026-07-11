"""models.py -- the data model, with the institutional-only guardrail enforced structurally.

Two guarantees, tested (not just documented):
  1. There is nowhere to store a person's nationality/ethnicity. The only person-representing
     model, Researcher, holds identity fields only. No model has a field for nationality,
     ethnicity, citizenship, race, ancestry, or origin; country lives ONLY on Institution/
     Funder as the organization's public location, never on the person/tie/flag/report; and
     the scorer is proven never to read it (scoring/tie_score.py + its purity test).
  2. No person-level aggregate. VettingReport exposes no int/float field and no subject-level
     score/loyalty/risk-level field -- ranked, sourced ties are the whole product. Coverage
     ("N ties examined") is a descriptive string (coverage_note), never a rankable number.

Enforced by tests/test_models_no_nationality.py (mirrors P66's field scan) and
tests/test_scoring_never_touches_country.py (mirrors P60's decision-module purity check).
"""
from __future__ import annotations

from dataclasses import dataclass, field


# --- Tie-type vocabulary (MVP: patent-assignment deferred) --------------------
class TieType:
    CO_AUTHORSHIP = "CO_AUTHORSHIP"
    AFFILIATION = "AFFILIATION"
    FUNDING = "FUNDING"
    PATENT_ASSIGNMENT = "PATENT_ASSIGNMENT"   # deferred; defined but not produced in MVP


# --- Entities -----------------------------------------------------------------

@dataclass
class Researcher:
    """The subject. Identity fields only -- display_name is an identifier for resolution,
    never a signal. No nationality/ethnicity/citizenship/origin field exists, by design."""
    openalex_id: str
    display_name: str
    orcid: str | None = None


@dataclass
class Institution:
    ror_id: str | None
    display_name: str
    openalex_institution_id: str | None = None
    country_code: str | None = None   # the ORG's own public location; descriptive-only, never scored


@dataclass
class Funder:
    display_name: str
    openalex_funder_id: str | None = None
    ror_id: str | None = None


@dataclass
class RiskListEntry:
    list_id: str            # BIS_ENTITY | OFAC_SDN | ASPI_CDUT | CANADA_NRO
    entry_name: str
    entry_ref: str          # id/permalink on that list
    category: str           # the list's OWN band (e.g. "very high risk", "listed")
    authority: str          # "US government" | "allied think tank" | "Canada government"
    source_url: str
    retrieved_date: str
    ror_id: str | None = None   # the entry's ROR ID when the list provides one (enables ROR-exact match)


@dataclass
class EvidenceItem:
    title: str
    url: str                # resolvable OpenAlex/DOI link -- the checkable fact
    work_id: str | None = None
    grant_id: str | None = None
    venue: str | None = None
    year: int | None = None


@dataclass
class Tie:
    researcher_openalex_id: str
    target_kind: str        # "institution" | "funder"
    target_name: str
    tie_type: str
    target_ror_id: str | None = None
    evidence: list = field(default_factory=list)   # list[EvidenceItem]
    first_year: int | None = None
    last_year: int | None = None
    count: int = 0


@dataclass
class RiskFlag:
    tie: Tie
    matched_entry: RiskListEntry
    match_method: str       # "ROR_EXACT" | "FUZZY"
    match_score: int        # 0-100 (100 for ROR exact)
    match_confidence: str   # "HIGH" | "LOW"
    tier: str               # copied from matched_entry.category
    recency: int | None = None
    frequency: int = 0
    sensitive_tech: str | None = None   # STRA category (topic of the WORK) or None
    caveat_key: str = "FLAG_NOTE"


@dataclass
class VettingReport:
    """Subject identity + ranked list of flagged ties. No numeric field, no person-level
    score -- by design. Coverage is a descriptive string, not a rankable number."""
    subject: Researcher
    flags: list = field(default_factory=list)       # list[RiskFlag], ranked
    lists_checked: list = field(default_factory=list)
    coverage_note: str = ""                          # e.g. "142 institutional ties examined"
    generated: str = ""
    tool: str = ""
    version: str = ""
    sources: list = field(default_factory=list)
