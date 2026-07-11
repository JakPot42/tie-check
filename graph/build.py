"""build.py -- collaboration graph (NetworkX) + JSON export with flagged edges highlighted.

Nodes are the queried researcher and the institutions/funders they are tied to; edges are the
ties; an edge is flagged when that institution matched a risk list. CLI-first: the primary
output is a JSON serialization (ASCII-safe, no display dependency). The NetworkX graph is
available for callers that want to render or analyze it.
"""
from __future__ import annotations

import networkx as nx

from models import VettingReport


def build_graph(report: VettingReport) -> nx.MultiDiGraph:
    g = nx.MultiDiGraph()
    subj = report.subject.openalex_id
    g.add_node(subj, kind="researcher", label=report.subject.display_name)
    flagged_targets = {f.tie.target_name for f in report.flags}
    for flag in report.flags:
        t = flag.tie
        g.add_node(t.target_name, kind=t.target_kind, label=t.target_name, flagged=True)
        g.add_edge(subj, t.target_name, tie_type=t.tie_type, count=t.count,
                   flagged=True, list=flag.matched_entry.list_id,
                   confidence=flag.match_confidence)
    return g


def to_json(report: VettingReport) -> dict:
    subj = report.subject
    nodes = [{"id": subj.openalex_id, "kind": "researcher", "label": subj.display_name,
              "flagged": False}]
    seen = {subj.openalex_id}
    edges = []
    for flag in report.flags:
        t = flag.tie
        if t.target_name not in seen:
            nodes.append({"id": t.target_name, "kind": t.target_kind, "label": t.target_name,
                          "flagged": True})
            seen.add(t.target_name)
        edges.append({"source": subj.openalex_id, "target": t.target_name,
                      "tie_type": t.tie_type, "count": t.count, "flagged": True,
                      "list": flag.matched_entry.list_id, "confidence": flag.match_confidence})
    return {"nodes": nodes, "edges": edges}
