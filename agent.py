"""Setups graded by golive-gate. Each takes one agency's Monday snapshot and returns its status.

keywords       flag-word list over the notes (the baseline)
claude_agent   Claude reads the notes (live; needs ANTHROPIC_API_KEY)
claude_replay  the recorded Claude reads in runs/claude, graded offline in CI
Every setup goes through the same quote guard and the same milestone and usage rules.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from golive_gate.runner import Response

from tracker import signals
from tracker.rules import status_from

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs" / "claude"


def decide(case: dict, reported: list[dict]) -> dict:
    kept, dropped = signals.guard(case, reported)
    st = status_from(case, [s["signal"] for s in kept])
    return {"status": st["status"], "signals": st["signals"], "evidence": kept, "dropped": dropped,
            "findings": [f["text"] for f in st["findings"]]}


def keywords(case: dict) -> dict:
    return decide(case, signals.keywords(case))


def claude_agent(case: dict):
    from tracker.read_claude import read

    reported, usage = read(case)
    out = decide(case, reported)
    out["usage"] = usage
    return Response(output=out, cost_usd=usage["cost_usd"])


_calls: dict[str, int] = defaultdict(int)


def _recorded(run: int) -> dict:
    path = RUNS / f"eval_run{run}.jsonl"
    return {r["id"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}


def claude_replay(case: dict):
    """Run k of a case uses the k-th recorded run, so three golive runs replay three live runs."""
    _calls[case["id"]] += 1
    rec = _recorded(_calls[case["id"]])[case["id"]]
    out = decide(case, rec["signals"])
    out["usage"] = rec["usage"]
    return Response(output=out, cost_usd=rec["usage"]["cost_usd"])
