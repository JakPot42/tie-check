"""Tests for disclaimers.py -- the curated framing constants.

These are force-attached by the renderer and are NOT scanned by the framing guard (they name
'nationality'/'loyalty' precisely to disavow them). Correctness is guaranteed here by
exact-content assertions.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import disclaimers


def test_scope_disclaims_person_judgment_and_score():
    d = disclaimers.SCOPE_DISCLAIMER
    assert "does not judge any researcher's nationality" in d
    assert "no overall person-level score" in d
    assert "does not indicate wrongdoing" in d


def test_header_not_denies_nationality_and_score_and_equal_treatment():
    d = disclaimers.HEADER_WHAT_IT_IS_NOT
    assert "not a statement about any researcher's nationality" in d
    assert "no overall person-level risk or loyalty score" in d
    assert "same tie would be flagged for any researcher" in d


def test_footer_flags_the_tie_not_the_person():
    f = disclaimers.FOOTER
    assert "flags the tie, not the person" in f
    assert "No\noverall person-level score is produced by design." in f


def test_flag_note_disavows_inference_about_the_person():
    n = disclaimers.FLAG_NOTE
    assert "not a statement about the researcher's" in n
    assert "same tie would be flagged for" in n
    assert "not a determination\nabout the person." in n or "not a determination about the person." in n


def test_absence_is_not_a_clearance():
    assert "not\na clearance" in disclaimers.ABSENCE or "not a clearance" in disclaimers.ABSENCE


def test_low_confidence_requires_verification():
    assert "Verify" in disclaimers.LOW_CONFIDENCE


def test_get_caveat_resolves_and_rejects_unknown():
    import pytest
    assert disclaimers.get_caveat(None) == ""
    assert disclaimers.get_caveat("FLAG_NOTE") == disclaimers.FLAG_NOTE
    with pytest.raises(KeyError):
        disclaimers.get_caveat("NOPE")
