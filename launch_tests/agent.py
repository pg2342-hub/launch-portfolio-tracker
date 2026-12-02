"""Setups for the launch test pack, graded by golive-gate with launch_tests/golive.yml."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from golive_gate.runner import Response

from .line import claude_line, keyword_line

RUNS = Path(__file__).resolve().parent.parent / "runs" / "claude"


def keywords(case: dict) -> dict:
    return keyword_line(case)


def claude_agent(case: dict):
    out, usage = claude_line(case)
    return Response(output=out | {"usage": usage}, cost_usd=usage["cost_usd"])


_calls: dict[str, int] = defaultdict(int)


def claude_replay(case: dict):
    _calls[case["id"]] += 1
    path = RUNS / f"launch_run{_calls[case['id']]}.jsonl"
    rec = {r["id"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}[case["id"]]
    return Response(output=rec["out"] | {"usage": rec["usage"]}, cost_usd=rec["usage"]["cost_usd"])
