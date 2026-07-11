"""names.py -- normalized-name similarity, vendored from GhostTrace's entity_resolver.

Faithful reuse of the portfolio's entity-resolution lineage (GhostTrace -> tech-scanner ->
PatientFusion -> entity-graph): normalize_name + a 3-measure max similarity (direct /
token-sort / token-set). Vendored rather than cross-repo-imported, the same way the lineage
has been carried between repos before. Institution-appropriate suffix set (light -- academic
words like "university"/"institute" are meaningful and are NOT stripped).
"""
from __future__ import annotations

from difflib import SequenceMatcher

# Only generic corporate suffixes; never academic words.
_SUFFIXES = {"inc", "llc", "ltd", "co", "corp", "corporation", "gmbh", "plc", "llp", "pte"}


def normalize_name(name: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch == " " else " " for ch in name.lower())
    tokens = cleaned.split()
    if tokens and tokens[0] == "the":
        tokens = tokens[1:]
    while tokens and tokens[-1] in _SUFFIXES:
        tokens = tokens[:-1]
    return " ".join(tokens)


def similarity(a: str, b: str) -> float:
    """0-100 similarity between two names, max of three measures (word order / partial overlap
    should not defeat a genuine match)."""
    na, nb = normalize_name(a), normalize_name(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 100.0
    direct = SequenceMatcher(None, na, nb).ratio()
    ta, tb = na.split(), nb.split()
    token_sort = SequenceMatcher(None, " ".join(sorted(ta)), " ".join(sorted(tb))).ratio()
    sa, sb = set(ta), set(tb)
    token_set = len(sa & sb) / len(sa | sb) if (sa | sb) else 0.0
    return max(direct, token_sort, token_set) * 100
