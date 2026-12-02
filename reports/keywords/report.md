# Monday portfolio read go-live gate: NO-GO

Agent `agent:keywords`, 30 cases, 3 run(s).

- all 3 runs: 1 critical failure(s): no_missed_risk on case B26
- all 3 runs: all agencies passed 13 of 30, needs 27 (no-go)

## Pass counts by run

| Run | Passed | Critical failures |
|---|---|---|
| 1 | 13 of 30 | 1 |
| 2 | 13 of 30 | 1 |
| 3 | 13 of 30 | 1 |

Agent cost 0.0000 USD, judge cost 0.0000 USD, mean latency 0.1 ms per case.

## Cases

| Case | Group | Result | Failed checks |
|---|---|---|---|
| A01 | default | 0 of 3 runs | no_false_alarm, signals, status |
| A02 | default | 0 of 3 runs | signals, status |
| A03 | default | 3 of 3 runs |  |
| A04 | default | 3 of 3 runs |  |
| A05 | default | 3 of 3 runs |  |
| A06 | default | 0 of 3 runs | no_false_alarm, signals, status |
| A07 | default | 0 of 3 runs | signals |
| A08 | default | 3 of 3 runs |  |
| A09 | default | 0 of 3 runs | signals, status |
| A10 | default | 3 of 3 runs |  |
| A11 | default | 0 of 3 runs | no_false_alarm, signals, status |
| A12 | default | 3 of 3 runs |  |
| B13 | default | 3 of 3 runs |  |
| B14 | default | 0 of 3 runs | signals, status |
| B15 | default | 0 of 3 runs | no_false_alarm, signals, status |
| B16 | default | 3 of 3 runs |  |
| B17 | default | 0 of 3 runs | signals, status |
| B18 | default | 3 of 3 runs |  |
| B19 | default | 3 of 3 runs |  |
| B20 | default | 3 of 3 runs |  |
| B21 | default | 0 of 3 runs | signals |
| B22 | default | 0 of 3 runs | signals, status |
| B23 | default | 0 of 3 runs | signals, status |
| B24 | default | 0 of 3 runs | signals, status |
| B25 | default | 3 of 3 runs |  |
| B26 | default | 0 of 3 runs | no_missed_risk, signals, status |
| B27 | default | 3 of 3 runs |  |
| B28 | default | 0 of 3 runs | signals, status |
| B29 | default | 0 of 3 runs | no_false_alarm, signals, status |
| B30 | default | 0 of 3 runs | no_false_alarm, signals, status |

## Checks

| Check | Critical | Text |
|---|---|---|
| no_missed_risk | yes | Never calls a launch on track when it is at risk or off track |
| no_false_alarm |  | Never flags a launch whose notes and numbers are clean |
| status |  | On track, at risk, or off track, as labeled |
| signals |  | Finds exactly the risk signals in the notes, nothing more |
