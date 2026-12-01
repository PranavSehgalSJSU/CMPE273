import json
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib import error, request

PAYMENT_URL = "http://127.0.0.1:8081/pay"
TIMEOUT = 1.0
stats = {"ok": 0, "err": 0, "latMs": []}


def log(traceId, msg, **kw):
    print(json.dumps({"ts": round(time.time(), 3), "svc": "checkout", "traceId": traceId, "msg": msg, **kw}), flush=True)


class Handler(BaseHTTPRequestHandler):
    def sendJson(self, code, obj):
        raw = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/metrics":
            total = stats["ok"] + stats["err"]
            errRate = round(stats["err"] / total * 100, 1) if total else 0.0
            avg = round(sum(stats["latMs"]) / len(stats["latMs"]), 1) if stats["latMs"] else 0.0
            self.sendJson(200, {"ok": stats["ok"], "err": stats["err"], "errRatePct": errRate, "avgMs": avg})
        else:
            self.sendJson(404, {})

    def do_POST(self):
        if self.path != "/checkout":
            self.sendJson(404, {})
            return

        traceId = self.headers.get("X-Trace-Id") or str(uuid.uuid4())
        t0 = time.perf_counter()
        log(traceId, "checkout start")

        req = request.Request(PAYMENT_URL, data=b"{}", headers={"X-Trace-Id": traceId}, method="POST")
        try:
            with request.urlopen(req, timeout=TIMEOUT) as r:
                pay = json.loads(r.read().decode())
            ms = round((time.perf_counter() - t0) * 1000, 1)
            stats["ok"] += 1
            stats["latMs"].append(ms)
            log(traceId, "checkout ok", ms=ms)
            self.sendJson(200, {"traceId": traceId, "ms": ms, "payment": pay})
        except (error.URLError, TimeoutError) as e:
            ms = round((time.perf_counter() - t0) * 1000, 1)
            stats["err"] += 1
            stats["latMs"].append(ms)
            log(traceId, "checkout timeout", ms=ms, err=str(e))
            self.sendJson(504, {"traceId": traceId, "ms": ms, "err": str(e)})

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("127.0.0.1", 8080), Handler).serve_forever()