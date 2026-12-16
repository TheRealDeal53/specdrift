# SpecDrift on real libraries

Everything below comes from `eval/<library>/report.json`, `eval/results/ltr.json` and `eval/results.json`.
To regenerate it, run the commands at the bottom. Measured 2026-12-13 on an Apple M4 laptop (10 cores) with `workers = 8`.

## Corpus

The corpus is every docstring example (`>>>` session) in each library's public modules, collected from the old release.
- One docstring is one example.
- Examples marked `+SKIP` are dropped.
- The import prelude the docs assume (`import numpy as np`, …) is prepended.
- No example was written or selected by hand.

| release pair | docstring examples | statements | API changes (excl. added) |
|---|---|---|---|
| networkx 2.8.8 → 3.0 | 597 | 3,753 | 143 |
| numpy 1.26.4 → 2.0.2 | 1,062 | 6,729 | 836 |
| pandas 2.3.3 → 3.0.6 | 1,856 | 8,882 | 969 |
| **total** | **3,515** | **19,364** | |

Each example runs twice on each release in a sandbox, which is 14,060 executions in all. Two runs per release are needed to separate flakes from regressions.

## Verdicts

| | networkx | numpy | pandas | total |
|---|---|---|---|---|
| BROKEN (ran on old, raises on new) | 13 | 45 | 13 | **71** |
| BEHAVIOR_CHANGE (runs on both, different output) | 1 | 14 | 304 | **319** |
| COSMETIC_CHANGE (scalar repr / float noise only) | 0 | 194 | 3 | 197 |
| FLAKY (differs between repeats on one release) | 0 | 60 | 0 | 60 |
| ENV_FAILURE / PREEXISTING_FAILURE | 41 | 146 | 211 | 398 |
| PASS | 542 | 602 | 1,324 | 2,468 |

**COSMETIC_CHANGE was added during this evaluation.** In the first pass, numpy showed 208 output changes. Of those, 173 were only NumPy 2's new scalar repr (`np.float64(1.5)` where 1.x printed `1.5`, NEP 51), and most of the rest were float noise around 1e-17. Reporting those as regressions would have inflated the numpy count about 15×.

What the 390 regressions are:
- **numpy:** 43 of 59 are uses of removed or moved names (`np.NaN`, `np.mat`, `np.RankWarning`, …). 12 are value or structure changes, such as a function returning a tuple instead of a list.
- **pandas:** dominated by two intentional pandas 3 default changes. 146 come from the new `str` dtype, and 127 from datetime/timedelta resolution (`datetime64[ns]` → `[us]`). 28 are other value changes, and 13 are crashes (`GroupBy.fillna`, `DataFrame.first` and `Tick.is_anchored` removed; `pytz` no longer installed).
- **networkx:** 13 removed functions (`to_numpy_matrix`, `write_gpickle`, `pagerank_numpy`, …) and one `matrix` → `array` value change.

### Precision audit

The audit sample is 40 regressions drawn with seed 20261213 from all 390 (`eval/audit.json`).
- **40 of 40 are genuine**: the example's observable behaviour really differs between the releases.
- **The audit was done by Claude (an AI assistant)**, reading each example and both outputs. It was not an independent human review. Before quoting it, re-check a few items yourself.

## Prioritization: which examples to run first

The evaluation is leave-one-library-out: each ranker orders one library's examples, and the cost of each example is its measured wall-clock time. The table reports the share of all executions needed before the ranker has found 90% and 95% of the regressions. Lower is better.

**BROKEN only (crashes):**

| ranker | networkx 90% | numpy 90% | pandas 90% | mean 90% | mean 95% | mean AP |
|---|---|---|---|---|---|---|
| random (20 seeds) | 84% | 89% | 87% | 87% | 93% | 0.03 |
| **exact-symbol (severity-weighted)** | **2%** | **16%** | 82% | **34%** | **45%** | 0.42 |
| hybrid (RRF of symbol + BM25 + dense) | 3% | 36% | 70% | 36% | 41% | 0.30 |
| learned (logistic, trained on the other two) | 2% | 49% | 73% | 41% | 58% | 0.48 |

