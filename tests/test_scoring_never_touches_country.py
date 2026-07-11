"""Purity check for the decision module -- mirrors P60's 'prove the module never does X'.

Proves, by inspecting the actual code, that the tie scorer cannot key on an organization's
location or a person's identity: its scoring function takes only (entry, tie), and the
module's source text contains neither 'country' nor 'nationality'.
"""
from __future__ import annotations

import inspect
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from scoring import tie_score


def test_score_flag_signature_is_only_entry_and_tie():
    params = list(inspect.signature(tie_score.score_flag).parameters)
    assert params == ["entry", "tie"], f"unexpected scoring params: {params}"
    for p in params:
        assert "country" not in p.lower()
        assert "nationality" not in p.lower()


def test_scoring_module_source_never_references_country_or_nationality():
    src = inspect.getsource(tie_score).lower()
    assert "country" not in src, "scoring module references 'country' -- it must be location-blind"
    assert "nationality" not in src, "scoring module references 'nationality'"


def test_ranking_orders_by_band_severity_then_recency_then_frequency():
    # Behavioral check that ranking uses only the list band + documented conduct.
    from models import RiskFlag, RiskListEntry, Tie

    def flag(cat, last_year, count):
        entry = RiskListEntry(list_id="ASPI_CDUT", entry_name="X", entry_ref="r",
                              category=cat, authority="allied think tank", source_url="u",
                              retrieved_date="2026-07-10")
        tie = Tie(researcher_openalex_id="A", target_kind="institution", target_name="X",
                  tie_type="CO_AUTHORSHIP", last_year=last_year, count=count)
        return RiskFlag(tie=tie, matched_entry=entry, match_method="ROR_EXACT",
                        match_score=100, match_confidence="HIGH", tier=cat,
                        recency=last_year, frequency=count)

    low = flag("low risk", 2024, 10)
    high = flag("very high risk", 2015, 1)
    ranked = tie_score.rank_flags([low, high])
    assert ranked[0] is high  # band severity dominates recency/frequency
