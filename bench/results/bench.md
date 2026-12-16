# Ranking benchmark: tabula 1.0 -> 2.0

18 examples, 9 verified regressions, 2.3138s to execute everything.

| ranker | NDCG@10 | recall @ 10% time | recall @ 25% time | recall @ 50% time | time to 100% recall |
|---|---|---|---|---|---|
| random (mean of 50 seeds) | 0.520 | 0.05 | 0.22 | 0.47 | 95% |
| exact-symbol | 1.000 | 0.11 | 0.44 | 0.89 | 53% |
| bm25 | 0.845 | 0.11 | 0.44 | 0.67 | 75% |
| dense | 0.767 | 0.11 | 0.44 | 0.67 | 90% |
| hybrid | 0.926 | 0.11 | 0.44 | 0.78 | 75% |

Verdicts: BEHAVIOR_CHANGE 2, BROKEN 7, ENV_FAILURE 1, FLAKY 1, PASS 7

_Single small fixture suite; numbers describe this suite only and are not a general claim. Execution cost is wall-clock time measured on this machine._
