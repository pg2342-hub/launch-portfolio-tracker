import json
from pathlib import Path

from agent import decide, keywords
from tracker import signals
from tracker.portfolio import cases
from tracker.rules import findings, status_from

ROOT = Path(__file__).resolve().parent.parent
ROWS = [json.loads(l) for l in (ROOT / "data" / "cases.jsonl").read_text().splitlines()]


def oracle(row):
    notes = {n["id"]: n["text"] for n in row["input"]["notes"]}
    return [{"signal": e["signal"], "note": e["note"], "quote": notes[e["note"]]} for e in row["expected"]["evidence"]]


def test_data_file_matches_generator():
    assert [c["id"] for c in cases()] == [r["id"] for r in ROWS]
    assert len(ROWS) == 30


def test_perfect_reader_gets_every_case_right():
    for r in ROWS:
        out = decide(r["input"], oracle(r))
        assert out["status"] == r["expected"]["status"], r["id"]
        assert out["signals"] == r["expected"]["signals"], r["id"]


def test_guard_drops_made_up_quotes():
    r = ROWS[2]
    kept, dropped = signals.guard(r["input"], [
        {"signal": "champion_change", "note": "N2", "quote": "she is going on maternity leave"},
        {"signal": "champion_change", "note": "N1", "quote": "she is going on maternity leave"},
        {"signal": "owner_hesitation", "note": "N2", "quote": "the owner wants to wait"},
        {"signal": "made_up_type", "note": "N2", "quote": "maternity leave"},
    ])
    assert len(kept) == 1 and len(dropped) == 3


def test_status_combination():
    c = ROWS[0]["input"]
    assert status_from(c, [])["status"] == "ON TRACK"
    assert status_from(c, ["staff_pushback"])["status"] == "AT RISK"
    assert status_from(c, ["staff_pushback", "quality_complaint"])["status"] == "OFF TRACK"


def test_rules_catch_drift_and_slips():
    by = {r["id"]: r["input"] for r in ROWS}
    assert any(f["rule"] == "adoption_drift" and f["level"] == "off" for f in findings(by["A04"]))
    assert any(f["rule"] == "go_live_moved" for f in findings(by["A09"]))
    assert any(f["rule"] == "quiet" for f in findings(by["A07"]))
    assert any(f["rule"] == "escalation_tests" for f in findings(by["A02"]))


def test_keyword_baseline_false_alarms_on_decoys():
    by = {r["id"]: r for r in ROWS}
    assert keywords(by["A06"]["input"])["status"] != "ON TRACK"  # "left a voicemail", "paused" for ten minutes


def test_no_dashes_in_visible_notes():
    for r in ROWS:
        for n in r["input"]["notes"]:
            assert "—" not in n["text"] and "–" not in n["text"]


def _packet():
    from tracker import digest
    port = [r for r in ROWS if r["id"].startswith("A")]
    return digest.facts([(r["input"], decide(r["input"], oracle(r))) for r in port])


def test_template_digest_passes_its_own_check():
    from tracker import digest
    p = _packet()
    assert p["counts"] == {"ON TRACK": 4, "AT RISK": 4, "OFF TRACK": 4}
    assert digest.check(p, digest.template(p)) == []


def test_digest_check_blocks_invented_numbers_and_wrong_status():
    from tracker import digest
    p = _packet()
    d = digest.template(p)
    d["accounts"][0]["summary"] += " Go-live slips to Dec 19, and 37% of calls now transfer."
    d["accounts"][1]["status"] = "ON TRACK"
    d["accounts"] = d["accounts"][:-1]
    errs = digest.check(p, d)
    assert any("37" in e for e in errs)
    assert any("not ON TRACK" in e for e in errs)
    assert any("missing" in e for e in errs)
