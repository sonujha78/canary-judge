import math
from datetime import datetime


def error_rate(errors: int, total: int) -> float:
    if total <= 0:
        raise ValueError("total must be > 0")
    return errors / total


def two_proportion_z(stable_err: int, stable_n: int, canary_err: int, canary_n: int) -> float:
    """z-score that canary error rate is higher than stable (pooled)."""
    p1 = stable_err / stable_n
    p2 = canary_err / canary_n
    pooled = (stable_err + canary_err) / (stable_n + canary_n)
    se = math.sqrt(pooled * (1 - pooled) * (1 / stable_n + 1 / canary_n))
    if se == 0:
        return 0.0
    return (p2 - p1) / se


def p_value_one_sided(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2))


def enough_samples(n: int, minimum: int) -> bool:
    return n >= minimum


def blast_radius_percent(canary_requests: int, total_requests: int) -> float:
    if total_requests <= 0:
        raise ValueError("total_requests must be > 0")
    return 100.0 * canary_requests / total_requests


def seconds_between(start_iso: str, end_iso: str) -> float:
    return (datetime.fromisoformat(end_iso) - datetime.fromisoformat(start_iso)).total_seconds()
