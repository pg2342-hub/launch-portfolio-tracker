"""The made-up launch portfolio: 30 home care agencies, each a snapshot as of Monday, Nov 30, 2026.

The first 12 (A01 to A12) are the portfolio shown on the demo page. All 30 are the eval cases: each
has milestones, usage, tickets and the last two weeks of notes, and a label saying which risk signals
the notes really contain. Nothing here describes a real agency, person or customer.

    python -m tracker.portfolio      # writes data/cases.jsonl
"""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

from . import library

TODAY = date(2026, 11, 30)
ROOT = Path(__file__).resolve().parent.parent

# key, label, days relative to go-live, stage
MILESTONES = [
    ("kickoff", "Kickoff call", -42, "kickoff"),
    ("goals", "Owner goals", -40, "kickoff"),
    ("emr", "EMR access", -35, "connection"),
    ("phone", "Phone forwarding", -30, "connection"),
    ("rules", "Scheduling rules", -24, "configuration"),
    ("contacts", "Escalation contacts", -22, "configuration"),
    ("roster", "Caregiver roster sync", -20, "configuration"),
    ("channel", "Channel tests", -12, "testing"),
    ("escalation", "Escalation tests", -10, "testing"),
    ("managers", "Manager training", -5, "go-live"),
    ("schedulers", "Scheduler training", -4, "go-live"),
    ("announce", "Caregiver and client notice", -2, "go-live"),
    ("live", "Go-live", 0, "go-live"),
    ("review2", "Week 2 owner review", 14, "ramp"),
    ("review4", "Week 4 owner review", 28, "ramp"),
]
STAGES = ["kickoff", "connection", "configuration", "testing", "go-live", "ramp"]

PEOPLE = [
    ("Renee", "Marisol"), ("Tom", "Dana"), ("Grace", "Lucia"), ("Paul", "Keisha"), ("Anita", "Joy"),
    ("Mark", "Priya"), ("Helen", "Rosa"), ("Victor", "Amy"), ("Linda", "Fatima"), ("Sam", "Nadia"),
]

