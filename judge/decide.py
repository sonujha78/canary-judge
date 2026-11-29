from dataclasses import dataclass
from judge import stats

PASS, FAIL, UNKNOWN = "pass", "fail", "unknown"
PROMOTE, INCONCLUSIVE, ROLLBACK = "promote", "inconclusive", "rollback"
GATE = {PROMOTE: 0, INCONCLUSIVE: 1, ROLLBACK: 2}


@dataclass
class Side:
    up: bool
    n: int          # requests in this step window
    errors: int
    p95: float      # seconds
    p99: float      # seconds
    mem: float = 0.0  # bytes


@dataclass
class Rules:
    min_samples: int = 500
    slo_error: float = 0.02
    slo_p95: float = 0.5
    max_error_diff: float = 0.005   # allowed absolute error-rate gap vs stable
    alpha: float = 0.01             # significance for the error test
    max_p99_ratio: float = 1.5      # canary p99 / stable p99
    max_mem_bytes: float = 20 * 1024 * 1024  # saturation limit


def evaluate(stable: Side, canary: Side, r: Rules) -> list:
    checks = []
    checks.append(("health", PASS if canary.up else FAIL,
                   "canary is up" if canary.up else "canary is down"))
    enough = canary.n >= r.min_samples and stable.n >= r.min_samples
    if not canary.up:
        return checks
    if not enough:
        detail = f"not enough data (canary n={canary.n}, stable n={stable.n}, need {r.min_samples})"
        for name in ("slo_error", "slo_p95", "rel_error", "rel_p99", "saturation"):
            checks.append((name, UNKNOWN, detail))
        return checks

    rate = canary.errors / canary.n
    checks.append(("slo_error", PASS if rate <= r.slo_error else FAIL,
                   f"canary error rate {rate:.4f} vs SLO {r.slo_error}"))
    checks.append(("slo_p95", PASS if canary.p95 <= r.slo_p95 else FAIL,
                   f"canary p95 {canary.p95:.3f}s vs SLO {r.slo_p95}s"))

    z = stats.two_proportion_z(stable.errors, stable.n, canary.errors, canary.n)
    p = stats.p_value_one_sided(z)
    diff = rate - stable.errors / stable.n
    bad = p < r.alpha and diff > r.max_error_diff
    checks.append(("rel_error", FAIL if bad else PASS,
                   f"diff {diff:+.4f}, z={z:.2f}, p={p:.4f}"))

    ratio = canary.p99 / stable.p99 if stable.p99 > 0 else 1.0
    checks.append(("rel_p99", PASS if ratio <= r.max_p99_ratio else FAIL,
                   f"p99 ratio {ratio:.2f} (limit {r.max_p99_ratio})"))
    checks.append(("saturation", PASS if canary.mem <= r.max_mem_bytes else FAIL,
                   f"canary memory {canary.mem / 1048576:.1f} MiB (limit {r.max_mem_bytes / 1048576:.0f} MiB)"))
    return checks


def decide(checks: list) -> str:
    states = [s for _, s, _ in checks]
    if FAIL in states:
        return ROLLBACK
    if UNKNOWN in states:
        return INCONCLUSIVE
    return PROMOTE


def gate_code(decision: str) -> int:
    return GATE[decision]
