"""tie_score.py -- deterministic per-tie attributes and flag ranking. The decision module.

Proven, not merely stated, to key only on institutional signals: its scoring function takes
only (entry, tie), and a purity test asserts this module's source never references an
organization's location or a person's identity attributes. The signal is exclusively the list
entry's own category plus the documented conduct (recency, frequency) -- never any attribute
of a person.

This produces per-tie descriptive attributes and a ranking key for ordering flags within one
report. It never produces a person-level aggregate.
"""
from __future__ import annotations

from dataclasses import dataclass

# Severity ordering used ONLY to rank flags within a single report. Keys are the risk lists'
# OWN category bands, lowercased. Unknown bands take a neutral middle rank.
_TIER_SEVERITY = {
    "very high risk": 4,
    "high risk": 3,
    "sdn": 4,
    "entity list": 3,
    "listed": 3,
    "named research organization": 3,
    "medium risk": 2,
    "low risk": 1,
}
_DEFAULT_SEVERITY = 2


def _severity(category: str) -> int:
    return _TIER_SEVERITY.get(category.strip().lower(), _DEFAULT_SEVERITY)


@dataclass
class TieScore:
    tier: str
    recency: int | None
    frequency: int
    rank_key: tuple


def score_flag(entry, tie) -> TieScore:
    """Per-tie descriptive attributes from the list entry's own band and the documented conduct.

    entry: a RiskListEntry (its `category` is the list's own severity band).
    tie:   a Tie (its `last_year`/`count` are the documented conduct).
    Returns a TieScore whose rank_key orders flags by band severity, then recency, then frequency.
    """
    rank_key = (_severity(entry.category), tie.last_year or 0, tie.count)
    return TieScore(tier=entry.category, recency=tie.last_year, frequency=tie.count, rank_key=rank_key)


def rank_flags(flags: list) -> list:
    """Return flags ordered most-significant first, by the per-tie rank_key. Ordering only --
    no aggregate is computed across flags, and no per-person number is produced."""
    return sorted(flags, key=lambda f: score_flag(f.matched_entry, f.tie).rank_key, reverse=True)
