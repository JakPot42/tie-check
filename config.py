"""config.py -- constants, source metadata, thresholds, scope. No logic.

Single source of truth for every tunable value and every cited risk-list source. US-primary
scope is a first-class constant here, consistent with the portfolio's US-framework grounding.
"""
from __future__ import annotations

import os

TOOL_NAME = "tiecheck"
VERSION = "0.1.0"

# --- DEMO_MODE: permissive parse, portfolio-canonical -------------------------
def _demo_mode(env: dict | None = None) -> bool:
    env = os.environ if env is None else env
    return env.get("DEMO_MODE", "true").strip().lower() not in ("false", "0", "no", "off")


DEMO_MODE = _demo_mode()

# --- Scope (locked) -----------------------------------------------------------
# US-primary. BIS Entity List + OFAC SDN + NSPM-33 disclosure concept are the MVP core;
# ASPI CDUT + Canada STRAC (103 NROs, 11 STRAs) are secondary, well-cited. NOT NATO-wide.
MVP_SCOPE = "US-primary research-security vetting (BIS + OFAC core; ASPI/Canada-STRAC secondary)"

# MVP tie-type scope (locked): patent-assignment deferred if OpenAlex coverage is thin.
MVP_TIE_TYPES = ("CO_AUTHORSHIP", "AFFILIATION", "FUNDING")

# --- Matching thresholds ------------------------------------------------------
# ROR-ID exact match -> HIGH confidence (score 100). Fuzzy name match is a FALLBACK, always
# LOW confidence requiring human verification. Lineage: GhostTrace entity_resolver/ofac_checker.
INSTITUTION_FUZZY_THRESHOLD = 85   # min similarity to surface a fuzzy institution candidate
OFAC_MATCH_THRESHOLD = 90          # GhostTrace's SDN token_sort_ratio cutoff, reused

# --- OpenAlex -----------------------------------------------------------------
OPENALEX_BASE = "https://api.openalex.org"

# --- Anthropic (topic classification only; never decides a flag) --------------
CLAUDE_MODEL = "claude-haiku-4-5-20251001"   # pinned, GO-2 discipline

# --- Risk-list sources (cited; authority labeled; last verified below) --------
SOURCES_LAST_VERIFIED = "2026-07-10"
RISK_LISTS = {
    "BIS_ENTITY": {
        "name": "BIS Entity List", "authority": "US government",
        "url": "https://www.bis.doc.gov/index.php/policy-guidance/lists-of-parties-of-concern/entity-list",
    },
    "OFAC_SDN": {
        "name": "OFAC Specially Designated Nationals (SDN) List", "authority": "US government",
        "url": "https://sanctionssearch.ofac.treas.gov/",
    },
    "ASPI_CDUT": {
        "name": "ASPI China Defence Universities Tracker", "authority": "allied think tank",
        "url": "https://unitracker.aspi.org.au/",
    },
    "CANADA_NRO": {
        "name": "Canada STRAC Named Research Organizations", "authority": "Canada government",
        "url": "https://science.gc.ca/site/science/en/safeguarding-your-research/guidelines-and-tools-implement-research-security/named-research-organizations",
    },
}

# --- Canada STRAC Sensitive Technology Research Areas (11) --------------------
# Reused as the sensitive-tech classification taxonomy. Transcribed from Canada's published
# STRA list; treat as the taxonomy anchor, verify against the source before external reliance.
STRA_CATEGORIES = (
    "Advanced Digital Infrastructure Technology",
    "Advanced Energy Technology",
    "Advanced Materials and Manufacturing",
    "Advanced Sensing and Surveillance",
    "Advanced Weapons",
    "Aerospace, Space and Satellite Technology",
    "Artificial Intelligence and Big Data Technology",
    "Human-Machine Integration",
    "Life Science Technology",
    "Quantum Science and Technology",
    "Robotics and Autonomous Systems",
)
