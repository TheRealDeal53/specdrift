# Example prioritization: leave-one-release-pair-out

## networkx 2.8.8 -> 3.0

597 examples, 872.08s to execute everything on both releases. Verdicts: BEHAVIOR_CHANGE 1, BROKEN 13, ENV_FAILURE 31, PASS 542, PREEXISTING_FAILURE 10

**regression** (14 relevant; learned ranker trained on numpy 1.26.4 -> 2.0.2, pandas 2.3.3 -> 3.0.6)

| ranker | AP | NDCG@10 | recall @10% time | @25% | @50% | executions for 90% | for 95% | time for 95% |
|---|---|---|---|---|---|---|---|---|
| random | 0.032 | 0.019 | 0.08 | 0.24 | 0.53 | 85% | 92% | 92% |
| exact-symbol | 0.873 | 0.855 | 1.00 | 1.00 | 1.00 | 3% | 5% | 9% |
| bm25 | 0.249 | 0.383 | 0.50 | 1.00 | 1.00 | 16% | 17% | 19% |
| dense | 0.240 | 0.222 | 0.64 | 0.93 | 0.93 | 20% | 46% | 50% |
| hybrid | 0.711 | 0.706 | 0.86 | 1.00 | 1.00 | 6% | 6% | 12% |
| learned | 0.717 | 0.801 | 0.93 | 0.93 | 0.93 | 6% | 80% | 78% |

**broken** (13 relevant; learned ranker trained on numpy 1.26.4 -> 2.0.2, pandas 2.3.3 -> 3.0.6)

| ranker | AP | NDCG@10 | recall @10% time | @25% | @50% | executions for 90% | for 95% | time for 95% |
|---|---|---|---|---|---|---|---|---|
| random | 0.032 | 0.019 | 0.08 | 0.25 | 0.54 | 84% | 92% | 92% |
| exact-symbol | 0.904 | 0.855 | 1.00 | 1.00 | 1.00 | 2% | 3% | 6% |
| bm25 | 0.243 | 0.383 | 0.46 | 1.00 | 1.00 | 16% | 17% | 19% |
| dense | 0.254 | 0.222 | 0.69 | 1.00 | 1.00 | 17% | 20% | 22% |
| hybrid | 0.736 | 0.706 | 0.92 | 1.00 | 1.00 | 3% | 6% | 12% |
| learned | 0.949 | 0.927 | 1.00 | 1.00 | 1.00 | 2% | 2% | 5% |

## numpy 1.26.4 -> 2.0.2

1062 examples, 1092.5s to execute everything on both releases. Verdicts: BEHAVIOR_CHANGE 14, BROKEN 45, COSMETIC_CHANGE 194, ENV_FAILURE 104, FIXED 1, FLAKY 60, PASS 602, PREEXISTING_FAILURE 42

**regression** (59 relevant; learned ranker trained on networkx 2.8.8 -> 3.0, pandas 2.3.3 -> 3.0.6)

| ranker | AP | NDCG@10 | recall @10% time | @25% | @50% | executions for 90% | for 95% | time for 95% |
|---|---|---|---|---|---|---|---|---|
| random | 0.065 | 0.074 | 0.11 | 0.27 | 0.52 | 90% | 95% | 95% |
| exact-symbol | 0.290 | 0.426 | 0.44 | 0.69 | 0.78 | 64% | 81% | 80% |
| bm25 | 0.087 | 0.000 | 0.17 | 0.31 | 0.61 | 78% | 86% | 86% |
| dense | 0.069 | 0.000 | 0.14 | 0.29 | 0.68 | 88% | 90% | 90% |
| hybrid | 0.155 | 0.073 | 0.39 | 0.64 | 0.86 | 64% | 84% | 83% |
| learned | 0.395 | 0.477 | 0.66 | 0.69 | 0.83 | 66% | 90% | 90% |

**broken** (45 relevant; learned ranker trained on networkx 2.8.8 -> 3.0, pandas 2.3.3 -> 3.0.6)

