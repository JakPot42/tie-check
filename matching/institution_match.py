"""institution_match.py -- match a tie's target organization against the risk-list index.

ROR-ID exact match is preferred (HIGH confidence, score 100). A fuzzy name match is a FALLBACK
only, always LOW confidence requiring human verification -- GhostTrace's candidates-only
posture, applied to institutions. Per-list thresholds (OFAC uses its own higher cutoff).
"""
from __future__ import annotations

from dataclasses import dataclass

import config
from matching.names import similarity
from models import Institution, RiskListEntry

# Per-list fuzzy thresholds; unlisted lists use the general institution threshold.
_LIST_THRESHOLD = {"OFAC_SDN": config.OFAC_MATCH_THRESHOLD}


def _threshold(list_id: str) -> int:
    return _LIST_THRESHOLD.get(list_id, config.INSTITUTION_FUZZY_THRESHOLD)


@dataclass
class MatchResult:
    entry: RiskListEntry
    method: str          # "ROR_EXACT" | "FUZZY"
    score: int           # 0-100
    confidence: str      # "HIGH" | "LOW"
    matched_string: str  # the institution string that matched (for reviewer transparency)


def match_institution(inst: Institution, entries: list[RiskListEntry]) -> list[MatchResult]:
    """Return every risk-list entry this institution matches, best-per-list.

    An ROR-exact match wins outright for that list. Otherwise a fuzzy name match at or above
    the list's threshold is returned as a LOW-confidence candidate.
    """
    best: dict[str, MatchResult] = {}
    for entry in entries:
        # 1. ROR-exact -- an identifier match, HIGH confidence.
        if inst.ror_id and entry.ror_id and inst.ror_id == entry.ror_id:
            best[entry.list_id] = MatchResult(entry, "ROR_EXACT", 100, "HIGH", inst.display_name)
            continue
        # 2. Fuzzy name fallback -- LOW confidence, verify identity first.
        existing = best.get(entry.list_id)
        if existing and existing.method == "ROR_EXACT":
            continue  # never downgrade an exact match on the same list
        score = int(round(similarity(inst.display_name, entry.entry_name)))
        if score >= _threshold(entry.list_id):
            if not existing or score > existing.score:
                best[entry.list_id] = MatchResult(entry, "FUZZY", score, "LOW", inst.display_name)
    return list(best.values())
