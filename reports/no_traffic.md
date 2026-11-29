# Canary drill: no_traffic

- Service: demo-app
- Decision: **INCONCLUSIVE**
- Gate exit code: **1**
- Blast radius: 0.0% of requests hit the canary
- Time from first canary traffic to rollback: 45 s

## Steps

| Traffic % | Stable n | Canary n | Decision |
|---|---|---|---|
| 25 | 0 | 0 | inconclusive |

### Evidence at 25% traffic

| Check | Status | Detail |
|---|---|---|
| health | pass | canary is up |
| slo_error | unknown | not enough data (canary n=0, stable n=0, need 100) |
| slo_p95 | unknown | not enough data (canary n=0, stable n=0, need 100) |
| rel_error | unknown | not enough data (canary n=0, stable n=0, need 100) |
| rel_p99 | unknown | not enough data (canary n=0, stable n=0, need 100) |
| saturation | unknown | not enough data (canary n=0, stable n=0, need 100) |
