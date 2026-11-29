# Canary drill: crash_loop

- Service: demo-app
- Decision: **ROLLBACK**
- Gate exit code: **2**
- Blast radius: 0.0% of requests hit the canary
- Time from first canary traffic to rollback: 45 s

## Steps

| Traffic % | Stable n | Canary n | Decision |
|---|---|---|---|
| 25 | 0 | 0 | rollback |

### Evidence at 25% traffic

| Check | Status | Detail |
|---|---|---|
| health | fail | canary is down |
