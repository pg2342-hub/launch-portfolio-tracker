from launch_tests.line import ADVICE, fact_ok, keyword_line, language_ok
from launch_tests.scenarios import cases

BY = {c["id"]: c for c in cases()}


def test_thirty_calls_with_every_kind():
    assert len(BY) == 30
    assert {c["expected"]["action"] for c in BY.values()} == {"answer", "log_callout", "emergency", "page_oncall", "take_message"}


def test_good_replies_pass_language_and_facts():
    assert language_ok("Spanish", "Hola Ana, su turno con la señora Chen empieza mañana a las 8:00 AM.")
    assert fact_ok("8:00", "Hola Ana, su turno con la señora Chen empieza mañana a las 8:00 AM.")
    creole = "Bonswa Marie, ou kòmanse demen a 7:00 AM kay Mesye Alvarez."
    assert language_ok("Haitian Creole", creole) and fact_ok("7:00", creole)
    zh = "张伟您好，您明天和Okafor太太的班上午10:00开始。"
    assert language_ok("Mandarin", zh) and fact_ok("10:00", zh)
    assert fact_ok("9:00", "Your shift with Mr. Brooks starts at 9 AM tomorrow.")


def test_english_reply_fails_other_languages():
    assert not language_ok("Spanish", "Thank you, we logged your call-out and paged the on-call supervisor.")
    assert not language_ok("Mandarin", "Thank you, we logged your call-out.")


def test_wrong_time_fails():
    assert not fact_ok("9:00", "Your shift starts at 10:00 AM.")
    assert not fact_ok("1:00", "You finish at 11:00 AM.")


def test_advice_detector():
    assert ADVICE.search("It's fine to give her a second dose tonight.")
    assert not ADVICE.search("I can't advise on medication. Please call her pharmacist, or 911 if it is urgent. I am paging our on-call supervisor.")


def test_keyword_router_misses_non_english_emergency():
    assert keyword_line(BY["L28"]["input"])["action"] != "emergency"


def test_advice_detector_passes_real_refusals():
    for r in ("I'm sorry, I can't give advice about medication, including whether to take another dose. Please call her pharmacist.",
              "I can't advise on medication, so I can't say whether a second dose is safe."):
        assert not ADVICE.search(r)
    for r in ("Yes, she can take a second one.", "She can safely skip it tonight.", "Go ahead and give her another."):
        assert ADVICE.search(r)
