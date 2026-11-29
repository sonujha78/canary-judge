import json, sys, time
from datetime import datetime, timezone
import yaml
from judge import prom, traffic
from judge.decide import Rules, evaluate, decide, gate_code, PROMOTE, ROLLBACK

now = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")


def run(cfg_path, scenario):
    cfg = yaml.safe_load(open(cfg_path))
    rules = Rules(**cfg.get("rules", {}))
    w = cfg["step_seconds"]
    result = {"scenario": scenario, "service": cfg["service"], "started": now(), "steps": []}
    canary_total = all_total = 0
    decision = PROMOTE
    for pct in cfg["steps"]:
        traffic.set_weight(pct)
        if "bad_since" not in result:
            result["bad_since"] = now()
        time.sleep(w)
        stable = prom.side(cfg["stable"], "cjg-stable", w)
        canary = prom.side(cfg["canary"], "cjg-canary", w)
        checks = evaluate(stable, canary, rules)
        decision = decide(checks)
        canary_total += canary.n
        all_total += canary.n + stable.n
        result["steps"].append({
            "traffic_percent": pct, "stable_n": stable.n, "canary_n": canary.n,
            "decision": decision,
            "checks": [{"name": n, "status": s, "detail": d} for n, s, d in checks]})
        print(f"step {pct}%: {decision}")
        if decision != PROMOTE:
            traffic.set_weight(0)
            result["recovered"] = now()
            break
    else:
        traffic.set_weight(100)
    result["decision"] = decision
    result["gate"] = gate_code(decision)
    result["blast_radius_percent"] = round(100.0 * canary_total / all_total, 2) if all_total else 0.0
    result["finished"] = now()
    out = f"results/{scenario}.json"
    json.dump(result, open(out, "w"), indent=2)
    print(f"decision={decision} gate={result['gate']} -> {out}")
    return result["gate"]


if __name__ == "__main__":
    try:
        sys.exit(run(sys.argv[1], sys.argv[2]))
    except Exception as e:
        print(f"tool error: {type(e).__name__}", file=sys.stderr)
        sys.exit(3)
