"""sensitive_tech.py -- classify a WORK's topic against the 11 STRA categories.

This classifies the TOPIC OF A DOCUMENT (a work's title/abstract), never anything about a
person. The return value is constrained to the fixed STRA taxonomy (one of the 11 categories,
or None) -- minimal leak surface, no free text about anyone. DEMO_MODE uses deterministic
keyword matching; the live path asks Claude for a category label and validates it against the
taxonomy, and any Claude free-text is hard-gated by framing_guard.assert_clean before use.
"""
from __future__ import annotations

import config
from framing_guard import assert_clean

# Deterministic keyword -> STRA category map for DEMO_MODE (and as a safe fallback).
_KEYWORDS = {
    "hypersonic": "Advanced Weapons",
    "missile": "Advanced Weapons",
    "weapon": "Advanced Weapons",
    "quantum": "Quantum Science and Technology",
    "entangle": "Quantum Science and Technology",
    "swarm": "Robotics and Autonomous Systems",
    "autonomous": "Robotics and Autonomous Systems",
    "robot": "Robotics and Autonomous Systems",
    "flight control": "Aerospace, Space and Satellite Technology",
    "vehicle guidance": "Aerospace, Space and Satellite Technology",
    "satellite": "Aerospace, Space and Satellite Technology",
    "materials": "Advanced Materials and Manufacturing",
    "machine learning": "Artificial Intelligence and Big Data Technology",
    "big data": "Artificial Intelligence and Big Data Technology",
    "sensor": "Advanced Sensing and Surveillance",
    "surveillance": "Advanced Sensing and Surveillance",
}


def classify(title: str, abstract: str = "", *, demo_mode: bool | None = None) -> str | None:
    """Return one of config.STRA_CATEGORIES for the work, or None if none is identified."""
    demo_mode = config.DEMO_MODE if demo_mode is None else demo_mode
    if demo_mode:
        return _keyword_classify(title, abstract)
    return _claude_classify(title, abstract)


def _keyword_classify(title: str, abstract: str) -> str | None:
    hay = f"{title} {abstract}".lower()
    for kw, category in _KEYWORDS.items():
        if kw in hay:
            return category
    return None


def _claude_classify(title: str, abstract: str) -> str | None:  # pragma: no cover - needs a key
    """Ask Claude for a single STRA category; validate against the taxonomy; gate any free text."""
    try:
        import anthropic
        client = anthropic.Anthropic()
        system = (
            "You classify the TOPIC of a research work into exactly one of a fixed list of "
            "technology areas, or 'none'. You describe only the work's subject matter. Never "
            "mention or infer anything about the authors, their nationality, or their intent."
        )
        prompt = ("Categories:\n- " + "\n- ".join(config.STRA_CATEGORIES) +
                  f"\n\nTitle: {title}\nAbstract: {abstract}\n\nReply with exactly one category "
                  "name from the list, or 'none'.")
        msg = client.messages.create(model=config.CLAUDE_MODEL, max_tokens=60, system=system,
                                     messages=[{"role": "user", "content": prompt}])
        text = "".join(b.text for b in msg.content if hasattr(b, "text")).strip()
        assert_clean(text)                       # hard gate on generated text
        for category in config.STRA_CATEGORIES:  # constrain to the taxonomy
            if category.lower() == text.lower():
                return category
        return None
    except Exception:
        # Any failure (including a framing violation) -> fall back to the deterministic classifier.
        return _keyword_classify(title, abstract)
