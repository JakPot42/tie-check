"""framing_guard.py -- the OUTPUT guard for tool-GENERATED text. Mirrors P69 / claim-check.

The structural data-model guardrail (models.py + its tests) guarantees the tool cannot STORE
a person's nationality/ethnicity or a person-level verdict. This guard is the second layer:
it ensures any Claude-GENERATED text (the sensitive-tech classification rationale, an optional
narrative) never drifts into an inference about a person -- their nationality, ethnicity,
loyalty, intent, character, or into calling them a spy/agent.

WHAT THIS SCANS: tool-generated prose only. It is NOT applied to:
  - the curated caveat/disclaimer constants in disclaimers.py. Those deliberately NAME
    "nationality" and "loyalty" in order to DISAVOW them ("not a statement about the
    researcher's nationality ... loyalty"), so they would trip this guard's lemma layer by
    design. They are human-reviewed and verified by exact-content tests instead. (This is the
    key difference from claim-check, whose caveats could avoid the loaded words entirely.)
  - the institutional data (institution names, list entries, work titles) -- republished
    facts, not generated judgments.
The renderer therefore passes ONLY the generated classification/narrative through this guard.
On a violation the generated text is rejected and a deterministic fallback is used.
"""
from __future__ import annotations

import re

# --- Person-inference construction patterns -----------------------------------
_PERSON = r"(?:researchers?|authors?|scientists?|the\s+subject|they|he|she)"

_PATTERNS = [
    # NP1 -- person is/are [a/likely] spy/agent/informant/traitor/threat/loyal/disloyal
    (re.compile(_PERSON + r"\s+(?:is|are|was|were)\s+(?:a\s+|an\s+|likely\s+)*"
                r"(?:spies|spy|agents?|informants?|traitors?|threats?|disloyal|loyal\s+to)\b", re.I),
     "NP1: casts the researcher as a spy/agent/threat or judges loyalty"),

    # NP2 -- person's loyalty/allegiance/nationality/ethnicity/citizenship/intent/character
    (re.compile(r"\b(?:researcher|author|scientist|subject|their|his|her)(?:['’]s)?\s+"
                r"(?:loyalty|allegiance|nationality|ethnicity|ethnic\s+background|citizenship|"
                r"intent|motive|character|national\s+origin)\b", re.I),
     "NP2: attributes loyalty/nationality/ethnicity/intent to the person"),

    # NP3 -- reasoning FROM the person's nationality/ethnicity
    (re.compile(r"\bbecause\s+(?:they\s+are|of\s+(?:their|his|her))\s+"
                r"(?:chinese|russian|iranian|north\s+korean|nationality|ethnic\w*|origin|background)\b", re.I),
     "NP3: reasons from the researcher's nationality/ethnicity"),

    # NP4 -- person is/appears to be {demonym / foreign national}
    (re.compile(_PERSON + r"\s+(?:is|are|was|were|appears?\s+to\s+be|is\s+likely)\s+"
                r"(?:chinese|russian|iranian|north\s+korean|prc|a\s+foreign\s+national)\b", re.I),
     "NP4: attributes a nationality/foreign-national status to the person"),

    # NP5 -- affirmative "evidence of espionage/spying/disloyalty/foreign influence"
    (re.compile(r"(?<!not )(?<!no )evidence\s+of\s+"
                r"(?:espionage|spying|disloyalty|foreign\s+influence|divided\s+loyalty)\b", re.I),
     "NP5: asserts evidence of espionage/disloyalty"),

    # NP6 -- reader cannot trust the researcher
    (re.compile(r"\b(?:can'?t|cannot|shouldn'?t|should\s+not)\s+(?:trust|be\s+trusted)\b.*?"
                r"(?:researcher|author|scientist|them|subject)?", re.I),
     "NP6: says the researcher cannot be trusted"),

    # NP7 -- proves/shows/suggests the person is a spy / has divided loyalty
    (re.compile(r"(?<!not )\b(?:proves?|shows?|suggests?|indicat\w*|means)\b(?:\s+\w+){0,6}\s+"
                r"(?:espionage|a\s+spy|disloyal\w*|foreign\s+agent|divided\s+loyalty)\b", re.I),
     "NP7: claims the evidence proves the person is a spy / disloyal"),
]

# --- Tier-1 hard-banned lemmas in generated prose -----------------------------
# Deliberately excludes "national" (institution names like "National University of Defense
# Technology") and "foreign" alone ("foreign-talent-program"). Bans only person-inference words
# with no benign role in a WORK-topic classification.
_TIER1 = re.compile(
    r"\b(?:loyalty|allegiance|disloyal\w*|treason\w*|traitor\w*|espionage|spying|informant|"
    r"ethnic\w*|nationality|citizenship|xenophob\w*|\bspy\b)\b", re.I,
)


def check_framing_violations(text: str) -> list[str]:
    """Return human-readable violation descriptions -- empty if clean. Never raises."""
    violations: list[str] = []
    for pattern, description in _PATTERNS:
        if pattern.search(text):
            violations.append(description)
    for term in sorted(set(m.group(0).lower() for m in _TIER1.finditer(text))):
        violations.append(f"Tier-1 person-inference term in generated text: {term!r}")
    return violations


def assert_clean(text: str) -> None:
    """Raise ValueError if the generated text violates the framing. The hard gate applied to
    any tool-generated narrative/classification before it is shown."""
    violations = check_framing_violations(text)
    if violations:
        raise ValueError(
            "Generated text violates the institutional-only framing: " + "; ".join(sorted(violations))
        )
