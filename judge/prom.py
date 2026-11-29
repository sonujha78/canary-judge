import json, urllib.parse, urllib.request
from judge.decide import Side

URL = "http://localhost:21090"


def q(expr):
    u = URL + "/api/v1/query?" + urllib.parse.urlencode({"query": expr})
    with urllib.request.urlopen(u, timeout=10) as r:
        res = json.load(r)["data"]["result"]
    if not res:
        return None
    v = float(res[0]["value"][1])
    return None if v != v else v


def side(version, job, w):
    n = q(f'sum(increase(http_requests_total{{version="{version}"}}[{w}s]))') or 0
    err = q(f'sum(increase(http_requests_total{{version="{version}",status="500"}}[{w}s]))') or 0
    hist = f'sum by (le)(rate(http_request_duration_seconds_bucket{{version="{version}"}}[{w}s]))'
    p95 = q(f"histogram_quantile(0.95, {hist})") or 0.0
    p99 = q(f"histogram_quantile(0.99, {hist})") or 0.0
    mem = q(f'max(app_memory_bytes{{version="{version}"}})') or 0.0
    up = q(f'up{{job="{job}"}}') == 1.0
    return Side(up=up, n=int(round(n)), errors=int(round(err)), p95=p95, p99=p99, mem=mem)
