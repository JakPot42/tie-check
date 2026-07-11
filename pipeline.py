"""pipeline.py -- orchestrate one vetting run into a VettingReport.

Data flow: resolve researcher -> fetch ties -> match each tie's organization against the
unified risk-list index (ROR-exact preferred, fuzzy fallback) -> per matched entry, build a
RiskFlag with the work's sensitive-tech topic -> rank flags. No aggregation; no person score.
"""
from __future__ import annotations

import config
from classify import sensitive_tech
from matching.institution_match import match_institution
from models import Institution, RiskFlag, VettingReport
from resolve import openalex_client
from risk_lists import base as risk_lists
from scoring import tie_score


def run_vetting(query: str, access_date: str, *, demo_mode: bool | None = None) -> VettingReport:
    demo_mode = config.DEMO_MODE if demo_mode is None else demo_mode
    entries = risk_lists.load_all_entries(demo_mode=demo_mode)
    researcher = openalex_client.resolve_researcher(query, demo_mode=demo_mode)
    ties = openalex_client.fetch_ties(researcher, demo_mode=demo_mode)

    flags: list[RiskFlag] = []
    for tie in ties:
        inst = Institution(ror_id=tie.target_ror_id, display_name=tie.target_name)
        for m in match_institution(inst, entries):
            topic = None
            if tie.evidence:
                topic = sensitive_tech.classify(tie.evidence[0].title, demo_mode=demo_mode)
            flags.append(RiskFlag(
                tie=tie, matched_entry=m.entry, match_method=m.method, match_score=m.score,
                match_confidence=m.confidence, tier=m.entry.category, recency=tie.last_year,
                frequency=tie.count, sensitive_tech=topic, caveat_key="FLAG_NOTE",
            ))

    flags = tie_score.rank_flags(flags)
    coverage = (f"{len(ties)} institutional tie(s) examined across "
                f"{len(risk_lists.lists_checked(entries))} list(s)")
    sources = sorted({e.source_url for e in entries})
    return VettingReport(
        subject=researcher, flags=flags, lists_checked=risk_lists.lists_checked(entries),
        coverage_note=coverage, generated=access_date, tool=config.TOOL_NAME,
        version=config.VERSION, sources=sources,
    )
