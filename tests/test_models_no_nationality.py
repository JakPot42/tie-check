"""Structural guardrail for models.py -- mirrors P66's field scan.

Fails loudly if a future edit ever adds a field that could store a person's nationality/
ethnicity, put country/origin on the person/tie/flag/report, or introduce a person-level
aggregate score. The institutional-only guarantee is structural, not a comment.
"""
from __future__ import annotations

import dataclasses
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models import (
    EvidenceItem,
    Funder,
    Institution,
    Researcher,
    RiskFlag,
    RiskListEntry,
    Tie,
    VettingReport,
)

ALL_MODELS = [Researcher, Institution, Funder, RiskListEntry, EvidenceItem, Tie, RiskFlag,
              VettingReport]

# A -- roots that must never name a field on ANY model (identity / verdict about a person)
_FORBIDDEN_ROOTS = [
    "nationality", "ethnic", "race", "racial", "ancestry", "ancestor", "citizen", "heritage",
    "birthplace", "nativity", "religion", "creed", "loyalty", "allegiance", "disloyal",
    "trustworth", "character", "intent", "motive", "suspect", "spy", "informant",
]

# B -- country/origin allowed ONLY on Institution/Funder (org metadata); never on these:
_NO_COUNTRY_MODELS = [Researcher, Tie, RiskFlag, VettingReport]

# C -- no subject-level score/verdict name on the report
_FORBIDDEN_REPORT_NAME_ROOTS = [
    "score", "rating", "grade", "risk_level", "loyalty", "severity", "overall", "aggregate",
    "verdict", "rank", "clearance",
]


def test_A_no_forbidden_identity_or_verdict_field_on_any_model():
    for model in ALL_MODELS:
        for f in dataclasses.fields(model):
            for root in _FORBIDDEN_ROOTS:
                assert root not in f.name.lower(), (
                    f"{model.__name__}.{f.name} contains {root!r} -- no model may store a "
                    f"person's identity attribute or a verdict about a person."
                )


def test_B_no_country_or_origin_on_person_tie_flag_report():
    for model in _NO_COUNTRY_MODELS:
        for f in dataclasses.fields(model):
            assert "country" not in f.name.lower(), (
                f"{model.__name__}.{f.name} names a country -- country is org metadata "
                f"(Institution/Funder) only, never on the person/tie/flag/report."
            )
            assert "origin" not in f.name.lower(), f"{model.__name__}.{f.name} names an origin"


def test_C_report_has_no_numeric_or_person_score_field():
    for f in dataclasses.fields(VettingReport):
        assert f.type not in ("int", "float", "int | None", "float | None"), (
            f"VettingReport.{f.name} is numeric ({f.type}) -- the report must expose no "
            f"count/score/aggregate of any kind; coverage is a descriptive string."
        )
        for root in _FORBIDDEN_REPORT_NAME_ROOTS:
            assert root not in f.name.lower(), (
                f"VettingReport.{f.name} contains {root!r} -- no person-level score/verdict."
            )


def test_researcher_holds_identity_only():
    names = {f.name for f in dataclasses.fields(Researcher)}
    assert names == {"openalex_id", "display_name", "orcid"}


def test_country_code_lives_on_institution_as_org_metadata():
    # It exists (a reviewer benefits from an org's public location) but only here.
    inst_fields = {f.name for f in dataclasses.fields(Institution)}
    assert "country_code" in inst_fields
