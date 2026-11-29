import os, time, random
from flask import Flask, Response
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

VERSION = os.getenv("VERSION", "v1")
FAULT = os.getenv("FAULT", "none")  # none | errors | latency_p99 | leak | crash

if FAULT == "crash":
    os._exit(1)

app = Flask(__name__)
REQS = Counter("http_requests_total", "Total requests", ["version", "status"])
LAT = Histogram("http_request_duration_seconds", "Request latency", ["version"],
                buckets=(.01, .025, .05, .1, .25, .5, 1, 2.5))
MEM = Gauge("app_memory_bytes", "Simulated memory use", ["version"])
_leak = []

@app.route("/")
def index():
    start = time.time()
    status = 200
    time.sleep(random.uniform(0.005, 0.03))
    if FAULT == "errors" and random.random() < 0.05:
        status = 500
    if FAULT == "noisy" and random.random() < 0.003:
        status = 500
    if FAULT == "latency_p99" and random.random() < 0.02:
        time.sleep(1.0)
    if FAULT == "leak":
        _leak.append(bytearray(100 * 1024))
    MEM.labels(VERSION).set(len(_leak) * 100 * 1024)
    LAT.labels(VERSION).observe(time.time() - start)
    REQS.labels(VERSION, str(status)).inc()
    return (VERSION + "\n", status)

@app.route("/healthz")
def healthz():
    return "ok\n"

@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)
