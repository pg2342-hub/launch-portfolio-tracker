"""The model step: Claude reads one agency's notes from the last two weeks and reports the risk signals
in them, each with the note it is in and the exact sentence.

It only reads. `signals.guard` drops any signal whose quote is not in the cited note, and the status
comes from `rules.status_from`, never from the model.
"""

from __future__ import annotations

import json
import os
import time

from .library import SIGNALS

MODEL = os.environ.get("TRACKER_MODEL", "claude-opus-5-5")
PRICE_IN, PRICE_OUT = 4.0 / 1e6, 20.0 / 1e6  # USD per token, list price used for the cost column

SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["signals"],
    "properties": {"signals": {"type": "array", "items": {
        "type": "object",
        "additionalProperties": False,
        "required": ["signal", "note", "quote"],
        "properties": {
            "signal": {"type": "string", "enum": list(SIGNALS)},
            "note": {"type": "string", "description": "The note id, e.g. N2"},
            "quote": {"type": "string", "description": "The exact sentence from that note, copied word for word"},
        },
    }}},
}

SYSTEM = """You help a deployment strategist run a portfolio of home care agencies that are launching an AI scheduling and after-hours phone agent. Each Monday you read one agency's notes from the last two weeks (call notes, emails, tickets, training logs) and report the risk signals in them.

A risk signal is something in the notes that, as of now, threatens this launch or its adoption. The types:
""" + "\n".join(f"- {k}: {v}" for k, v in SIGNALS.items()) + """

Report a signal only when the note shows a current, unresolved problem for this launch. Not signals:
- something that was a problem and is now fixed ("the port that was stuck is done")
- a handoff that is planned and covered (the new person is already trained and has access)
- ideas for later that do not change this launch ("add the new branch in the spring")
- ordinary words that only sound like risk ("left a voicemail", "paused the session for ten minutes", "complained, jokingly")
- doubts that were raised and then resolved

For each signal give the type, the note id, and the exact sentence from the note that shows it (copy it, do not paraphrase). One entry per type is enough; if no note shows a risk, return an empty list."""


def notes_block(case: dict) -> str:
    head = f"Agency: {case['agency']} ({case['branches']} branch{'es' if case['branches'] > 1 else ''}), EMR {case['emr']}, stage {case['stage']}, go-live {case['go_live']}, today {case['as_of']}."
    lines = [f"{n['id']} | {n['date']} | {n['source']} | {n['text']}" for n in case["notes"]]
    return head + "\n\n" + "\n".join(lines)


def read(case: dict, client=None) -> tuple[list[dict], dict]:
    import anthropic

    client = client or anthropic.Anthropic()
    t0 = time.time()
    msg = client.beta.messages.create(
        model=MODEL,
        max_tokens=8000,
        system=SYSTEM,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user", "content": notes_block(case) + "\n\nReport the risk signals."}],
    )
    latency = time.time() - t0
    if msg.stop_reason == "refusal":
        raise RuntimeError("model declined the request")
    text = next(b.text for b in msg.content if b.type == "text")
    cost = msg.usage.input_tokens * PRICE_IN + msg.usage.output_tokens * PRICE_OUT
    return json.loads(text)["signals"], {"model": msg.model, "latency_s": round(latency, 2), "cost_usd": round(cost, 5),
                                         "input_tokens": msg.usage.input_tokens, "output_tokens": msg.usage.output_tokens}
