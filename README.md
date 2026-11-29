# Canary Judge

Automated canary analysis and rollback gate. It shifts traffic step by step from a stable version to a new (canary) version, compares both with layered statistical checks, and decides **promote**, **inconclusive** or **rollback**. Every decision is recorded as evidence and can be replayed later.

Everything runs locally and in CI, with no paid cloud services.

## Why I built this

Teams say "we do safe deployments", but a release is often promoted because "the dashboard looked fine". A slow error rate or a latency regression can hide inside an average, and nobody records why a release was promoted. A release that was never compared against the old version is a hope, not a deployment.

Canary Judge replaces "someone watches graphs and clicks promote" with a repeatable, evidence-based decision.

## Architecture

```mermaid
flowchart LR
    LG[cjg-loadgen<br/>load generator] --> NX[cjg-nginx<br/>weighted split :21000]
    NX -->|stable share| ST[cjg-stable<br/>v1]
    NX -->|canary share| CA[cjg-canary<br/>v2 + injected fault]
    PR[cjg-prometheus :21090] -->|scrape /metrics every 5s| ST
    PR -->|scrape /metrics every 5s| CA
    J[Judge<br/>python] -->|reads error rate, p95, p99, memory| PR
    J -->|writes split.conf + nginx reload| NX
    J --> R[results/*.json]
    R --> RP[reports/*.md]
    R --> V[verify vs ground_truth.yaml]
    V --> CI[GitHub Actions]
```

## How a rollout works

1. The judge sets the canary weight (for example 25%, then 50%).
2. It waits one step window, then reads real metrics for both versions from Prometheus.
3. It runs the checks, from cheap to expensive:
   - **health**: the canary is up.
   - **slo_error / slo_p95**: the canary alone is inside the SLO.
   - **rel_error**: the canary error rate is not worse than stable (two-proportion z-test, so noise is not treated as a regression).
   - **rel_p99**: the canary p99 is not much worse than stable (catches regressions hidden in the average).
   - **saturation**: the canary memory is inside the limit (catches slow leaks).
4. It decides:
   - **promote** only if every check passed.
   - **rollback** if any check failed with enough data (traffic goes back to 0%).
   - **inconclusive** if a check could not run or there was not enough data. It is never silently counted as promote.
5. It saves the whole rollout as a JSON file, and a report is generated from that file.

## Gate exit codes

| Code | Meaning |
|---|---|
| 0 | promoted |
| 1 | inconclusive, needs a human |
| 2 | rolled back |
| 3 | tool error |

## Safety

- Only containers with the `cjg-` prefix can be touched. The traffic code refuses anything else (`judge/traffic.py`).
- Demo ports start at 21000 (`21000` proxy, `21090` Prometheus).
- Reports contain only counts and aggregates, no secrets and no user data.

## Scenarios and results

The expected outcome of every scenario is written in `scenarios/ground_truth.yaml` before the drill runs. Faults are injected by a separate script (`scripts/inject.sh`).

| Scenario | Injected fault | Decision | Gate | Caught by |
|---|---|---|---|---|
| healthy | none | promote | 0 | none |
| noisy_healthy | 0.3% random errors (harmless noise) | promote | 0 | none (no false rollback) |
| error_regression | 5% of requests return 500 | rollback | 2 | rel_error |
| p99_regression | 2% of requests take 1 s, mean looks normal | rollback | 2 | rel_p99 |
| leak | 100 KB leaked per request | rollback | 2 | saturation |
| no_traffic | load generator stopped | inconclusive | 1 | not_enough_data |
| crash_loop | canary exits at start | rollback | 2 | health |

### Real output of the final full run (`scripts/run_all.sh`)

```
=== healthy ===
step 25%: promote
step 50%: promote
decision=promote gate=0 -> results/healthy.json
=== noisy_healthy ===
step 25%: promote
step 50%: promote
decision=promote gate=0 -> results/noisy_healthy.json
=== error_regression ===
step 25%: rollback
decision=rollback gate=2 -> results/error_regression.json
=== p99_regression ===
step 25%: rollback
decision=rollback gate=2 -> results/p99_regression.json
=== leak ===
step 25%: promote
step 50%: rollback
decision=rollback gate=2 -> results/leak.json
=== no_traffic ===
step 25%: inconclusive
decision=inconclusive gate=1 -> results/no_traffic.json
=== crash_loop ===
step 25%: rollback
decision=rollback gate=2 -> results/crash_loop.json
```

### Evidence: which check caught which fault

**error_regression** (canary error rate 7.59% vs SLO 2%):

```
health pass | canary is up
slo_error fail | canary error rate 0.0759 vs SLO 0.02
slo_p95 pass | canary p95 0.045s vs SLO 0.5s
rel_error fail | diff +0.0759, z=5.79, p=0.0000
rel_p99 pass | p99 ratio 1.00 (limit 1.5)
```

**p99_regression** (error rate and p95 are normal, only the tail is bad; in an earlier run it was promoted at 25% and caught at 50% with a p99 ratio of 34.07):

```
50 health pass | canary is up
50 slo_error pass | canary error rate 0.0000 vs SLO 0.02
50 slo_p95 pass | canary p95 0.045s vs SLO 0.5s
50 rel_error pass | diff +0.0000, z=0.00, p=0.5000
50 rel_p99 fail | p99 ratio 34.07 (limit 1.5)
```

**leak** (memory grows with traffic share):

