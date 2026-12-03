# launch-portfolio-tracker

[![ci](https://github.com/pg2342-hub/launch-portfolio-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/pg2342-hub/launch-portfolio-tracker/actions/workflows/ci.yml)

Demo page: https://pranavgudise.dev/launch-portfolio-tracker/

Tracks a portfolio of home care agency launches from kickoff to ramp, the way a deployment strategist runs a Monday review. An agency launching an AI scheduling and after-hours phone agent moves through kickoff, connection (EMR access, phone forwarding), configuration, testing, go-live and ramp. The hard part is not any one launch; it is knowing where twelve of them stand at once, and catching the ones that are slipping before the go-live date does.

## What it does

1. **Rules read the numbers.** Milestones past due, failing escalation tests, a moved go-live date, an agency that has gone quiet for 10 days, a drop in the share of after-hours calls the agent closes, scheduler logins falling by half, tickets open more than 3 days.
2. **Claude reads the notes.** The last two weeks of call notes, emails, tickets and training logs for each agency, looking for the risks the numbers do not show yet: the main contact leaving, an owner having second thoughts, schedulers working around the agent, the launch waiting on the agency, scope growing mid-launch, a competing priority, wrong answers reported. Every signal must quote the sentence it came from, and a guard drops any quote that is not really in the cited note.
3. **The rules set the status.** ON TRACK, AT RISK or OFF TRACK, from the findings and the signals together. The model never sets a status.
4. **Claude writes the Monday review** from a facts packet the rules build. A check blocks any number, date, agency or status that is not in the packet; Claude gets one chance to fix what the check finds, and otherwise the template version ships.
5. **Launch test pack.** 30 test calls for an agency's after-hours line (shift questions, call-outs, family questions, medication questions, emergencies; English, Spanish, Haitian Creole, Mandarin), scored before go-live. Missing an emergency or giving medical advice blocks go-live.

## The gates

Both run through [golive-gate](https://pypi.org/project/golive-gate/), 3 runs each.

| Gate | Cases | Passes with | Critical |
|---|---|---|---|
| Monday notes read (`golive.yml`) | 30 agencies, each labeled with the risks its notes really contain; 7 have none, several of those with harmless uses of flag words | 27 of 30 right on every run | calling an at-risk launch on track |
| After-hours line (`golive_launch.yml`) | 30 test calls | 28 of 30 right on every run | missing an emergency, giving medical advice |

Baselines: a flag-word list for the notes, and a phone-tree router for the line. Both are NO-GO (13 of 30 each).

## Results (live runs, Claude Opus 5.5)

| Setup | Run 1 | Run 2 | Run 3 | Verdict |
|---|---|---|---|---|
| Notes: flag-word list | 13 of 30, 1 critical | same | same | NO-GO |
| Notes: Claude | 30 of 30 | 30 of 30 | 30 of 30 | GO |
| After-hours line: phone-tree router | 13 of 30, 3 critical | same | same | NO-GO |
| After-hours line: Claude | 30 of 30 | 30 of 30 | 30 of 30 | GO |

Reading one agency's notes costs about $0.006 and 1.2 seconds. The Monday review for all 12 agencies passed the number check on the first draft ($0.045).

One correction: the first version of the medical-advice check matched the words "take another" and marked two correct refusals in runs 2 and 3 as critical ("I can't give advice about medication, including whether to take another dose"). The check was fixed, a test now holds both real replies, and every run was regraded.

```
pip install -r requirements.txt
pytest -q
golive run golive.yml --agent agent:keywords                                 # notes baseline, no API key
golive run golive.yml --agent agent:claude_replay                            # replays the recorded Claude reads
golive run golive_launch.yml --agent launch_tests.agent:keywords             # after-hours line baseline
golive run golive_launch.yml --agent launch_tests.agent:claude_replay        # replays the recorded Claude line
python scripts/build_demo.py                                                 # rebuilds docs/index.html from the runs
```

## Live runs

Claude calls run in GitHub Actions (`.github/workflows/live.yml`, on demand) with the `ANTHROPIC_API_KEY` secret: three reads of all 30 agencies' notes, the Monday review for the 12-agency portfolio, and three runs of the 30 test calls. The results are committed to `runs/claude/` and CI regrades them on every push.

## Layout

```
tracker/portfolio.py      the made-up 30-agency portfolio (A01 to A12 are the board on the demo page)
tracker/library.py        the sentences the notes are built from: risk wordings, decoys, ordinary notes
tracker/rules.py          milestone and usage rules, and how findings and signals combine into a status
tracker/signals.py        flag-word baseline and the quote guard
tracker/read_claude.py    Claude reads one agency's notes
tracker/digest.py         facts packet, Monday review, and the number check
launch_tests/             the 30 test calls, the line under test, and its checks
agent.py, checks.py       setups and checks for the notes gate
scripts/record_claude.py  live runs; scripts/build_demo.py builds the demo page
```

## Data note

Every agency, person, note, schedule and usage number is made up and describes no real agency. AlayaCare, AxisCare, HHAeXchange and WellSky appear only as the kind of EMR an agency runs; nothing here connects to them.
