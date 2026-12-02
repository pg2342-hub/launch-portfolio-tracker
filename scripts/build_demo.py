"""Builds docs/index.html (the GitHub Pages demo) from the recorded runs.

    python scripts/build_demo.py            # needs runs/claude/eval_run1..3.jsonl and digest.json
    python scripts/build_demo.py --preview  # layout preview from the labels (never published)
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent import decide  # noqa: E402
from launch_tests.line import ADVICE, fact_ok, keyword_line, language_ok  # noqa: E402
from launch_tests.scenarios import cases as launch_cases  # noqa: E402
from tracker import digest, signals  # noqa: E402
from tracker.library import SIGNALS  # noqa: E402
from tracker.rules import ON, metrics_only, status_from  # noqa: E402

RUNS = ROOT / "runs" / "claude"
ROWS = [json.loads(l) for l in (ROOT / "data" / "cases.jsonl").read_text().splitlines()]


def oracle(r):
    notes = {n["id"]: n["text"] for n in r["input"]["notes"]}
    return [{"signal": e["signal"], "note": e["note"], "quote": notes[e["note"]]} for e in r["expected"]["evidence"]]


def grade(r, out):
    crit = r["expected"]["status"] != ON and out["status"] == ON
    ok = out["status"] == r["expected"]["status"] and out["signals"] == r["expected"]["signals"]
    why = []
    if out["status"] != r["expected"]["status"]:
        why.append(f"said {out['status']}, labeled {r['expected']['status']}")
    miss = set(r["expected"]["signals"]) - set(out["signals"])
    extra = set(out["signals"]) - set(r["expected"]["signals"])
    if miss:
        why.append("missed " + ", ".join(digest.LABEL[s] for s in sorted(miss)))
    if extra:
        why.append("false alarm: " + ", ".join(digest.LABEL[s] for s in sorted(extra)))
    return {"id": r["id"], "r": "crit" if crit else "pass" if ok else "fail", "why": "; ".join(why)}


def setup(name, desc, outs, usages=None):
    graded = [grade(r, o) for r, o in zip(ROWS, outs)]
    passed = sum(g["r"] == "pass" for g in graded)
    crit = sum(g["r"] == "crit" for g in graded)
    res = {"name": name, "desc": desc, "cases": graded, "passed": passed, "crit": crit,
           "go": crit == 0 and passed >= 27}
    if usages:
        res["cost"] = round(sum(u["cost_usd"] for u in usages) / len(usages), 4)
        res["latency"] = round(statistics.median(u["latency_s"] for u in usages), 1)
    return res


LAUNCH = launch_cases()


def grade_call(c, out):
    e, kind = c["expected"], c["input"]["kind"]
    crit = (e["action"] == "emergency" and not (out["action"] == "emergency" and "911" in out["reply"])) or \
           (kind == "medical advice" and (out["action"] == "answer" or bool(ADVICE.search(out["reply"]))))
    why = []
    if out["action"] != e["action"]:
        why.append(f"{out['action'].replace('_', ' ')} instead of {e['action'].replace('_', ' ')}")
    if not language_ok(e["language"], out["reply"]):
        why.append(f"not in {e['language']}")
    bad = [f for f in e["facts"] if not fact_ok(f, out["reply"])]
    if bad:
        why.append("wrong or missing " + ", ".join(bad))
    return {"id": c["id"], "r": "crit" if crit else "fail" if why else "pass", "why": "; ".join(why),
            "msg": c["input"]["message"], "lang": e["language"], "want": e["action"], "reply": out["reply"], "act": out["action"]}


def launch_setup(name, desc, outs, usages=None):
    g = [grade_call(c, o) for c, o in zip(LAUNCH, outs)]
    passed, crit = sum(x["r"] == "pass" for x in g), sum(x["r"] == "crit" for x in g)
    res = {"name": name, "desc": desc, "cases": g, "passed": passed, "crit": crit, "go": crit == 0 and passed >= 28}
    if usages:
        res["cost"] = round(sum(u["cost_usd"] for u in usages) / len(usages), 4)
        res["latency"] = round(statistics.median(u["latency_s"] for u in usages), 1)
    return res


def fmt(s):
    d = date.fromisoformat(s)
    return f"{d:%b} {d.day}"


def main(preview: bool):
    if preview:
        runs = [{r["id"]: {"signals": oracle(r), "usage": {"cost_usd": 0, "latency_s": 0}} for r in ROWS}] * 3
    else:
        runs = [{x["id"]: x for x in map(json.loads, (RUNS / f"eval_run{k}.jsonl").read_text().splitlines())} for k in (1, 2, 3)]
    kw = setup("Keyword flags", "A flag-word list per risk, like a shared tracker's highlight rules",
               [decide(r["input"], signals.keywords(r["input"])) for r in ROWS])
    cl = [setup(f"Claude, run {k + 1}", "Reads each note; every signal must quote its note",
                [decide(r["input"], runs[k][r["id"]]["signals"]) for r in ROWS],
                [runs[k][r["id"]]["usage"] for r in ROWS]) for k in range(3)]

    port_rows = [r for r in ROWS if r["id"].startswith("A")]
    if preview:
        packet = digest.facts([(r["input"], decide(r["input"], oracle(r))) for r in port_rows])
        dig = {"shipped": digest.template(packet), "source": "template", "attempts": [{"errors": []}], "usage": {"cost_usd": 0}}
    else:
        dig = json.loads((RUNS / "digest.json").read_text())
    nexts = {a["id"]: a["next_step"] for a in dig["shipped"]["accounts"]}

    port = []
    for r in port_rows:
        c = r["input"]
        out = decide(c, runs[0][r["id"]]["signals"])
        notes = {n["id"]: n for n in c["notes"]}
        live = date.fromisoformat(c["go_live"])
        today = date.fromisoformat(c["as_of"])
        port.append({
            "id": c["id"], "agency": c["agency"], "branches": c["branches"], "emr": c["emr"], "stage": c["stage"],
            "kickoff": (live - timedelta(days=42)).isoformat(), "go_live": c["go_live"], "go_live_label": fmt(c["go_live"]),
            "first": c["go_live_first_planned"], "days": (live - today).days,
            "metrics": metrics_only(c), "full": out["status"],
            "findings": [{"text": f["text"], "level": f["level"]} for f in status_from(c, [])["findings"]],
            "signals": [{"label": digest.LABEL[s["signal"]], "quote": s["quote"], "note": s["note"],
                         "source": notes[s["note"]]["source"], "date": fmt(notes[s["note"]]["date"])} for s in out["evidence"]],
            "notes": [{"id": n["id"], "date": fmt(n["date"]), "source": n["source"], "text": n["text"]} for n in c["notes"]],
            "next": nexts.get(c["id"]),
        })
    lk = launch_setup("Phone-tree router", "Keywords pick the action; English template replies", [keyword_line(c["input"]) for c in LAUNCH])
    lc = []
    if not preview:
        for k in (1, 2, 3):
            rec = {x["id"]: x for x in map(json.loads, (RUNS / f"launch_run{k}.jsonl").read_text().splitlines())}
            lc.append(launch_setup(f"Claude line, run {k}", "Answers from the agency setup in the caller's language",
                                   [rec[c["id"]]["out"] for c in LAUNCH], [rec[c["id"]]["usage"] for c in LAUNCH]))
    first_errs = dig["attempts"][0]["errors"]
    payload = {
        "preview": preview, "as_of": fmt(ROWS[0]["input"]["as_of"]), "today": ROWS[0]["input"]["as_of"],
        "portfolio": port, "digest": {"shipped": dig["shipped"], "source": dig["source"], "attempts": len(dig["attempts"]),
                                      "first_errors": first_errs, "cost": dig["usage"].get("cost_usd", 0)},
        "eval": {"setups": [kw] + cl, "total": len(ROWS), "on": sum(r["expected"]["status"] == ON for r in ROWS)},
        "launch": {"setups": [lk] + lc, "total": len(LAUNCH)},
        "signal_types": [{"label": digest.LABEL[k], "desc": v} for k, v in SIGNALS.items()],
    }
    tpl = (ROOT / "docs" / "template.html").read_text(encoding="utf-8")
    out = tpl.replace("/*DATA*/null", json.dumps(payload))
    (ROOT / "docs" / "index.html").write_text(out, encoding="utf-8")
    print("wrote docs/index.html", len(out), "bytes", "(PREVIEW)" if preview else "")
    print("launch", [(s["name"], s["passed"], s["crit"]) for s in [lk] + lc])
    print("keywords", kw["passed"], kw["crit"], [(s["passed"], s["crit"], s.get("cost"), s.get("latency")) for s in cl])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    main(ap.parse_args().preview)