**All regressions:** exact-symbol reaches 90% recall at 44% of executions on average (random: 89%), and 95% recall at 54% (random: 94%).

Caveats:
- **Severity weighting came after the first results.** It ranks removed > signature > return/kind > deprecated > doc. I added it after an unweighted count scored 0 NDCG@10 on numpy, where 700 examples tied. The weights are fixed by hand, not fitted, but the change was prompted by this data.
- **Pandas crashes rank no better than random.** They come from methods removed on objects the static resolver cannot type, such as `df.groupby(...).fillna`.
- **The learned ranker is not a win.** It has the best mean AP for crashes, but it is worse at 95% recall and on pandas. Three libraries are too little training data, so it is not part of the claim.

### Static resolver vs grep

This compares which examples each method ties to a changed symbol, and how many of those actually regressed.

| | networkx | numpy | pandas |
|---|---|---|---|
| resolver: flagged / precision / recall (crashes) | 31 / 45% / 100% | 702 / 8% / 98% | 787 / 29% / 62% |
| name grep: flagged / precision / recall (crashes) | 68 / 21% / 100% | 925 / 6% / 100% | 1,466 / 21% / 100% |

The resolver flags about half as many examples, with higher precision. Grep has better recall on pandas. Neither dominates.

## Repairs

| | networkx | numpy | pandas |
|---|---|---|---|
| crashes | 13 | 45 | 13 |
| verified repairs (pending human review) | 3 | 12 | 0 |

- **What "verified" means.** A repair is verified when:
  - assertions are unchanged;
  - it runs on the new release;
  - its output matches the old release, allowing only the same cosmetic differences the verdicts allow.
  - An example with no assertion, output or value cannot be verified and is rejected.
- **Correctness.** I read all 15 diffs and all are correct (`from_numpy_matrix → from_numpy_array`, `np.NaN → np.nan`, `np.byte_bounds → np.lib.array_utils.byte_bounds`, `np.mat → np.asmatrix`, …).
- **How the first pass went wrong, and what was fixed.** The first pass reported 9 verified repairs, and 3 were wrong: `np.RankWarning → np.clongdouble`, accepted because the example printed nothing. That exposed two bugs, and both were fixed:
  - The rename detector treated two parameterless classes as a perfect match.
  - The verifier accepted "same output" when there was no output.
- **Development-set result.** The repair rules (module moves, alias spellings, case-only renames) were improved while looking at these crashes. So 15/71 (21%) is a development-set number, not a held-out one.
- **The LLM proposer was not run** (no API credentials), so there is no LLM acceptance rate.

## Throughput

| | networkx | numpy | pandas |
|---|---|---|---|
| cold scan wall time (8 workers) | 190 s | 240 s | 400 s |
| examples / hour | 11,300 | 16,000 | 16,700 |
| sandboxed executions / hour | 45,300 | 63,800 | 66,800 |

A re-scan with unchanged inputs replays from the content-addressed execution cache, with 0 s of execution.

Also during this evaluation, the hashing dense ranker was moved to sparse vectors with an inverted index. That gives the same scores (max difference 1e-15) and a 38× speedup (9.6 s → 0.25 s on networkx). It made the full leave-one-out evaluation take 42 s instead of more than 15 min.

## Evidence page

<https://claude.ai/artifact/UAABVUesdL8B3vetraoGDz> shows every number above next to the records it comes from:
- all 390 regressions, with each example's code and what each release produced;
- all 15 repair diffs;
- the recall-vs-runs curves per library;
- the audit sample.

The data files behind it are `eval/evidence/*.json`, generated by `eval/build_evidence.py`. The page source is `eval/evidence/page.html`.

## Reproduce

```bash
engine/.venv/bin/specdrift corpus --config eval/numpy/suite.toml        # same for pandas, networkx
engine/.venv/bin/specdrift scan --config eval/numpy/suite.toml --out eval/numpy/report.json
engine/.venv/bin/specdrift ltr --configs eval/networkx/suite.toml eval/numpy/suite.toml eval/pandas/suite.toml --out eval/results
engine/.venv/bin/python eval/analyze.py
engine/.venv/bin/python eval/build_evidence.py
```
