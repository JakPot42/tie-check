"""render.py -- assemble the full report (text + JSON).

Header (what-it-is / what-it-is-not) + ranked flag blocks (or an absence block) + footer. No
count, no score, no summary line -- ranked, sourced ties are the whole product (locked #2).
Coverage is a descriptive string. JSON export carries the identical disclaimers (P47 lesson).

The framing guard is applied only to an optional tool-generated narrative -- never to the
curated caveats (which name nationality/loyalty to disavow them) or the institutional data.
"""
from __future__ import annotations

import config
import disclaimers
from framing_guard import assert_clean
from models import VettingReport
from report.templates import render_flag_block

_RULE = "-" * 74


def _header(report: VettingReport) -> str:
    s = report.subject
    checks = ", ".join(report.lists_checked) or "(none)"
    return (
        "RESEARCH-SECURITY TIE REPORT\n"
        f"Subject:    {s.display_name}  (OpenAlex {s.openalex_id})\n"
        f"Lists:      {checks}\n"
        f"Coverage:   {report.coverage_note}\n"
        f"Generated:  {report.generated}   Tool: {report.tool} v{report.version}\n\n"
        f"{disclaimers.HEADER_WHAT_IT_IS}\n\n"
        f"{disclaimers.HEADER_WHAT_IT_IS_NOT}"
    )


def _footer() -> str:
    return f"{_RULE}\n{disclaimers.FOOTER}\n{_RULE}"


def render_text(report: VettingReport, narrative: str | None = None) -> str:
    parts = [_header(report), _RULE]
    if report.flags:
        for flag in report.flags:
            parts.append(render_flag_block(flag))
            parts.append("")
    else:
        parts.append("NO FLAGGED TIES FOUND\n  " + disclaimers.ABSENCE)
        parts.append("")
    if narrative:
        safe = _gate(narrative)
        if safe:
            parts.append("PLAIN-LANGUAGE SUMMARY (generated)\n  " + safe)
            parts.append("")
    parts.append(_footer())
    return "\n".join(parts)


def _gate(narrative: str) -> str | None:
    try:
        assert_clean(narrative)
        return narrative
    except ValueError:
        return None


def to_json(report: VettingReport, narrative: str | None = None) -> dict:
    return {
        "tool": report.tool,
        "version": report.version,
        "generated": report.generated,
        "subject": {"openalex_id": report.subject.openalex_id,
                    "display_name": report.subject.display_name,
                    "orcid": report.subject.orcid},
        "lists_checked": report.lists_checked,
        "coverage_note": report.coverage_note,
        "flags": [
            {
                "tie_type": f.tie.tie_type,
                "institution": f.tie.target_name,
                "list": config.RISK_LISTS[f.matched_entry.list_id]["name"],
                "authority": f.matched_entry.authority,
                "list_entry": f.matched_entry.entry_name,
                "list_category": f.matched_entry.category,
                "source_url": f.matched_entry.source_url,
                "match_method": f.match_method,
                "match_score": f.match_score,
                "match_confidence": f.match_confidence,
                "recency": f.recency,
                "frequency": f.frequency,
                "sensitive_tech": f.sensitive_tech,
                "evidence": [{"title": ev.title, "url": ev.url, "year": ev.year}
                             for ev in f.tie.evidence],
                "caveat": disclaimers.get_caveat(f.caveat_key),
            }
            for f in report.flags
        ],
        "sources": report.sources,
        "disclaimers": {
            "scope": disclaimers.SCOPE_DISCLAIMER,
            "what_it_is": disclaimers.HEADER_WHAT_IT_IS,
            "what_it_is_not": disclaimers.HEADER_WHAT_IT_IS_NOT,
            "footer": disclaimers.FOOTER,
            "absence": disclaimers.ABSENCE,
        },
        "narrative": _gate(narrative) if narrative else None,
        # No count / score / aggregate key exists here by design (locked #2).
    }
