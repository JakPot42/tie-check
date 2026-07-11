"""seed_data.py -- SYNTHETIC demo researchers and their ties. No real person is implicated.

Per DESIGN.md Part 4 #10: demo researchers are clearly-labeled synthetic (invented name +
OpenAlex id), tied to REAL public-list institutions, so the shipped demo exercises a real list
match without ever flagging a real named person. Every demo researcher's display_name ends
"(synthetic)" and every id is under the reserved DEMO- namespace. Scope: research collaboration.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from models import EvidenceItem, Researcher, Tie, TieType


@dataclass
class DemoCase:
    researcher: Researcher
    ties: list = field(default_factory=list)   # list[Tie]


def _work(title, wid, year):
    return EvidenceItem(title=title, url=f"https://openalex.org/{wid}", work_id=wid,
                        venue="Synthetic Proceedings", year=year)


CASES: dict[str, DemoCase] = {
    # A researcher with two flagged institutional ties + two clean ties.
    "DEMO-A0001": DemoCase(
        researcher=Researcher(openalex_id="DEMO-A0001", display_name="Dr. Demo A (synthetic)"),
        ties=[
            Tie(researcher_openalex_id="DEMO-A0001", target_kind="institution",
                target_name="National University of Defense Technology", tie_type=TieType.CO_AUTHORSHIP,
                first_year=2018, last_year=2022, count=3, evidence=[
                    _work("Hypersonic vehicle guidance and control", "W-demo-101", 2018),
                    _work("Autonomous swarm coordination methods", "W-demo-102", 2021),
                    _work("Adaptive flight control under uncertainty", "W-demo-103", 2022)]),
            Tie(researcher_openalex_id="DEMO-A0001", target_kind="institution",
                target_name="Northwestern Polytechnical University", tie_type=TieType.CO_AUTHORSHIP,
                first_year=2020, last_year=2021, count=2, evidence=[
                    _work("Quantum key distribution over free space", "W-demo-201", 2020),
                    _work("Entanglement-based secure links", "W-demo-202", 2021)]),
            Tie(researcher_openalex_id="DEMO-A0001", target_kind="institution",
                target_name="University of Example (synthetic, unlisted)", tie_type=TieType.AFFILIATION,
                first_year=2015, last_year=2023, count=8, evidence=[
                    _work("General materials characterization review", "W-demo-301", 2023)]),
            Tie(researcher_openalex_id="DEMO-A0001", target_kind="funder",
                target_name="Demonstration National Science Fund (synthetic, unlisted)",
                tie_type=TieType.FUNDING, first_year=2019, last_year=2022, count=1, evidence=[
                    _work("Grant-funded materials study", "W-demo-401", 2019)]),
        ],
    ),
    # A researcher with only clean ties -> exercises the ABSENCE report.
    "DEMO-B0002": DemoCase(
        researcher=Researcher(openalex_id="DEMO-B0002", display_name="Dr. Demo B (synthetic)"),
        ties=[
            Tie(researcher_openalex_id="DEMO-B0002", target_kind="institution",
                target_name="University of Example (synthetic, unlisted)", tie_type=TieType.AFFILIATION,
                first_year=2016, last_year=2024, count=12, evidence=[
                    _work("Open science methods in cell biology", "W-demo-501", 2024)]),
        ],
    ),
}

_NAME_TO_ID = {c.researcher.display_name.lower(): pid for pid, c in CASES.items()}


def get_case(query: str) -> DemoCase | None:
    if query in CASES:
        return CASES[query]
    return CASES.get(_NAME_TO_ID.get(query.strip().lower(), ""), None)


def all_ids() -> list[str]:
    return list(CASES)
