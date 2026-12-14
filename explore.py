"""Exploratory follow-up. Do not use to revise the held-out model choice."""

from train import *

d = load()
history = {}
for month in range(5, 10):
    pack = fit(*windows(d, range(1, month)))
    x, y, t = windows(d, [month])
    history[str(month)] = {
        n: stats(p - y)["mae"] for n, p in predict(pack, x, t).items()
    }
pack = fit(*windows(d, range(1, 9)))
x, y, t = windows(d, [10])
radius = float(
    np.sort(abs(predict(pack, x, t)["Heat balance"] - y))[
        math.ceil(0.90 * (len(y) + 1)) - 1
    ]
)
x, y, t = windows(d, [11, 12])
p = predict(pack, x, t)
e = abs(p["Heat balance"] - y)
diff = abs(p["Persistence"] - y)
follow = dict(
    history=history,
    heat_radius=radius,
    heat_coverage=float((e <= radius).mean()),
    heat_vs_persistence=interval(e, diff, t),
    worst={
        n: float(v[abs(p["Trend ridge"] - y).argmax()])
        for n, v in dict(actual=y, **p).items()
    },
)
save("followup.json", follow)
print(json.dumps(follow, indent=2))
