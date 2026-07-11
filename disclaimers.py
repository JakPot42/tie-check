"""disclaimers.py -- curated caveat/disclaimer constants, force-attached by the renderer.

These are the human-reviewed framing strings. A flagged-tie block cannot render without its
per-flag caveat. They are deliberately written in tie/institution-subject grammar and avoid
any inference about a person, so they are clean even against the framing guard's lemma layer;
they are NOT scanned in production (the guard scans tool-generated narrative), and their
correctness is guaranteed by the exact-content tests in tests/test_disclaimers.py.
"""
from __future__ import annotations

# --- Standing disclaimers -----------------------------------------------------

SCOPE_DISCLAIMER = (
    "tiecheck reports documented institutional ties that match named public risk-entity lists. "
    "It does not judge any researcher's nationality, background, loyalty, or intent, and it "
    "produces no overall person-level score. Every flag is a checkable tie for a qualified human "
    "to review; a flagged tie does not indicate wrongdoing."
)

HEADER_WHAT_IT_IS = (
    "WHAT THIS REPORT IS\n"
    "  A list of documented institutional ties (co-authorship, affiliation, funding) that\n"
    "  match named public risk-entity lists. Each flag cites a specific checkable fact -- a\n"
    "  co-authorship count, a funding source -- and links to its public source."
)

HEADER_WHAT_IT_IS_NOT = (
    "WHAT THIS REPORT IS NOT\n"
    "  It is not a statement about any researcher's nationality, ethnicity, background,\n"
    "  loyalty, or intent. It produces no overall person-level risk or loyalty score. Every\n"
    "  flag is an institutional tie for human review within a documented compliance process.\n"
    "  The same tie would be flagged for any researcher, regardless of who they are."
)

FOOTER = (
    "This report describes institutional ties, not people. It is decision-support for a\n"
    "documented research-security process (e.g. NSPM-33 disclosure review), not a standalone\n"
    "judgment. The tool flags the tie, not the person, and treats every subject equally. No\n"
    "overall person-level score is produced by design."
)

# --- Per-flag and situational caveats, keyed ----------------------------------

FLAG_NOTE = (
    "Note: This records a documented professional collaboration and its match to a named public "
    "risk list. It is a fact about an institutional tie -- not a statement about the researcher's "
    "nationality, background, loyalty, intent, or character. The same tie would be flagged for "
    "any researcher, regardless of who they are. Institutional collaboration has many legitimate "
    "contexts (open science, conference proceedings, pre-existing partnerships). This is a "
    "checkable tie for a qualified reviewer to assess in full context; it is not a determination "
    "about the person."
)

LOW_CONFIDENCE = (
    "Low-confidence match: the institution identity was matched by fuzzy name similarity, not an "
    "exact identifier. Verify that the affiliation and the list entry refer to the same "
    "organization before any reliance."
)

ABSENCE = (
    "No flagged ties were found against the lists searched, as of the retrieval date. This is not "
    "a clearance or an endorsement: risk-list coverage and bibliographic (OpenAlex) coverage are "
    "both incomplete, and a tie may exist that is not represented in the sources checked here."
)

CAVEATS = {
    "FLAG_NOTE": FLAG_NOTE,
    "LOW_CONFIDENCE": LOW_CONFIDENCE,
    "ABSENCE": ABSENCE,
}


def get_caveat(caveat_key: str | None) -> str:
    if caveat_key is None:
        return ""
    if caveat_key not in CAVEATS:
        raise KeyError(f"Unknown caveat_key: {caveat_key!r}")
    return CAVEATS[caveat_key]
