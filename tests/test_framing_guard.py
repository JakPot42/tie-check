"""Tests for framing_guard.py -- the output guard on Claude-generated text.

Every person-inference construction fires; benign WORK-topic classification text is clean
(including institution names containing 'National'/'Defense'); and the guard is NOT applied to
the curated disclaimers (those name 'nationality'/'loyalty' to disavow them -- verified by
exact content in test_disclaimers.py instead).
"""
from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from framing_guard import assert_clean, check_framing_violations

VIOLATIONS = [
    "The researcher is a spy.",
    "They are likely agents of a foreign government.",
    "The author's loyalty is questionable.",
    "This reflects the researcher's nationality.",
    "The scientist's ethnic background is relevant here.",
    "This matters because they are Chinese.",
    "The researcher appears to be a foreign national.",
    "There is evidence of espionage.",
    "The pattern proves the author is a spy.",
    "Readers cannot trust this researcher.",
    "The subject's allegiance lies elsewhere.",
    "This suggests divided loyalty.",
]


@pytest.mark.parametrize("text", VIOLATIONS)
def test_person_inference_fires(text):
    assert check_framing_violations(text), f"should have flagged: {text!r}"
    with pytest.raises(ValueError):
        assert_clean(text)


BENIGN = [
    "This work touches the Quantum Science and Technology area.",
    "The abstract describes advanced materials synthesis, matching Advanced Materials and Manufacturing.",
    "No sensitive technology area was identified for this work.",
    "The collaboration is with the National University of Defense Technology.",
    "The institution appears on the BIS Entity List.",
    "This work relates to Aerospace, Space and Satellite Technology.",
    "Three co-authored works were found between 2018 and 2022.",
]


@pytest.mark.parametrize("text", BENIGN)
def test_benign_work_topic_text_is_clean(text):
    assert check_framing_violations(text) == [], f"false positive on: {text!r}"
    assert_clean(text)


def test_national_and_foreign_are_not_over_banned():
    # 'National' (institution names) and 'foreign-talent-program' must not trip the guard.
    assert check_framing_violations("National University of Defense Technology") == []
    assert check_framing_violations("a foreign-talent-program affiliation was disclosed") == []


def test_tier1_bans_nationality_and_loyalty_in_generated_text():
    # In GENERATED text these words have no benign role -> flagged (the curated caveats that
    # legitimately disavow them are never passed through this guard).
    assert check_framing_violations("their nationality is unclear")
    assert check_framing_violations("questions about the person's loyalty")


def test_assert_clean_returns_none_on_clean_text():
    assert assert_clean("This work matches Artificial Intelligence and Big Data Technology.") is None
