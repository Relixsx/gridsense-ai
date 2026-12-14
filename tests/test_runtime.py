import csv, io, json, math, unittest
from pathlib import Path
import passenger_wsgi as app


def request(path="/api/v1/forecast", body=None, method="POST", kind="application/json"):
    raw = body if isinstance(body, bytes) else json.dumps(body).encode()
    meta = []
    response = b"".join(
        app.application(
            dict(
                PATH_INFO=path,
                CONTENT_LENGTH=str(len(raw)),
                CONTENT_TYPE=kind,
                REQUEST_METHOD=method,
                **{"wsgi.input": io.BytesIO(raw)}
            ),
            lambda code, h: meta.extend([code, dict(h)]),
        )
    )
    return int(meta[0][:3]), meta[1], response


class Runtime(unittest.TestCase):
    def setUp(self):
        app.CALLS.clear()
        self.body = {"hour": 9, "history": [[20, 5, 34]] * 7}

    def test_health(self):
        self.assertEqual(
            json.loads(request("/health", method="GET")[2])["status"], "ready"
        )

    def test_assets(self):
        for path in [
            "/",
            "/app.js",
            "/engine.js",
            "/style.css",
            "/model.json",
            "/results.json",
            "/followup.json",
            "/readings.json",
            "/transformer.svg",
        ]:
            code, h, data = request(path, method="GET")
            self.assertEqual(code, 200)
            self.assertIn("Content-Security-Policy", h)
            self.assertTrue(data)

    def test_api(self):
        answer = json.loads(request(body=self.body)[2])
        self.assertFalse(answer["abstain"])
        self.assertAlmostEqual(
            20 + sum(answer["change_terms_c"].values()), answer["forecast_c"]
        )

    def test_paths(self):
        for path in ["/../data/sensor.csv", "/train.py", "/.env", "/passenger_wsgi.py"]:
            self.assertEqual(request(path, method="GET")[0], 404)

    def test_bad_input(self):
        for b in [
            None,
            {},
            b"{",
            dict(self.body, hour=24),
            dict(self.body, model="other"),
            dict(self.body, history=[[True, 1, 1]] * 7),
            dict(self.body, history=[[math.nan, 1, 2]] * 7),
            dict(self.body, history=[[2, 3]] * 7),
            dict(self.body, hour=2.0),
            dict(self.body, other=1),
        ]:
            self.assertEqual(request(body=b)[0], 400)

    def test_abstain(self):
        for value in [None, -300, 345]:
            self.assertTrue(
                json.loads(
                    request(body=dict(self.body, history=[[value, 0, 25]] * 7))[2]
                )["abstain"]
            )

    def test_constraints(self):
        self.assertEqual(request(body=b" " * 2049)[0], 413)
        self.assertEqual(request(method="GET")[0], 405)
        self.assertEqual(request(kind="text/plain")[0], 415)

    def test_rate_limit(self):
        for _ in range(180):
            request(body=self.body)
        self.assertEqual(request(body=self.body)[0], 429)

    def test_all_exported_cases(self):
        readings = json.loads(Path("dist/readings.json").read_text())
        lookup = {r[0]: i for i, r in enumerate(readings)}
        with open("docs/forecasts.csv") as stream:
            forecasts = list(csv.DictReader(stream))
        self.assertEqual(len(forecasts), 1392)
        for r in forecasts:
            stamp = r["origin"].replace(" ", "T")[:13]
            i = lookup[stamp]
            for name in [*app.PACK["models"], "Heat balance"]:
                result = app.predict(
                    dict(
                        model=name,
                        history=[v[1:] for v in readings[i - 6 : i + 1]],
                        hour=int(stamp[-2:]),
                    )
                )
                self.assertAlmostEqual(result["forecast_c"], float(r[name]), places=10)
                self.assertAlmostEqual(
                    result["oil_c"] + sum(result["change_terms_c"].values()),
                    result["forecast_c"],
                )
