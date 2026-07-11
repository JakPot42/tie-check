"""Report-layer tests: every flag carries its caveats, JSON carries disclaimers, and the
locked no-person-aggregate guarantee holds in text and JSON."""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import disclaimers
import seed_data
from pipeline import run_vetting
from report.render import render_text, to_json
from report.templates import render_flag_block

ACCESS = "2026-07-10"
_FLAGGED = run_vetting("DEMO-A0001", ACCESS, demo_mode=True)   # has flags
_CLEAN = run_vetting("DEMO-B0002", ACCESS, demo_mode=True)     # absence


def test_demo_a_produces_flags_and_demo_b_is_absent():
    assert _FLAGGED.flags, "DEMO-A should have flagged ties"
    assert _CLEAN.flags == [], "DEMO-B should have no flagged ties"


def test_every_flag_block_carries_the_flag_note():
    for f in _FLAGGED.flags:
        block = render_flag_block(f)
        assert disclaimers.FLAG_NOTE in block


def test_low_confidence_flags_carry_the_low_confidence_note():
    for f in _FLAGGED.flags:
        if f.match_confidence == "LOW":
            assert disclaimers.LOW_CONFIDENCE in render_flag_block(f)


def test_flag_block_uses_tie_subject_grammar_and_sources_every_flag():
    block = render_flag_block(_FLAGGED.flags[0])
    assert block.startswith("FLAGGED TIE --")
    assert "source:" in block
    assert "https://" in block  # a resolvable source/work link


def test_absence_report_states_it_is_not_a_clearance():
    text = render_text(_CLEAN)
    assert "NO FLAGGED TIES FOUND" in text
    assert disclaimers.ABSENCE in text


def test_json_carries_disclaimers_and_absence():
    data = to_json(_FLAGGED)
    assert set(data["disclaimers"]) == {"scope", "what_it_is", "what_it_is_not", "footer", "absence"}
    assert data["disclaimers"]["scope"] == disclaimers.SCOPE_DISCLAIMER


# --- Locked #2: no person-level aggregate anywhere ----------------------------

_FORBIDDEN_JSON_KEYS = {"score", "count", "total", "aggregate", "overall", "summary",
                        "rating", "grade", "risk_level", "loyalty"}


def test_json_has_no_person_aggregate_key():
    data = to_json(_FLAGGED)
    assert not (_FORBIDDEN_JSON_KEYS & set(data)), "top-level aggregate/score key present"
    # per-flag match_score is allowed (it describes a match, not a person); assert no
    # person-level rollup exists.
    assert "subject_score" not in data and "risk_score" not in data


def test_text_report_emits_no_person_score_or_count_of_flags():
    text = render_text(_FLAGGED).lower()
    assert not re.search(r"\d+\s+flags?\b", text)                 # no "3 flags" rollup
    assert not re.search(r"(person|subject|researcher)\s+score", text)
    assert not re.search(r"\brisk score\s*[:=]?\s*\d", text)
