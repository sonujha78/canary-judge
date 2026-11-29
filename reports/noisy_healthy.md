# Canary drill: noisy_healthy

- Service: demo-app
- Decision: **PROMOTE**
- Gate exit code: **0**
- Blast radius: 36.16% of requests hit the canary
- Rollback: not needed

## Steps

| Traffic % | Stable n | Canary n | Decision |
|---|---|---|---|
| 25 | 451 | 136 | promote |
| 50 | 308 | 294 | promote |

### Evidence at 25% traffic

| Check | Status | Detail |
|---|---|---|
| health | pass | canary is up |
| slo_error | pass | canary error rate 0.0000 vs SLO 0.02 |
| slo_p95 | pass | canary p95 0.044s vs SLO 0.5s |
| rel_error | pass | diff +0.0000, z=0.00, p=0.5000 |
| rel_p99 | pass | p99 ratio 1.00 (limit 1.5) |
| saturation | pass | canary memory 0.0 MiB (limit 20 MiB) |

### Evidence at 50% traffic

| Check | Status | Detail |
|---|---|---|
| health | pass | canary is up |
| slo_error | pass | canary error rate 0.0000 vs SLO 0.02 |
| slo_p95 | pass | canary p95 0.045s vs SLO 0.5s |
| rel_error | pass | diff +0.0000, z=0.00, p=0.5000 |
| rel_p99 | pass | p99 ratio 1.00 (limit 1.5) |
| saturation | pass | canary memory 0.0 MiB (limit 20 MiB) |
