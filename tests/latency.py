import timeit, statistics, platform
from passenger_wsgi import predict, ROOT

payload = {"hour": 10, "history": [[20, 8, 33]] * 7}
samples = timeit.repeat(lambda: predict(payload), number=10000, repeat=7)
print(
    platform.python_version(),
    platform.machine(),
    (ROOT / "model.json").stat().st_size,
    "bytes for model.json",
)
print(
    "Median time per stdlib prediction, 7 runs of 10000, microseconds:",
    round(statistics.median(samples) * 100, 2),
)
