"""seed_entries.py -- a bundled, clearly-labeled ILLUSTRATIVE SUBSET of real public entries.

These are REAL, publicly-documented institutions from the named public trackers (ASPI China
Defence Universities Tracker, BIS Entity List, Canada STRAC Named Research Organizations), used
so a synthetic demo researcher can produce a real list match. This is NOT the full lists -- the
live loaders (stubbed in this build) would fetch the complete published data. Every entry cites
its list's source URL; verify against the source before any external reliance (portfolio
VERIFY discipline).

No ROR IDs are attached to these real institutions -- fabricating a specific ROR onto a real
university would assert a false fact, so demo matches run through the fuzzy/LOW-confidence path
(the honest common case). ROR-exact HIGH matching is exercised with synthetic data in
tests/test_matching.py.
"""
from __future__ import annotations

import config
from models import RiskListEntry

_D = config.SOURCES_LAST_VERIFIED


def _entry(list_id: str, name: str, category: str, ref: str) -> RiskListEntry:
    meta = config.RISK_LISTS[list_id]
    return RiskListEntry(
        list_id=list_id, entry_name=name, entry_ref=ref, category=category,
        authority=meta["authority"], source_url=meta["url"], retrieved_date=_D, ror_id=None,
    )


# Illustrative subset. Several institutions legitimately appear on more than one list -> more
# than one entry -> more than one flag for the same tie (each independently sourced).
SEED_ENTRIES: list[RiskListEntry] = [
    _entry("ASPI_CDUT", "National University of Defense Technology", "very high risk", "nudt"),
    _entry("CANADA_NRO", "National University of Defense Technology", "named research organization", "nudt"),
    _entry("ASPI_CDUT", "Northwestern Polytechnical University", "very high risk", "nwpu"),
    _entry("BIS_ENTITY", "Northwestern Polytechnical University", "Entity List", "nwpu"),
    _entry("ASPI_CDUT", "Beijing Institute of Technology", "very high risk", "bit"),
    _entry("CANADA_NRO", "Beijing Institute of Technology", "named research organization", "bit"),
    _entry("ASPI_CDUT", "Harbin Institute of Technology", "very high risk", "hit"),
    _entry("BIS_ENTITY", "Harbin Institute of Technology", "Entity List", "hit"),
    # One OFAC-style entry so the OFAC leg is present in the unified index (name-matched).
    _entry("OFAC_SDN", "Demonstration Sanctioned Research Institute", "listed", "demo-sdn-1"),
]
