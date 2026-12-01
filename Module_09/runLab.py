import json
import time
import uuid
from urllib import error, request


def call(method, url, body=None, traceId=None):
    headers = {"Content-Type": "application/json"}
    if traceId:
        headers["X-Trace-Id"] = traceId
    data = json.dumps(body).encode() if body is not None else None
    req = request.Request(url, data=data, headers=headers, method=method)
    try:
        with request.urlopen(req, timeout=5.0) as r:
            return r.status, json.loads(r.read().decode())
    except error.HTTPError as e:
        raw = e.read().decode()
        return e.code, json.loads(raw) if raw else {}
    except Exception as e:
        return None, {"err": str(e)}


def prettyPrint(val, prefix=None):
    if prefix:
        print(prefix)
    if isinstance(val, tuple) and len(val) == 2:
        code, obj = val
        print(f"(\n{code},\n{json.dumps(obj, indent=4)}\n)")
    else:
        print(json.dumps(val, indent=4))


def main():
    print("\n\nExample of a successful request.")
    prettyPrint(call("POST", "http://127.0.0.1:8080/checkout", {}, str(uuid.uuid4())))
    prettyPrint(call("GET", "http://127.0.0.1:8080/metrics")[1], "checkout:")
    prettyPrint(call("GET", "http://127.0.0.1:8081/metrics")[1], "payment:")

    print("\n\nEvidence of the timeout failure.")
    prettyPrint(call("POST", "http://127.0.0.1:8081/admin/delay", {"delaySec": 2.0}), "set delay:")
    prettyPrint(call("POST", "http://127.0.0.1:8080/checkout", {}, str(uuid.uuid4())))
    prettyPrint(call("GET", "http://127.0.0.1:8080/metrics")[1], "checkout:")
    time.sleep(2.1)
    prettyPrint(call("GET", "http://127.0.0.1:8081/metrics")[1], "payment:")

    print("\n\nEvidence that the system recovers after the delay is removed.")
    prettyPrint(call("POST", "http://127.0.0.1:8081/admin/delay", {"delaySec": 0.0}), "clear delay:")
    prettyPrint(call("POST", "http://127.0.0.1:8080/checkout", {}, str(uuid.uuid4())))
    prettyPrint(call("GET", "http://127.0.0.1:8080/metrics")[1], "checkout:")
    prettyPrint(call("GET", "http://127.0.0.1:8081/metrics")[1], "payment:")


main()