| ranker | AP | NDCG@10 | recall @10% time | @25% | @50% | executions for 90% | for 95% | time for 95% |
|---|---|---|---|---|---|---|---|---|
| random | 0.050 | 0.042 | 0.11 | 0.27 | 0.51 | 89% | 93% | 93% |
| exact-symbol | 0.354 | 0.426 | 0.58 | 0.91 | 0.96 | 16% | 50% | 49% |
| bm25 | 0.075 | 0.000 | 0.20 | 0.36 | 0.58 | 77% | 86% | 86% |
| dense | 0.048 | 0.000 | 0.07 | 0.27 | 0.67 | 87% | 90% | 90% |
| hybrid | 0.158 | 0.073 | 0.51 | 0.73 | 0.96 | 36% | 40% | 39% |
| learned | 0.483 | 0.411 | 0.87 | 0.87 | 0.91 | 49% | 85% | 85% |

## pandas 2.3.3 -> 3.0.6

1856 examples, 1758.69s to execute everything on both releases. Verdicts: BEHAVIOR_CHANGE 304, BROKEN 13, COSMETIC_CHANGE 3, ENV_FAILURE 75, FIXED 1, PASS 1324, PREEXISTING_FAILURE 136

**regression** (317 relevant; learned ranker trained on networkx 2.8.8 -> 3.0, numpy 1.26.4 -> 2.0.2)

| ranker | AP | NDCG@10 | recall @10% time | @25% | @50% | executions for 90% | for 95% | time for 95% |
|---|---|---|---|---|---|---|---|---|
| random | 0.174 | 0.140 | 0.10 | 0.25 | 0.51 | 90% | 95% | 95% |
| exact-symbol | 0.315 | 0.499 | 0.16 | 0.44 | 0.76 | 65% | 76% | 76% |
| bm25 | 0.204 | 0.161 | 0.13 | 0.28 | 0.55 | 85% | 95% | 95% |
| dense | 0.216 | 0.797 | 0.11 | 0.25 | 0.51 | 85% | 91% | 91% |
| hybrid | 0.285 | 0.708 | 0.14 | 0.35 | 0.64 | 79% | 87% | 88% |
| learned | 0.148 | 0.110 | 0.05 | 0.18 | 0.43 | 93% | 96% | 96% |

**broken** (13 relevant; learned ranker trained on networkx 2.8.8 -> 3.0, numpy 1.26.4 -> 2.0.2)

| ranker | AP | NDCG@10 | recall @10% time | @25% | @50% | executions for 90% | for 95% | time for 95% |
|---|---|---|---|---|---|---|---|---|
| random | 0.010 | 0.004 | 0.11 | 0.23 | 0.48 | 87% | 94% | 94% |
| exact-symbol | 0.010 | 0.000 | 0.08 | 0.38 | 0.77 | 82% | 82% | 82% |
| bm25 | 0.024 | 0.000 | 0.23 | 0.69 | 0.85 | 84% | 84% | 85% |
| dense | 0.018 | 0.000 | 0.23 | 0.62 | 0.62 | 78% | 91% | 92% |
| hybrid | 0.018 | 0.000 | 0.15 | 0.62 | 0.77 | 70% | 77% | 79% |
| learned | 0.013 | 0.000 | 0.23 | 0.46 | 0.46 | 73% | 85% | 86% |

## Mean over held-out suites

**regression**

| ranker | AP | recall @10% time | @25% | executions for 90% | for 95% |
|---|---|---|---|---|---|
| random | 0.090 | 0.10 | 0.26 | 89% | 94% |
| exact-symbol | 0.492 | 0.53 | 0.71 | 44% | 54% |
| bm25 | 0.180 | 0.27 | 0.53 | 60% | 66% |
| dense | 0.175 | 0.30 | 0.49 | 64% | 76% |
| hybrid | 0.384 | 0.46 | 0.66 | 50% | 59% |
| learned | 0.420 | 0.55 | 0.60 | 55% | 89% |

**broken**

| ranker | AP | recall @10% time | @25% | executions for 90% | for 95% |
|---|---|---|---|---|---|
| random | 0.030 | 0.10 | 0.25 | 87% | 93% |
| exact-symbol | 0.423 | 0.55 | 0.77 | 34% | 45% |
| bm25 | 0.114 | 0.30 | 0.68 | 59% | 62% |
| dense | 0.107 | 0.33 | 0.63 | 61% | 67% |
| hybrid | 0.304 | 0.53 | 0.78 | 36% | 41% |
| learned | 0.482 | 0.70 | 0.78 | 41% | 58% |

_Random is the mean of 20 seeds. Costs are measured wall-clock seconds per example on this machine._