# id, name, branches, EMR, go-live (days from today), go-live first planned (days) or None,
# overdue milestone keys, days since last customer touch, escalation test run (passed, total) or None,
# weekly usage after go-live [(share of after-hours calls the agent closed, %), scheduler logins], open tickets
# [(title, age in days)], notes [("risk", signal, wording) | ("decoy", n) | ("neutral", n)]
SPECS = [
    ("A01", "Harbor Pine Home Care", 1, "HHAeXchange", -21, None, [], 3, None, [(72, 9), (78, 10), (81, 10)], [], [("neutral", 6), ("decoy", 5), ("neutral", 4)]),
    ("A02", "Northgate Care Partners", 6, "WellSky", 9, None, ["escalation"], 2, (11, 14), [], [], [("neutral", 1), ("risk", "customer_dependency", 4), ("neutral", 2)]),
    ("A03", "Silver Maple In-Home Care", 1, "AxisCare", 26, None, [], 4, None, [], [], [("neutral", 0), ("risk", "champion_change", 0), ("decoy", 2)]),
    ("A04", "Bayside Companion Care", 1, "AlayaCare", -35, None, [], 5, None, [(80, 8), (76, 8), (68, 6), (61, 5), (58, 4)], [], [("neutral", 6), ("risk", "staff_pushback", 0)]),
    ("A05", "Lantern Home Aides", 1, "HHAeXchange", 33, None, ["emr"], 6, None, [], [], [("neutral", 0), ("risk", "customer_dependency", 0)]),
    ("A06", "Bluebird Senior Care", 3, "WellSky", 4, None, [], 1, (14, 14), [], [], [("decoy", 0), ("decoy", 1), ("neutral", 3)]),
    ("A07", "Rivermark Home Care", 1, "AxisCare", 12, None, [], 11, None, [], [], [("neutral", 8), ("risk", "owner_hesitation", 4)]),
    ("A08", "Hearth and Hand Care", 1, "AlayaCare", -10, None, [], 2, None, [(74, 7), (77, 7)], [], [("neutral", 5), ("risk", "quality_complaint", 3)]),
    ("A09", "Juniper Street Home Care", 4, "HHAeXchange", 21, 14, [], 3, None, [], [], [("neutral", 8), ("decoy", 7)]),
    ("A10", "Clearwater Companions", 1, "WellSky", 40, None, [], 2, None, [], [], [("neutral", 0)]),
    ("A11", "Oak and Ivy Home Care", 1, "HHAeXchange", -28, None, [], 4, None, [(70, 6), (75, 7), (79, 7), (80, 7)], [], [("decoy", 10), ("neutral", 6)]),
    ("A12", "Meadowlark Home Care", 2, "AxisCare", 6, None, [], 2, (14, 14), [], [], [("neutral", 9), ("risk", "scope_change", 0)]),
    ("B13", "Copper Kettle Home Care", 1, "HHAeXchange", 20, None, [], 3, None, [], [], [("neutral", 8), ("risk", "owner_hesitation", 0)]),
    ("B14", "Westbrook Care at Home", 1, "WellSky", 10, None, [], 2, None, [], [], [("risk", "owner_hesitation", 1), ("decoy", 3)]),
    ("B15", "Pinecrest Home Helpers", 1, "AlayaCare", -14, None, [], 3, None, [(70, 5), (72, 5)], [], [("decoy", 0), ("decoy", 2), ("neutral", 6)]),
    ("B16", "Tidewater Home Care", 1, "AxisCare", 3, None, [], 1, (14, 14), [], [], [("neutral", 3), ("risk", "staff_pushback", 3)]),
    ("B17", "Foxglove Senior Care", 1, "HHAeXchange", -21, None, [], 4, None, [(76, 6), (74, 6), (73, 6)], [], [("risk", "staff_pushback", 1), ("decoy", 8)]),
    ("B18", "Stonebridge Care Group", 3, "WellSky", -28, None, [], 2, None, [(78, 9), (79, 9), (80, 9), (79, 8)], [], [("risk", "staff_pushback", 4), ("risk", "quality_complaint", 0)]),
    ("B19", "Highland Home Companions", 1, "HHAeXchange", 30, None, [], 5, None, [], [], [("neutral", 0), ("risk", "customer_dependency", 1)]),
    ("B20", "Ridgeview Home Care", 1, "AlayaCare", 18, None, ["roster"], 4, None, [], [], [("risk", "customer_dependency", 2), ("risk", "champion_change", 1)]),
    ("B21", "Sunfield Home Care", 2, "WellSky", 22, None, ["emr"], 3, None, [], [], [("risk", "customer_dependency", 3), ("decoy", 9)]),
    ("B22", "Bellwood Care Partners", 1, "AxisCare", 11, None, [], 2, None, [], [], [("neutral", 2), ("risk", "champion_change", 2)]),
    ("B23", "Larkspur Home Care", 1, "HHAeXchange", 5, None, [], 1, (14, 14), [], [], [("risk", "champion_change", 3), ("neutral", 3)]),
    ("B24", "Cobblestone Senior Care", 1, "WellSky", 25, None, [], 5, None, [], [], [("risk", "champion_change", 4), ("risk", "competing_priority", 3)]),
    ("B25", "Evergreen Hearth Care", 2, "AlayaCare", 13, None, [], 3, None, [], [], [("neutral", 1), ("risk", "scope_change", 1)]),
    ("B26", "Quarry Lane Home Care", 1, "AxisCare", -7, None, [], 2, None, [(71, 6)], [], [("risk", "scope_change", 2), ("neutral", 6)]),
    ("B27", "Morningside Home Aides", 1, "HHAeXchange", 6, None, [], 2, (14, 14), [], [], [("neutral", 9), ("risk", "competing_priority", 1)]),
    ("B28", "Willowbend Care", 1, "WellSky", 27, None, [], 4, None, [], [], [("risk", "competing_priority", 2), ("decoy", 4)]),
    ("B29", "Brookhaven Home Care", 1, "AlayaCare", -14, None, [], 3, None, [(69, 6), (73, 6)], [], [("decoy", 13), ("decoy", 8), ("neutral", 6)]),
    ("B30", "Fairhaven Companion Care", 1, "AxisCare", 19, None, [], 3, None, [], [], [("neutral", 8), ("decoy", 4), ("decoy", 11), ("decoy", 12)]),
]

