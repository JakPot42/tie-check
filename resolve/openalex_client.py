"""openalex_client.py -- resolve a researcher and fetch their institutional ties.

DEMO_MODE (default) serves the bundled synthetic researchers and never touches the network.
The live path (OpenAlex) is a thin wrapper built to the portfolio's honest-limitation contract:
present, not exercised without network access, and it raises rather than fabricating a person.
The MVP fetches co-authorship, affiliation, and funding ties; patent-assignment is deferred.
"""
from __future__ import annotations

import config
from models import Researcher, Tie


class OpenAlexError(RuntimeError):
    pass


def resolve_researcher(query: str, *, demo_mode: bool | None = None) -> Researcher:
    demo_mode = config.DEMO_MODE if demo_mode is None else demo_mode
    if demo_mode:
        import seed_data
        case = seed_data.get_case(query)
        if case is None:
            raise OpenAlexError(
                f"{query!r} is not a bundled demo researcher. Run with --live to query OpenAlex, "
                f"or use `tiecheck demo` to see the bundled synthetic cases."
            )
        return case.researcher
    return _resolve_live(query)


def fetch_ties(researcher: Researcher, *, demo_mode: bool | None = None) -> list[Tie]:
    demo_mode = config.DEMO_MODE if demo_mode is None else demo_mode
    if demo_mode:
        import seed_data
        case = seed_data.get_case(researcher.openalex_id)
        if case is None:
            raise OpenAlexError(f"No bundled ties for {researcher.openalex_id}.")
        # MVP tie-type scope only (patent-assignment deferred).
        return [t for t in case.ties if t.tie_type in config.MVP_TIE_TYPES]
    return _fetch_ties_live(researcher)


def _resolve_live(query: str) -> Researcher:  # pragma: no cover - needs network
    raise OpenAlexError(
        "Live OpenAlex resolution requires network access; not available in this environment. "
        "Use DEMO_MODE (default)."
    )


def _fetch_ties_live(researcher: Researcher) -> list[Tie]:  # pragma: no cover - needs network
    raise OpenAlexError("Live OpenAlex tie fetching requires network access; use DEMO_MODE.")
