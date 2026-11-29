# Canary drill: leak

- Service: demo-app
- Decision: **ROLLBACK**
- Gate exit code: **2**
- Blast radius: 35.68% of requests hit the canary
- Time from first canary traffic to rollback: 91 s

## Steps

| Traffic % | Stable n | Canary n | Decision |
|---|---|---|---|
| 25 | 461 | 133 | promote |
| 50 | 305 | 292 | rollback |

### Evidence at 25% traffic

| Check | Status | Detail |
|---|---|---|
| health | pass | canary is up |
| slo_error | pass | canary error rate 0.0000 vs SLO 0.02 |
| slo_p95 | pass | canary p95 0.045s vs SLO 0.5s |
| rel_error | pass | diff +0.0000, z=0.00, p=0.5000 |
| rel_p99 | pass | p99 ratio 1.01 (limit 1.5) |
| saturation | pass | canary memory 12.4 MiB (limit 20 MiB) |

### Evidence at 50% traffic

| Check | Status | Detail |
|---|---|---|
| health | pass | canary is up |
| slo_error | pass | canary error rate 0.0000 vs SLO 0.02 |
| slo_p95 | pass | canary p95 0.044s vs SLO 0.5s |
| rel_error | pass | diff +0.0000, z=0.00, p=0.5000 |
| rel_p99 | pass | p99 ratio 1.00 (limit 1.5) |
| saturation | fail | canary memory 39.8 MiB (limit 20 MiB) |
