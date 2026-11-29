import json, sys, yaml


def caught_by(r):
    last = r["steps"][-1]["checks"]
    failed = [c["name"] for c in last if c["status"] == "fail"]
    unknown = [c["name"] for c in last if c["status"] == "unknown"]
    return failed, unknown


def verify(truth_path="scenarios/ground_truth.yaml", results_dir="results"):
    truth = yaml.safe_load(open(truth_path))
    bad = 0
    for name, exp in truth.items():
        r = json.load(open(f"{results_dir}/{name}.json"))
        failed, unknown = caught_by(r)
        ok = r["decision"] == exp["decision"] and r["gate"] == exp["gate"]
        cb = exp["caught_by"]
        if cb == "none":
            ok = ok and not failed and not unknown
        elif cb == "not_enough_data":
            ok = ok and bool(unknown)
        else:
            ok = ok and cb in failed
        print(f"{'OK  ' if ok else 'FAIL'} {name}: decision={r['decision']} gate={r['gate']} expected={exp['decision']}/{exp['gate']} caught_by={cb}")
        bad += 0 if ok else 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(verify())