```
25 saturation pass | canary memory 15.5 MiB (limit 20 MiB)
50 saturation fail | canary memory 44.4 MiB (limit 20 MiB)
```

### Ground-truth verification (`python -m judge.verify`)

```
OK   healthy: decision=promote gate=0 expected=promote/0 caught_by=none
OK   noisy_healthy: decision=promote gate=0 expected=promote/0 caught_by=none
OK   error_regression: decision=rollback gate=2 expected=rollback/2 caught_by=rel_error
OK   p99_regression: decision=rollback gate=2 expected=rollback/2 caught_by=rel_p99
OK   leak: decision=rollback gate=2 expected=rollback/2 caught_by=saturation
OK   no_traffic: decision=inconclusive gate=1 expected=inconclusive/1 caught_by=not_enough_data
OK   crash_loop: decision=rollback gate=2 expected=rollback/2 caught_by=health
verify exit: 0
```

Detailed evidence per check and step is in `reports/<scenario>.md`. The raw recorded results are in `results/<scenario>.json`.

## Tests

16 unit tests pass (statistics, decision logic, replay). Worked examples checked by hand:

- stable 10 errors in 10,000 requests, canary 30 errors in 2,000: error rates 0.1% and 1.5%, z about 9.92, flagged.
- Rollback from 10:00:00 to 10:06:40 means 400 s time to recover.
- Blast radius 2,000 of 12,000 requests is 16.67%.

## Replay and CI

A recorded drill is a file, so the same report can be generated again at any time and it is identical (tested).

The GitHub Actions workflow (`.github/workflows/replay.yml`) runs the unit tests, regenerates all reports from the recorded drills (it fails if they differ from the committed ones), and verifies every status and gate code against the ground truth.

### CI proof

I deliberately changed one expected result (healthy expected as rollback/2). Verify failed, so CI failed:

```
FAIL healthy: decision=promote gate=0 expected=rollback/2 caught_by=none
verify exit: 1
```

After `git revert`, everything passed again:

```
OK   healthy: decision=promote gate=0 expected=promote/0 caught_by=none
verify exit: 0
```

The Actions page shows a red run for the breaking commit and a green run for the revert commit.

## Build log (step by step)

1. **Repository**: public repo, MIT license, topics, project skeleton and `.gitignore`.
2. **Demo service** (`app/`): a small Flask app in two versions, with Prometheus metrics (requests, latency histogram, memory) and a `FAULT` environment variable to inject faults. Why: real metrics from real traffic, not fake numbers. Checked with `curl` on port 21001 (`v1`, `ok`, `http_requests_total` counter).
3. **Traffic proxy** (`config/nginx/`): nginx with `split_clients`. The weight lives in one file that the judge rewrites, followed by `nginx -s reload`, so no restart is needed. Checked: at 0% all 20 requests went to v1, at 50% it was 19 v1 and 21 v2.
4. **Observability**: Prometheus scrapes both versions every 5 s, and a load generator sends constant traffic. Docker Compose stack with the `cjg-` prefix. Checked: Prometheus returned rates for both `v1` and `v2`.
5. **Statistics** (`judge/stats.py`): error rate, two-proportion z-test, one-sided p-value, blast radius, time maths. 7 tests passed.
6. **Decision logic** (`judge/decide.py`): layered checks and the three honest decisions, with gate codes. 13 tests passed (healthy, noisy, error regression, p99 regression, no traffic, crash loop).
7. **Rollout runner** (`judge/rollout.py`, `judge/prom.py`, `judge/traffic.py`): reads Prometheus, shifts traffic, rolls back automatically, records JSON. First real drill (healthy) gave promote, gate 0.
8. **Fault injector and ground truth** (`scripts/inject.sh`, `scenarios/ground_truth.yaml`): the expected result is written before the drill. Why: so the result cannot be bent to fit the answer.
9. **Saturation check**: the leak scenario needed a `saturation` check that did not exist yet, so I added it with a test (14 tests passed). Lesson: the ground truth exposed a gap in the judge.
10. **Run all scenarios** (`scripts/run_all.sh`): records all 7 drills with the final judge, in about 12 minutes.
11. **Reports and verify** (`judge/report.py`, `judge/verify.py`): Markdown reports from recorded JSON, replay-safe, and a ground-truth check with exit codes. 16 tests passed.
12. **CI**: GitHub Actions replays the drills and checks decisions. Proved once by breaking an expectation on purpose and reverting.

## What I learned

- Small traffic shares can hide a rare problem (2% slow requests): a regression may be caught at 25% in one run and at 50% in another, depending on sample size. That is why a minimum sample size and an "inconclusive" state matter.
- Averages hide tail latency, so p99 needs its own check.
- Writing the expected result before the drill exposed a missing check (saturation).
- A tool must say when it is unsure: with no traffic the answer is "inconclusive", never "promote".

## Run it yourself

```bash
git clone https://github.com/sonujha78/canary-judge.git
cd canary-judge
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q

# full drill of all scenarios (about 12 minutes, needs Docker)
./scripts/run_all.sh
python -m judge.report results/*.json
python -m judge.verify
```

## Project layout

```
app/          demo service (two versions, fault injection)
config/       nginx, Prometheus and rollout configuration
judge/        stats, decision logic, rollout runner, reports, verify
scenarios/    ground truth (expected results)
scripts/      inject.sh, run_all.sh
results/      recorded drills (JSON)
reports/      generated Markdown reports
tests/        unit tests
```

## License

MIT
