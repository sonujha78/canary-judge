# Canary drill: p99_regression

- Service: demo-app
- Decision: **ROLLBACK**
- Gate exit code: **2**
- Blast radius: 24.06% of requests hit the canary
- Time from first canary traffic to rollback: 45 s

## Steps

| Traffic % | Stable n | Canary n | Decision |
|---|---|---|---|
| 25 | 404 | 128 | rollback |

### Evidence at 25% traffic

| Check | Status | Detail |
|---|---|---|
| health | pass | canary is up |
| slo_error | pass | canary error rate 0.0000 vs SLO 0.02 |
| slo_p95 | pass | canary p95 0.049s vs SLO 0.5s |
| rel_error | pass | diff +0.0000, z=0.00, p=0.5000 |
| rel_p99 | fail | p99 ratio 44.13 (limit 1.5) |
| saturation | pass | canary memory 0.0 MiB (limit 20 MiB) |
