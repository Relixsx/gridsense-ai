"""Reproduce the full benchmark and export portable models. Run from project root."""

import hashlib, json, math, urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import lsq_linear
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

URL = "https://zenodo.org/records/17223516/files/Barug2025_sensordata.csv?download=1"
SHA = "6aa7384867aace7b697b9e17778decbbdbde280db1fd7983faee08c259b19e51"
SEED = 1412
OUT = Path("dist")
NAMES = [
    "Oil",
    "Ambient",
    "Current",
    "Oil change",
    "Air change",
    "Current change",
    "Clock sine",
    "Clock cosine",
    "Current squared",
    "Loss memory",
    "Rise memory",
]


def load():
    f = Path("data/sensor.csv")
    if not f.exists():
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(urllib.request.urlopen(URL, timeout=60).read())
    assert hashlib.sha256(f.read_bytes()).hexdigest() == SHA
    d = pd.read_csv(f, index_col=0, parse_dates=True)
    assert d.index.is_unique and d.index.is_monotonic_increasing
    d = d[["Top oil [degC]", "Ambient [degC]", "Current [A]"]]
    return d.asfreq("h")


def windows(d, months):
    # Partition raw time before constructing any histories or targets.
    d = d[d.index.month.isin(months)]
    a = np.lib.stride_tricks.sliding_window_view(d.to_numpy(), (13, 3))[:, 0]
    ok = np.isfinite(a).all((1, 2))
    return a[ok, :7].copy(), a[ok, 12, 0], d.index[6:-6][ok]


def features(x, t):
    o, a, i = x[:, -1].T
    w = np.exp(np.arange(-6, 1) / 3)
    angle = np.array(t.hour) * np.pi / 12
    return np.column_stack(
        [
            o,
            a,
            i,
            x[:, -1] - x[:, 0],
            np.sin(angle),
            np.cos(angle),
            i * i,
            np.average(x[:, :, 2] ** 2, 1, w),
            np.average(x[:, :, 0] - x[:, :, 1], 1, w),
        ]
    )


def fit(x, y, t):
    X = features(x, t)
    delta = y - X[:, 0]
    models = {}
    for name, k in [("Raw ridge", 3), ("Trend ridge", 8), ("Thermal ridge", 11)]:
        s = StandardScaler().fit(X[:, :k])
        m = Ridge(alpha=10).fit(s.transform(X[:, :k]), delta)
        models[name] = dict(
            mean=s.mean_.tolist(),
            scale=s.scale_.tolist(),
            coef=m.coef_.tolist(),
            bias=float(m.intercept_),
        )
    # Constant forcing first-order approximation with non-negative heat terms.
    z = np.c_[np.ones(len(X)), X[:, 1] - X[:, 0], X[:, 8]]
    heat = lsq_linear(z, delta, bounds=([0, 0, 0], [np.inf, 1, np.inf])).x
    rf = RandomForestRegressor(
        n_estimators=80, max_depth=9, min_samples_leaf=12, random_state=SEED, n_jobs=1
    ).fit(X, delta)
    return models, heat, rf


def predict(pack, x, t):
    models, h, rf = pack
    X = features(x, t)
    o = X[:, 0]
    p = {
        "Persistence": o,
        "Heat balance": o + h[0] + h[1] * (X[:, 1] - o) + h[2] * X[:, 8],
    }
    for name, m in models.items():
        p[name] = (
            o
            + m["bias"]
            + ((X[:, : len(m["mean"])] - m["mean"]) / m["scale"]) @ m["coef"]
        )
    p["Random forest"] = o + rf.predict(X)
    return p


def stats(e):
    return dict(
        mae=float(abs(e).mean()),
        rmse=float(np.sqrt((e**2).mean())),
        bias=float(e.mean()),
        p95=float(np.quantile(abs(e), 0.95)),
    )


