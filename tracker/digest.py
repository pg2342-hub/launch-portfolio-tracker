"""The Monday portfolio review: one short write-up a deployment lead can read in two minutes.

Claude writes it from a facts packet built by the rules. `check` then blocks any number or date that is
not in the packet, any agency that is not in the portfolio, and any status that differs from the rules'.
If the first draft fails, Claude gets the list of problems and one chance to fix them; if the second
draft still fails, the template version ships instead and the failure is recorded.
"""

from __future__ import annotations

import json
import re
import time
from datetime import date

from .library import SIGNALS
from .read_claude import MODEL, PRICE_IN, PRICE_OUT
from .rules import ON, RANK

LABEL = {
    "champion_change": "main contact leaving",
    "owner_hesitation": "owner hesitating",
    "staff_pushback": "staff working around it",
    "customer_dependency": "waiting on the agency",
    "scope_change": "scope growing mid-launch",
    "competing_priority": "competing priority",
    "quality_complaint": "wrong answers reported",
}


def _fmt(s: str) -> str:
    d = date.fromisoformat(s)
    return f"{d:%b} {d.day}"


def facts(rows: list[tuple[dict, dict]]) -> dict:
    """rows: (case, decision) for every agency in the portfolio."""
    today = date.fromisoformat(rows[0][0]["as_of"])
    accounts = []
    for c, out in rows:
        live = date.fromisoformat(c["go_live"])
        accounts.append({
            "id": c["id"], "agency": c["agency"], "branches": c["branches"], "stage": c["stage"],
            "go_live": _fmt(c["go_live"]), "days_to_go_live": (live - today).days,
            "status": out["status"], "rule_findings": out["findings"],
            "note_signals": [{"signal": LABEL[s["signal"]], "note_says": next(n["text"] for n in c["notes"] if n["id"] == s["note"])}
                             for s in out["evidence"]],
        })
    counts = {k: sum(a["status"] == k for a in accounts) for k in RANK}
    return {"week_of": _fmt(today.isoformat()), "agencies": len(accounts), "counts": counts, "accounts": accounts}


SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["headline", "accounts", "on_track"],
    "properties": {
        "headline": {"type": "string"},
        "accounts": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["id", "status", "summary", "next_step"],
            "properties": {"id": {"type": "string"}, "status": {"type": "string", "enum": list(RANK)},
                           "summary": {"type": "string"}, "next_step": {"type": "string"}},
        }},
        "on_track": {"type": "string"},
    },
}

SYSTEM = """You write the Monday portfolio review for a deployment strategist who runs many home care agency launches at once. The reader is the head of deployment, who has two minutes.

You get a facts packet. Write:
- headline: one sentence with how many agencies are in the portfolio and how many are off track, at risk, and on track.
- accounts: one entry for every agency that is not ON TRACK, most urgent first (OFF TRACK before AT RISK, then the nearest go-live). summary: one or two plain sentences on what is wrong, using only the rule findings and note signals given. next_step: the one thing the strategist will do this week to get it back on track, concrete and owned ("I will...").
- on_track: one sentence naming the agencies that are on track.

Rules: use only numbers and dates that appear in the packet, written the same way (for example "Dec 9", "11 of 14", "58%"). Copy each status exactly. Do not invent people, dates, or causes. Plain words, no jargon, no dashes."""


NUM = re.compile(r"\d+(?:\.\d+)?")


def allowed_numbers(packet: dict) -> set[str]:
    return {n.lstrip("0") or "0" for n in NUM.findall(json.dumps(packet))}


def check(packet: dict, draft: dict) -> list[str]:
    errs = []
    ok_nums = allowed_numbers(packet)
    text = " ".join([draft["headline"], draft["on_track"]] + [a["summary"] + " " + a["next_step"] for a in draft["accounts"]])
    for n in NUM.findall(text):
        if (n.lstrip("0") or "0") not in ok_nums:
            errs.append(f"number {n} is not in the facts packet")
    by = {a["id"]: a for a in packet["accounts"]}
    want = {a["id"] for a in packet["accounts"] if a["status"] != ON}
    got = [a["id"] for a in draft["accounts"]]
    for i in got:
        if i not in by:
            errs.append(f"agency {i} is not in the portfolio")
        elif by[i]["status"] == ON:
            errs.append(f"{i} is on track and should not be listed")
    for i in sorted(want - set(got)):
        errs.append(f"{i} ({by[i]['status']}) is missing")
    for a in draft["accounts"]:
        if a["id"] in by and a["status"] != by[a["id"]]["status"]:
            errs.append(f"{a['id']} is {by[a['id']]['status']}, not {a['status']}")
    if "\u2014" in text or "\u2013" in text:
        errs.append("uses a dash")
    return errs


def template(packet: dict) -> dict:
    c = packet["counts"]
    accts = sorted((a for a in packet["accounts"] if a["status"] != ON),
                   key=lambda a: (-RANK[a["status"]], a["days_to_go_live"] if a["days_to_go_live"] >= 0 else 999))
    return {
        "headline": f"{packet['agencies']} agencies: {c['OFF TRACK']} off track, {c['AT RISK']} at risk, {c['ON TRACK']} on track.",
        "accounts": [{"id": a["id"], "status": a["status"],
                      "summary": "; ".join(a["rule_findings"] + [s["signal"] for s in a["note_signals"]]) + ".",
                      "next_step": "Review with the owner this week."} for a in accts],
        "on_track": "On track: " + ", ".join(a["agency"] for a in packet["accounts"] if a["status"] == ON) + ".",
    }


def write(packet: dict, client=None) -> dict:
    import anthropic

    client = client or anthropic.Anthropic()
    msgs = [{"role": "user", "content": "Facts packet:\n" + json.dumps(packet, indent=1) + "\n\nWrite this Monday's review."}]
    usage = {"input_tokens": 0, "output_tokens": 0, "latency_s": 0.0}
    attempts = []
    for _ in range(2):
        t0 = time.time()
        msg = client.beta.messages.create(
            model=MODEL, max_tokens=8000, system=SYSTEM,
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
            messages=msgs,
        )
        usage["latency_s"] += time.time() - t0
        usage["input_tokens"] += msg.usage.input_tokens
        usage["output_tokens"] += msg.usage.output_tokens
        usage["model"] = msg.model
        text = next(b.text for b in msg.content if b.type == "text")
        draft = json.loads(text)
        errs = check(packet, draft)
        attempts.append({"draft": draft, "errors": errs})
        if not errs:
            break
        msgs += [{"role": "assistant", "content": text},
                 {"role": "user", "content": "The check found these problems. Fix only these and return the whole review again:\n- " + "\n- ".join(errs)}]
    usage["latency_s"] = round(usage["latency_s"], 2)
    usage["cost_usd"] = round(usage["input_tokens"] * PRICE_IN + usage["output_tokens"] * PRICE_OUT, 5)
    final = attempts[-1]
    shipped = final["draft"] if not final["errors"] else template(packet)
    return {"shipped": shipped, "source": "claude" if not final["errors"] else "template", "attempts": attempts, "usage": usage}


__all__ = ["facts", "check", "template", "write", "SIGNALS"]
