"""templates.py -- render one RiskFlag to a text block.

Tie/institution-subject grammar throughout. Every block force-attaches FLAG_NOTE (the "this is
a tie, not a statement about the person" caveat), and a FUZZY/LOW match additionally attaches
LOW_CONFIDENCE. Interpolates only institutional facts + resolvable source links.
"""
from __future__ import annotations

import config
import disclaimers
from models import RiskFlag


def _evidence_lines(flag: RiskFlag, limit: int = 5) -> str:
    lines = []
    for ev in flag.tie.evidence[:limit]:
        venue = f", {ev.venue}" if ev.venue else ""
        year = f" ({ev.year})" if ev.year else ""
        lines.append(f'      - "{ev.title}"{venue}{year}   {ev.url}')
    extra = len(flag.tie.evidence) - limit
    if extra > 0:
        lines.append(f"      - ... and {extra} more")
    return "\n".join(lines)


def render_flag_block(flag: RiskFlag) -> str:
    e = flag.matched_entry
    list_name = config.RISK_LISTS[e.list_id]["name"]
    tt = flag.tie.tie_type.replace("_", "-")
    yrs = (f"{flag.tie.first_year}-{flag.tie.last_year}"
           if flag.tie.first_year and flag.tie.last_year else "years n/a")

    if flag.match_method == "ROR_EXACT":
        basis = "ROR-ID exact match"
    else:
        basis = (f'fuzzy name match {flag.match_score}/100 of the affiliation string '
                 f'"{flag.tie.target_name}" to the list entry')

    sens = flag.sensitive_tech or "none identified"

    block = (
        f"FLAGGED TIE -- {tt} with {flag.tie.target_name}\n"
        f"  Institution:   {flag.tie.target_name}"
        f"{' (ROR ' + flag.tie.target_ror_id + ')' if flag.tie.target_ror_id else ''}\n"
        f"  On risk list:  {list_name} [{e.authority}] -- entry \"{e.entry_name}\" [{e.category}]\n"
        f"                 source: {e.source_url}   (list retrieved {e.retrieved_date})\n"
        f"  Documented conduct: {flag.tie.count} work(s), {yrs}:\n"
        f"{_evidence_lines(flag)}\n"
        f"  Match basis:   {basis}   [confidence: {flag.match_confidence}]\n"
        f"  Tie attributes: tier {e.category} (the list's own categorization); "
        f"most recent {flag.recency}; frequency {flag.frequency} work(s).\n"
        f"  Sensitive-tech relevance: {sens}  (topic of the work, not the researcher)\n\n"
        f"  {disclaimers.FLAG_NOTE}"
    )
    if flag.match_confidence == "LOW":
        block += f"\n\n  {disclaimers.LOW_CONFIDENCE}"
    return block
