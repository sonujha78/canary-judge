# Canary drill: error_regression

- Service: demo-app
- Decision: **ROLLBACK**
- Gate exit code: **2**
- Blast radius: 28.1% of requests hit the canary
- Time from first canary traffic to rollback: 45 s

## Steps

| Traffic % | Stable n | Canary n | Decision |
|---|---|---|---|
| 25 | 435 | 170 | rollback |

### Evidence at 25% traffic

| Check | Status | Detail |
|---|---|---|
| health | pass | canary is up |
| slo_error | fail | canary error rate 0.0647 vs SLO 0.02 |
| slo_p95 | pass | canary p95 0.043s vs SLO 0.5s |
| rel_error | fail | diff +0.0647, z=5.35, p=0.0000 |
| rel_p99 | pass | p99 ratio 1.00 (limit 1.5) |
| saturation | pass | canary memory 0.0 MiB (limit 20 MiB) |