def interval(a, b, t, days=3):
    # Resample paired calendar bins. Absent hours carry no weight.
    g = pd.Series(a - b, index=t).groupby(t.normalize()).agg(["sum", "count"])
    blocks = g.groupby((g.index - g.index[0]).days // days).sum().values
    rng = np.random.default_rng(SEED)
    s = blocks[rng.integers(len(blocks), size=(5000, len(blocks)))].sum(1)
    return [len(blocks), *np.quantile(s[:, 0] / s[:, 1], [0.025, 0.975]).tolist()]


def save(name, value):
    (OUT / name).write_text(
        json.dumps(value, allow_nan=False, separators=(",", ":")) + "\n"
    )


def main():
    d = load()
    train, val, cal, test = [windows(d, m) for m in (range(1, 9), [9], [10], [11, 12])]
    pack = fit(*train)
    models, h, rf = pack
    vx, vy, vt = val
    valid = {n: stats(p - vy) for n, p in predict(pack, vx, vt).items()}
    # Portable additive family fixed before test. Also publish unrestricted forest comparison.
    key = min(models, key=lambda n: valid[n]["mae"])
    cx, cy, ct = cal
    for n, p in predict(pack, cx, ct).items():
        if n in models:
            models[n]["radius"] = float(
                np.sort(abs(cy - p))[math.ceil(0.90 * (len(cy) + 1)) - 1]
            )
    lo = train[0].min((0, 1))
    hi = train[0].max((0, 1))
    model = dict(
        version="gs-1",
        selected=key,
        names=NAMES,
        models=models,
        bounds=[lo.tolist(), hi.tolist()],
        heat=h.tolist(),
        seed=SEED,
    )
    save("model.json", model)
    x, y, t = test
    preds = predict(pack, x, t)
    scores = {n: stats(p - y) for n, p in preds.items()}
    err = {n: abs(p - y) for n, p in preds.items()}
    for n, m in models.items():
        scores[n]["coverage"] = float((err[n] <= m["radius"]).mean())
    results = dict(
        counts=[len(r[0]) for r in (train, val, cal, test)],
        validation=valid,
        test=scores,
        paired={},
        monthly={},
        stress={},
        selection=key,
    )
    for a, b in [
        (key, "Persistence"),
        ("Thermal ridge", "Trend ridge"),
        (key, "Random forest"),
    ]:
        results["paired"][a + " minus " + b] = [
            float((err[a] - err[b]).mean()),
            *[interval(err[a], err[b], t, j) for j in (1, 3, 7)],
        ]
    for month in [11, 12]:
        ix = t.month == month
        results["monthly"][str(month)] = dict(
            n=int(ix.sum()),
            mae=float(err[key][ix].mean()),
            coverage=float((err[key][ix] <= models[key]["radius"]).mean()),
            persistence=float(err["Persistence"][ix].mean()),
        )
    for scenario in ["clean", "noise", "oil +2 C", "current +20%", "missing current"]:
        z = x.copy()
        if scenario == "noise":
            z += np.random.default_rng(SEED).normal(size=z.shape) * [0.5, 0.5, 1]
        if scenario == "oil +2 C":
            z[:, :, 0] += 2
        if scenario == "current +20%":
            z[:, :, 2] *= 1.2
        if scenario == "missing current":
            z[:, -1, 2] = np.nan
        keep = ((z >= lo) & (z <= hi)).all((1, 2))
        s = dict(accepted=int(keep.sum()))
        if keep.any():
            for n, p in predict(pack, z[keep], t[keep]).items():
                s[n] = stats(p - y[keep])["mae"]
            s["coverage"] = float(
                (
                    abs(predict(pack, z[keep], t[keep])[key] - y[keep])
                    <= models[key]["radius"]
                ).mean()
            )
        results["stress"][scenario] = s
    results["worst"] = str(t[err[key].argmax()])
    results["flags"] = int((err[key] > models[key]["radius"]).sum())
    save("results.json", results)
    print(json.dumps(results, indent=1))
    # Only measured holdout values are replayed. No stored model predictions in the UI.
    rows = d[d.index.month >= 11].dropna()
    save(
        "readings.json",
        [[i.strftime("%Y-%m-%dT%H"), *r.tolist()] for i, r in rows.iterrows()],
    )
    pd.DataFrame(dict(measured=y, **preds), index=t).to_csv(
        "docs/forecasts.csv", index_label="origin"
    )
    # Numeric arrays only, for independent tree traversal without unpickling.
    trees = []
    for tree in rf.estimators_:
        b = tree.tree_
        trees.append(
            [
                a.tolist()
                for a in (
                    b.children_left,
                    b.children_right,
                    b.feature,
                    b.threshold,
                    b.value[:, 0, 0],
                )
            ]
        )
    Path("docs/forest.json").write_text(json.dumps(trees, separators=(",", ":")))


if __name__ == "__main__":
    main()
