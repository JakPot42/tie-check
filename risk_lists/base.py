"""base.py -- load the unified set of risk-list entries.

DEMO_MODE (default) returns the bundled illustrative subset (seed_entries). The live path per
list is stubbed to the portfolio's honest-limitation contract: it is present but not exercised
without network access, and raises a clear error rather than fabricating list data.
"""
from __future__ import annotations

import config
from models import RiskListEntry
from risk_lists.seed_entries import SEED_ENTRIES


class RiskListLoadError(RuntimeError):
    pass


def load_all_entries(*, demo_mode: bool | None = None) -> list[RiskListEntry]:
    demo_mode = config.DEMO_MODE if demo_mode is None else demo_mode
    if demo_mode:
        return list(SEED_ENTRIES)
    return _load_live()


def _load_live() -> list[RiskListEntry]:  # pragma: no cover - needs network
    # Live path would fetch and normalize BIS Entity List + OFAC SDN (via GhostTrace's
    # ofac_checker download) + ASPI CDUT MISP galaxy JSON + Canada STRAC NRO list. Built to the
    # standard exception contract; not exercised without network access in this build.
    raise RiskListLoadError(
        "Live risk-list loading requires network access to BIS/OFAC/ASPI/Canada sources; not "
        "available in this environment. Use DEMO_MODE (default) for the bundled subset."
    )


def lists_checked(entries: list[RiskListEntry]) -> list[str]:
    seen = []
    for e in entries:
        label = config.RISK_LISTS[e.list_id]["name"]
        if label not in seen:
            seen.append(label)
    return seen
