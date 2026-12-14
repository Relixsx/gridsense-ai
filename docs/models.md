# Model cards • gs-1

**Use.** Short-horizon retrospective experiments on one instrumented unit. All forecasts target top-oil °C at t+6. Inference receives seven consecutive hourly triples [top oil °C, ambient °C, current A] through t and recorded hour 0–23. Caller must verify order, spacing, units and sensor identity. The online gate requires all channels for comparability, including for models that use fewer of the values. It withholds on missing or out-of-range input. Crossing a marginal range is sufficient for abstention. Being within range is insufficient to ensure joint support.

| Method | Features and fitted quantities | Held-out MAE / RMSE °C | Availability |
|---|---|---|---|
| Persistence | Latest oil, no parameters | 0.722 / 1.037 | Benchmark |
| Heat balance | 3 fitted terms for constant heating, exchange, I² | 0.527 / 0.759 | UI and API, interval added in follow-up |
| Raw ridge | 3 channels and intercept | 0.555 / 0.792 | UI and API |
| Trend ridge | 8 features and intercept | 0.707 / 0.893 | Selected UI and API default |
| Thermal ridge | 11 features and intercept | 0.689 / 0.873 | UI and API |
| Random forest | 80 trees, all 11 features, squared-error criterion, depth ≤9, minimum leaf 12, bootstrap, seed 1412 | 0.614 / 0.833 | Benchmark, numeric trees in forest.json |

Ridge penalty 10, unpenalized intercept. Train on the oil change. Standardize using training mean and population scale. Add predicted change to the latest oil. The feature prefixes match dist/model.json, including two time-of-day terms, a 6-hour endpoint change for each channel, I², weighted I² and weighted rise. Weights are exp(−lag/3) normalized over lags zero to six. The learned coefficients can have nonphysical signs. A sum of contributions explains model arithmetic only.

Use dist/model.json, dist/followup.json and dist/engine.js for portable inference. Training-only forest export holds [left, right, feature, threshold, value] arrays per tree. Compare float32 features, walk left for ≤ and average leaf changes. tests/test_science.py contains a reference walker. For future edge comparisons freeze the original examples, float reference results, feature order, scaling and interval ranks. Benchmark storage, peak memory, latency distribution, energy per forecast and accuracy separately on each target device. The included CPU timing omits file loading, JSON and network overhead. No device energy, GPU or Mac speed claim.

October order statistic 660 of 732 sets interval half-width. Test coverage for raw, trend and thermal ridge is 93.61%, 85.56% and 87.50%. Widths differ. The fixed interval is an empirical prediction band, with no independent-time guarantee. Full metrics and paired calendar-block sensitivity are in dist/results.json. Exclude use for operations, certification, high-load extrapolation, control, protection or attributing physical fault mechanisms. Recalibrate only against new development data and reserve another time block before making new claims.
