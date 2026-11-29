import json, sys, os
from judge import stats


def render(r: dict) -> str:
    out = [f"# Canary drill: {r['scenario']}", ""]
    out.append(f"- Service: {r['service']}")
    out.append(f"- Decision: **{r['decision'].upper()}**")
    out.append(f"- Gate exit code: **{r['gate']}**")
    out.append(f"- Blast radius: {r['blast_radius_percent']}% of requests hit the canary")
    if "recovered" in r:
        secs = stats.seconds_between(r["bad_since"], r["recovered"])
        out.append(f"- Time from first canary traffic to rollback: {secs:.0f} s")
    else:
        out.append("- Rollback: not needed")
    out += ["", "## Steps", "", "| Traffic % | Stable n | Canary n | Decision |", "|---|---|---|---|"]
    for s in r["steps"]:
        out.append(f"| {s['traffic_percent']} | {s['stable_n']} | {s['canary_n']} | {s['decision']} |")
    for s in r["steps"]:
        out += ["", f"### Evidence at {s['traffic_percent']}% traffic", "",
                "| Check | Status | Detail |", "|---|---|---|"]
        for c in s["checks"]:
            out.append(f"| {c['name']} | {c['status']} | {c['detail']} |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    for path in sys.argv[1:]:
        r = json.load(open(path))
        dest = os.path.join("reports", r["scenario"] + ".md")
        open(dest, "w").write(render(r))
        print("wrote", dest)
