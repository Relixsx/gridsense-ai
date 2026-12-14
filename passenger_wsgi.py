"""GridSense's optional stdlib-only Passenger application."""

import json
import logging
import math
import mimetypes
from pathlib import Path
import threading
import time
from collections import deque

ROOT = Path(__file__).resolve().parent / "dist"
PACK = json.loads((ROOT / "model.json").read_text())
HEAT_RADIUS = json.loads((ROOT / "followup.json").read_text())["heat_radius"]
STATIC = {
    "/" + p.name: p
    for p in ROOT.iterdir()
    if p.is_file() and not p.name.startswith(".")
}
STATIC["/"] = ROOT / "index.html"
LOCK = threading.Lock()
CALLS = deque()
HEADERS = [
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    (
        "Content-Security-Policy",
        "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
    ),
    ("Cache-Control", "no-cache"),
]


def predict(body):
    if type(body) != dict or set(body) - {"history", "hour", "model"}:
        raise ValueError()
    x = body.get("history")
    hour = body.get("hour")
    key = body.get("model", PACK["selected"])
    if type(key) != str or key not in [*PACK["models"], "Heat balance"]:
        raise ValueError()
    if type(hour) != int or not 0 <= hour < 24 or type(x) != list or len(x) != 7:
        raise ValueError()
    low, high = PACK["bounds"]
    for row in x:
        if type(row) != list or len(row) != 3:
            raise ValueError()
        for j, v in enumerate(row):
            if v is None:
                return {"abstain": True, "reason": "missing"}
            if type(v) not in (int, float) or not math.isfinite(v):
                raise ValueError()
            if not low[j] <= v <= high[j]:
                return {"abstain": True, "reason": "range"}
    o, a, i = x[-1]
    if key == "Heat balance":
        c, k, h = PACK["heat"]
        terms = {
            "Constant": c,
            "Heat exchange": k * (a - o),
            "Current squared": h * i * i,
        }
        q = HEAT_RADIUS
    else:
        w = [math.exp((j - 6) / 3) for j in range(7)]
        ang = hour * math.pi / 12
        f = [
            o,
            a,
            i,
            *[v - u for v, u in zip(x[-1], x[0])],
            math.sin(ang),
            math.cos(ang),
            i * i,
            sum(r[2] ** 2 * b for r, b in zip(x, w)) / sum(w),
            sum((r[0] - r[1]) * b for r, b in zip(x, w)) / sum(w),
        ]
        m = PACK["models"][key]
        terms = {"Constant": m["bias"]}
        terms.update(
            {
                name: c * (v - u) / s
                for name, v, u, s, c in zip(
                    PACK["names"], f, m["mean"], m["scale"], m["coef"]
                )
            }
        )
        q = m["radius"]
    y = o + sum(terms.values())
    return dict(
        model=key,
        version=PACK["version"],
        abstain=False,
        oil_c=o,
        horizon_h=6,
        forecast_c=y,
        interval_c=[y - q, y + q],
        change_terms_c=terms,
    )


def application(env, start_response):
    def reply(code, obj, mime="application/json"):
        data = (
            obj if isinstance(obj, bytes) else json.dumps(obj, allow_nan=False).encode()
        )
        start_response(
            code, HEADERS + [("Content-Type", mime), ("Content-Length", str(len(data)))]
        )
        return [b"" if env.get("REQUEST_METHOD") == "HEAD" else data]

    path = env.get("PATH_INFO", "/")
    try:
        method = env.get("REQUEST_METHOD")
        if method in ("GET", "HEAD"):
            if path == "/health":
                return reply("200 OK", dict(version=PACK["version"], status="ready"))
            if path in STATIC:
                p = STATIC[path]
                return reply(
                    "200 OK",
                    p.read_bytes(),
                    mimetypes.guess_type(p.name)[0] or "application/octet-stream",
                )
        if path != "/api/v1/forecast":
            return reply("404 Not Found", {"error": "unknown path"})
        if method != "POST":
            return reply("405 Method Not Allowed", {"error": "POST only"})
        if env.get("CONTENT_TYPE", "").split(";")[0].lower() != "application/json":
            return reply("415 Unsupported Media Type", {"error": "use JSON"})
        length = int(env.get("CONTENT_LENGTH") or 0)
        if not 0 < length <= 2048:
            return reply("413 Payload Too Large", {"error": "require 1 to 2048 bytes"})
        with LOCK:
            now = time.monotonic()
            while CALLS and CALLS[0] < now - 60:
                CALLS.popleft()
            if len(CALLS) >= 180:
                return reply("429 Too Many Requests", {"error": "retry later"})
            CALLS.append(now)
        body = json.loads(env["wsgi.input"].read(length))
        return reply("200 OK", predict(body))
    except (ValueError, TypeError, OverflowError, RecursionError):
        return reply(
            "400 Bad Request",
            {
                "error": "expected hour and seven hourly [oil C, ambient C, current A] rows"
            },
        )
    except Exception:
        logging.exception("GridSense request failed")
        return reply("500 Internal Server Error", {"error": "request failed"})


if __name__ == "__main__":
    from wsgiref.simple_server import make_server

    make_server("127.0.0.1", 8000, application).serve_forever()
