"""Tests for institution matching -- ROR-exact preferred (HIGH), fuzzy is LOW confidence."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from matching.institution_match import match_institution
from models import Institution, RiskListEntry


def _entry(name, list_id="ASPI_CDUT", ror=None):
    return RiskListEntry(list_id=list_id, entry_name=name, entry_ref="r", category="very high risk",
                         authority="allied think tank", source_url="u", retrieved_date="2026-07-10",
                         ror_id=ror)


def test_ror_exact_is_high_confidence():
    # Synthetic ROR ids -- proving the exact-match path without asserting any real institution's ROR.
    inst = Institution(ror_id="https://ror.org/demo123", display_name="Demo Tech University")
    entries = [_entry("Completely Different Name", ror="https://ror.org/demo123")]
    results = match_institution(inst, entries)
    assert len(results) == 1
    assert results[0].method == "ROR_EXACT"
    assert results[0].confidence == "HIGH"
    assert results[0].score == 100


def test_fuzzy_name_match_is_low_confidence():
    inst = Institution(ror_id=None, display_name="National University of Defense Technology")
    entries = [_entry("National University of Defense Technology")]
    results = match_institution(inst, entries)
    assert len(results) == 1
    assert results[0].method == "FUZZY"
    assert results[0].confidence == "LOW"   # even a perfect NAME match is LOW without an identifier


def test_no_match_below_threshold():
    inst = Institution(ror_id=None, display_name="University of Example")
    entries = [_entry("National University of Defense Technology")]
    assert match_institution(inst, entries) == []


def test_same_institution_matches_multiple_lists():
    inst = Institution(ror_id=None, display_name="Northwestern Polytechnical University")
    entries = [_entry("Northwestern Polytechnical University", list_id="ASPI_CDUT"),
               _entry("Northwestern Polytechnical University", list_id="BIS_ENTITY")]
    results = match_institution(inst, entries)
    assert {r.entry.list_id for r in results} == {"ASPI_CDUT", "BIS_ENTITY"}


def test_ror_exact_never_downgraded_by_a_fuzzy_hit_on_same_list():
    inst = Institution(ror_id="https://ror.org/demoX", display_name="Alpha Institute")
    entries = [_entry("Alpha Institute", ror="https://ror.org/demoX"),   # exact
               _entry("Alpha Institute", ror=None)]                       # fuzzy, same list
    results = match_institution(inst, entries)
    assert len(results) == 1 and results[0].method == "ROR_EXACT"
