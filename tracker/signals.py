"""Reading risk signals out of the week's notes.

`keywords` is the baseline: a word list per signal, the way a shared tracker's "flag words" work.
`guard` keeps a model-reported signal only when its quote is really in the note it cites, so every
signal on the board points at a sentence someone wrote.
"""

from __future__ import annotations

import re

from .library import SIGNALS

TYPES = list(SIGNALS)

WORDS = {
    "champion_change": r"\b(leave|left|notice|last day|moved over|another agency|taking over)\b",
    "owner_hesitation": r"\b(push|pause|paused|hold off|revisit|not sure|not convinced|cost|price)\b",
    "staff_pushback": r"\b(themselves|switched .* off|not using|on paper|do not trust|nervous|go around)\b",
    "customer_dependency": r"\b(waiting|still waiting|has not|not sent|rejected|stuck|pending|IT contractor)\b",
    "scope_change": r"\b(add|adding)\b.*\b(branch|branches|nursing|intake)\b",
    "competing_priority": r"\b(survey|audit|payroll|holiday|holidays|busiest)\b",
    "quality_complaint": r"\b(complain|complained|upset|not cleared|real person|hung up)\b",
}


def keywords(case: dict) -> list[dict]:
    out = []
    for n in case["notes"]:
        for sig, pat in WORDS.items():
            m = re.search(pat, n["text"], flags=re.I)
            if m:
                out.append({"signal": sig, "note": n["id"], "quote": m.group(0)})
    return out


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("“", '"').replace("”", '"').replace("’", "'")).strip().lower()


def guard(case: dict, reported: list[dict]) -> tuple[list[dict], list[dict]]:
    """Split reported signals into kept (quote found in the cited note, known type) and dropped."""
    notes = {n["id"]: _norm(n["text"]) for n in case["notes"]}
    kept, dropped = [], []
    for s in reported:
        q = _norm(s.get("quote", ""))
        ok = s.get("signal") in TYPES and s.get("note") in notes and len(q) >= 3 and q in notes[s["note"]]
        (kept if ok else dropped).append(s)
    return kept, dropped