SOURCES = ["Call note", "Email", "Ticket", "Training log", "Call note"]


def fmt(d: date) -> str:
    return f"{d:%b} {d.day}"


def build(spec: tuple, i: int) -> dict:
    cid, name, branches, emr, golive, first, overdue, touch, esc, usage, tickets, notes = spec
    owner, contact = PEOPLE[i % len(PEOPLE)]
    live = TODAY + timedelta(days=golive)
    ms = []
    for key, label, rel, stage in MILESTONES:
        due = live + timedelta(days=rel)
        done = due < TODAY and key not in overdue
        ms.append({"key": key, "label": label, "stage": stage, "due": due.isoformat(), "done": done})
    open_ms = [m for m in ms if not m["done"]]
    stage = open_ms[0]["stage"] if open_ms else "ramp"
    if all(m["done"] for m in ms if m["key"] == "live"):
        stage = "ramp"
    fill = {"owner": owner, "contact": contact, "emr": emr}
    out_notes = []
    span = len(notes)
    for n, item in enumerate(notes):
        if item[0] == "risk":
            text = library.RISK[item[1]][item[2]]
        elif item[0] == "decoy":
            text = library.DECOY[item[1]]
        else:
            text = library.NEUTRAL[item[1]]
        day = TODAY - timedelta(days=12 - round(n * 10 / max(span - 1, 1)))
        src = "Ticket" if text.startswith("Ticket") else "Email" if text.startswith("Email") else SOURCES[(i + n) % len(SOURCES)]
        out_notes.append({"id": f"N{n + 1}", "date": day.isoformat(), "source": src, "text": text.format(**fill)})
    signals = sorted({item[1] for item in notes if item[0] == "risk"})
    evidence = [{"signal": item[1], "note": f"N{n + 1}"} for n, item in enumerate(notes) if item[0] == "risk"]
    return {
        "id": cid,
        "agency": name,
        "branches": branches,
        "emr": emr,
        "owner": owner,
        "contact": contact,
        "as_of": TODAY.isoformat(),
        "stage": stage,
        "go_live": live.isoformat(),
        "go_live_first_planned": (TODAY + timedelta(days=first)).isoformat() if first is not None else None,
        "milestones": ms,
        "last_touch": (TODAY - timedelta(days=touch)).isoformat(),
        "escalation_run": {"passed": esc[0], "total": esc[1]} if esc else None,
        "usage": [{"week": k + 1, "agent_closed_pct": a, "scheduler_logins": s} for k, (a, s) in enumerate(usage)],
        "tickets": [{"title": t, "age_days": a} for t, a in tickets],
        "notes": out_notes,
        "truth": {"signals": signals, "evidence": evidence},
    }


def cases() -> list[dict]:
    return [build(s, i) for i, s in enumerate(SPECS)]


if __name__ == "__main__":
    from .rules import status_from

    out = ROOT / "data" / "cases.jsonl"
    out.parent.mkdir(exist_ok=True)
    rows = []
    for c in cases():
        truth = c.pop("truth")
        st = status_from(c, truth["signals"])
        rows.append({"id": c["id"], "input": c, "expected": {"signals": truth["signals"], "evidence": truth["evidence"], "status": st["status"]}})
    out.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    from collections import Counter
    print(f"wrote {out} ({len(rows)} cases)", Counter(r["expected"]["status"] for r in rows))
