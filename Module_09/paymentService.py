import json
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

delaySec = 0.0
stats = {"ok": 0, "err": 0, "latMs": []}


def log(traceId, msg, **kw):
    print(json.dumps({"ts": round(time.time(), 3), "svc": "payment", "traceId": traceId, "msg": msg, **kw}), flush=True)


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
            avg = round(sum(stats["latMs"]) / len(stats["latMs"]), 1) if stats["latMs"] else 0.0
            self.sendJson(200, {"delaySec": delaySec, "ok": stats["ok"], "err": stats["err"], "avgMs": avg})
        else:
            self.sendJson(404, {})

    def do_POST(self):
        global delaySec
        n = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(n) or b"{}")

        if self.path == "/admin/delay":
            delaySec = max(0.0, float(body.get("delaySec", 0.0)))
            log("-", "delay updated", delaySec=delaySec)
            self.sendJson(200, {"delaySec": delaySec})
            return

        if self.path == "/pay":
            traceId = self.headers.get("X-Trace-Id") or str(uuid.uuid4())
            t0 = time.perf_counter()
            log(traceId, "pay start", delaySec=delaySec)
            if delaySec > 0:
                time.sleep(delaySec)
            ms = round((time.perf_counter() - t0) * 1000, 1)
            stats["ok"] += 1
            stats["latMs"].append(ms)
            log(traceId, "pay done", ms=ms)
            self.sendJson(200, {"traceId": traceId, "ms": ms})
            return

        self.sendJson(404, {})

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("127.0.0.1", 8081), Handler).serve_forever()