"""Milestone and usage rules, and how they combine with the risk signals read from the notes.

The rules decide the status. The notes reader only reports what the notes say, with the sentence it
came from; `status_from` turns rule findings plus signals into ON TRACK, AT RISK or OFF TRACK.
"""

from __future__ import annotations

from datetime import date

ON, RISK, OFF = "ON TRACK", "AT RISK", "OFF TRACK"
RANK = {ON: 0, RISK: 1, OFF: 2}


def _d(s: str) -> date:
    return date.fromisoformat(s)


def _fmt(d: date) -> str:
    return f"{d:%b} {d.day}"


def findings(c: dict) -> list[dict]:
    """Rule findings from milestones, dates, usage and tickets. Each has a level: risk or off."""
    today, live = _d(c["as_of"]), _d(c["go_live"])
    to_live = (live - today).days
    out = []
    for m in c["milestones"]:
        due = _d(m["due"])
        if m["done"] or due >= today:
            continue
        late = (today - due).days
        off = late > 7 or (0 <= to_live <= 7)
        out.append({"rule": "overdue", "level": "off" if off else "risk",
                    "text": f"{m['label']} overdue by {late} day{'s' if late != 1 else ''}"
                            + (f", {to_live} days before go-live" if to_live >= 0 else "")})
    run = c.get("escalation_run")
    esc_done = next(m["done"] for m in c["milestones"] if m["key"] == "escalation")
    if run and not esc_done and run["passed"] < run["total"]:
        out.append({"rule": "escalation_tests", "level": "off" if 0 <= to_live <= 7 else "risk",
                    "text": f"Escalation tests: {run['passed']} of {run['total']} passed in the last run"})
    if c.get("go_live_first_planned") and c["go_live_first_planned"] != c["go_live"]:
        first = _d(c["go_live_first_planned"])
        out.append({"rule": "go_live_moved", "level": "risk",
                    "text": f"Go-live moved from {_fmt(first)} to {_fmt(live)}"})
    quiet = (today - _d(c["last_touch"])).days
    if quiet >= 10:
        out.append({"rule": "quiet", "level": "risk", "text": f"No contact with the agency in {quiet} days"})
    usage = c.get("usage") or []
    if len(usage) >= 2:
        peak = max(u["agent_closed_pct"] for u in usage)
        last = usage[-1]["agent_closed_pct"]
        if peak - last >= 10:
            out.append({"rule": "adoption_drift", "level": "off" if peak - last >= 20 else "risk",
                        "text": f"After-hours calls closed by the agent fell from {peak}% to {last}%"})
        top = max(u["scheduler_logins"] for u in usage)
        now = usage[-1]["scheduler_logins"]
        if now * 2 < top:
            out.append({"rule": "logins_drop", "level": "risk",
                        "text": f"Scheduler logins fell from {top} to {now} a week"})
    for t in c.get("tickets") or []:
        if t["age_days"] > 3:
            out.append({"rule": "old_ticket", "level": "risk", "text": f"Ticket open {t['age_days']} days: {t['title']}"})
    return out


def status_from(c: dict, signals: list[str]) -> dict:
    """OFF TRACK: an off-level rule, a note signal plus any rule finding, or two different note signals.
    AT RISK: any finding or any note signal. ON TRACK otherwise."""
    f = findings(c)
    sig = sorted(set(signals))
    if any(x["level"] == "off" for x in f) or (sig and f) or len(sig) >= 2:
        st = OFF
    elif f or sig:
        st = RISK
    else:
        st = ON
    return {"status": st, "findings": f, "signals": sig}


def metrics_only(c: dict) -> str:
    return status_from(c, [])["status"]
