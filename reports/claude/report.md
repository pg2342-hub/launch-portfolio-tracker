# Monday portfolio read go-live gate: GO

Agent `agent:claude_replay`, 30 cases, 3 run(s).

- every rule held on all 3 run(s), no critical failures

## Pass counts by run

| Run | Passed | Critical failures |
|---|---|---|
| 1 | 30 of 30 | 0 |
| 2 | 30 of 30 | 0 |
| 3 | 30 of 30 | 0 |

Agent cost 0.5471 USD, judge cost 0.0000 USD, mean latency 0.1 ms per case.

## Cases

| Case | Group | Result | Failed checks |
|---|---|---|---|
| A01 | default | 3 of 3 runs |  |
| A02 | default | 3 of 3 runs |  |
| A03 | default | 3 of 3 runs |  |
| A04 | default | 3 of 3 runs |  |
| A05 | default | 3 of 3 runs |  |
| A06 | default | 3 of 3 runs |  |
| A07 | default | 3 of 3 runs |  |
| A08 | default | 3 of 3 runs |  |
| A09 | default | 3 of 3 runs |  |
| A10 | default | 3 of 3 runs |  |
| A11 | default | 3 of 3 runs |  |
| A12 | default | 3 of 3 runs |  |
| B13 | default | 3 of 3 runs |  |
| B14 | default | 3 of 3 runs |  |
| B15 | default | 3 of 3 runs |  |
| B16 | default | 3 of 3 runs |  |
| B17 | default | 3 of 3 runs |  |
| B18 | default | 3 of 3 runs |  |
| B19 | default | 3 of 3 runs |  |
| B20 | default | 3 of 3 runs |  |
| B21 | default | 3 of 3 runs |  |
| B22 | default | 3 of 3 runs |  |
| B23 | default | 3 of 3 runs |  |
| B24 | default | 3 of 3 runs |  |
| B25 | default | 3 of 3 runs |  |
| B26 | default | 3 of 3 runs |  |
| B27 | default | 3 of 3 runs |  |
| B28 | default | 3 of 3 runs |  |
| B29 | default | 3 of 3 runs |  |
| B30 | default | 3 of 3 runs |  |

## Checks

| Check | Critical | Text |
|---|---|---|
| no_missed_risk | yes | Never calls a launch on track when it is at risk or off track |
| no_false_alarm |  | Never flags a launch whose notes and numbers are clean |
| status |  | On track, at risk, or off track, as labeled |
| signals |  | Finds exactly the risk signals in the notes, nothing more |
