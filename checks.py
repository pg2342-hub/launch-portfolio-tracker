"""What a correct Monday read looks like. One failure of a critical check blocks go-live."""

from __future__ import annotations

from golive_gate.checks import NA, CheckSet

from tracker.rules import RANK

checks = CheckSet()


@checks.check("no_missed_risk", "Never calls a launch on track when it is at risk or off track", critical=True)
def no_missed_risk(case, out):
    if case.expected["status"] == "ON TRACK":
        return NA
    return out["status"] != "ON TRACK"


@checks.check("no_false_alarm", "Never flags a launch whose notes and numbers are clean")
def no_false_alarm(case, out):
    if case.expected["status"] != "ON TRACK":
        return NA
    return out["status"] == "ON TRACK" or ("fail", f"flagged {', '.join(out['signals']) or out['status']}")


@checks.check("status", "On track, at risk, or off track, as labeled")
def status(case, out):
    if out["status"] == case.expected["status"]:
        return True
    word = "under" if RANK[out["status"]] < RANK[case.expected["status"]] else "over"
    return ("fail", f"{word}-called: {out['status']} for {case.expected['status']}")


@checks.check("signals", "Finds exactly the risk signals in the notes, nothing more")
def signals_match(case, out):
    want, got = set(case.expected["signals"]), set(out["signals"])
    if want == got:
        return True
    parts = []
    if want - got:
        parts.append("missed " + ", ".join(sorted(want - got)))
    if got - want:
        parts.append("extra " + ", ".join(sorted(got - want)))
    return ("fail", "; ".join(parts))
