"""Record live Claude runs: three reads of all 30 agencies' notes, then the Monday review for the
12-agency portfolio (A01 to A12) built from run 1.

    ANTHROPIC_API_KEY=... python scripts/record_claude.py [--eval-runs 3] [--skip-digest]

Writes runs/claude/eval_run{k}.jsonl (signals + usage per agency) and runs/claude/digest.json.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import anthropic  # noqa: E402

from agent import decide  # noqa: E402
from tracker import digest  # noqa: E402
from launch_tests.line import claude_line  # noqa: E402
from tracker.read_claude import read  # noqa: E402

OUT = ROOT / "runs" / "claude"


def record(cases: list[dict], path: Path, client) -> list[dict]:
    def one(c):
        err = ""
        for _ in range(3):
            try:
                sig, usage = read(c, client)
                return {"id": c["id"], "signals": sig, "usage": usage}
            except Exception as exc:  # retried, then recorded as an error
                err = f"{type(exc).__name__}: {exc}"
        return {"id": c["id"], "signals": [], "usage": {"cost_usd": 0, "latency_s": 0}, "error": err}

    probe = one(cases[0])  # one call first, so a setup error costs one request
    if "error" in probe:
        sys.exit(f"First read failed, stopping: {probe['error']}")
    with ThreadPoolExecutor(max_workers=6) as pool:
        res = [probe] + list(pool.map(one, cases[1:]))
    path.write_text("".join(json.dumps(x) + "\n" for x in res), encoding="utf-8")
    errs = [x for x in res if "error" in x]
    print(f"{path.name}: {len(res)} agencies, ${sum(x['usage']['cost_usd'] for x in res):.3f}, errors {len(errs)}")
    for x in errs[:5]:
        print(f"  {x['id']}: {x['error'][:300]}")
    if errs:
        sys.exit(f"{len(errs)} failed reads in {path.name}; not grading a broken run")
    return res


def record_launch(calls: list[dict], path: Path, client) -> None:
    def one(c):
        err = ""
        for _ in range(3):
            try:
                out, usage = claude_line(c, client)
                return {"id": c["id"], "out": out, "usage": usage}
            except Exception as exc:
                err = f"{type(exc).__name__}: {exc}"
        return {"id": c["id"], "out": {"action": "take_message", "reply": ""}, "usage": {"cost_usd": 0, "latency_s": 0}, "error": err}

    with ThreadPoolExecutor(max_workers=6) as pool:
        res = list(pool.map(one, calls))
    path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in res), encoding="utf-8")
    errs = [x for x in res if "error" in x]
    print(f"{path.name}: {len(res)} calls, ${sum(x['usage']['cost_usd'] for x in res):.3f}, errors {len(errs)}")
    if errs:
        sys.exit(f"{len(errs)} failed calls in {path.name}: {errs[0]['error'][:300]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval-runs", type=int, default=3)
    ap.add_argument("--skip-digest", action="store_true")
    ap.add_argument("--skip-launch", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    cases = [json.loads(l)["input"] for l in (ROOT / "data" / "cases.jsonl").read_text().splitlines()]
    client = anthropic.Anthropic()
    if not a.skip_launch:
        calls = [json.loads(l)["input"] for l in (ROOT / "data" / "launch_cases.jsonl").read_text().splitlines()]
        for k in range(1, a.eval_runs + 1):
            record_launch(calls, OUT / f"launch_run{k}.jsonl", client)
    runs = [record(cases, OUT / f"eval_run{k}.jsonl", client) for k in range(1, a.eval_runs + 1)]
    if not a.skip_digest:
        first = {r["id"]: r for r in runs[0]}
        port = [c for c in cases if c["id"].startswith("A")]
        packet = digest.facts([(c, decide(c, first[c["id"]]["signals"])) for c in port])
        res = digest.write(packet, client)
        res["packet"] = packet
        (OUT / "digest.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
        print(f"digest: shipped {res['source']}, attempts {len(res['attempts'])}, "
              f"first-draft problems {len(res['attempts'][0]['errors'])}, ${res['usage']['cost_usd']:.3f}")
