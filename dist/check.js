// Top and bottom offsets are constant over the input history, so endpoint changes cancel.
function evaluateGuard(m, data, offset, shared) {
  let count = 0,
    raw = 0,
    corrected = 0,
    hits = 0;
  const gain = 1 - m.heat[1];
  for (const [oil, estimate, baseline, target] of data) {
    const proxy =
      estimate + (shared ? offset * (1 + m.coef[0] / m.scale[0]) : 0);
    const flag = Math.abs(oil + offset - proxy) > m.gate;
    const original = baseline + gain * offset;
    const revised = flag ? baseline + gain * (proxy - oil) : original;
    count += Number(flag);
    raw += Math.abs(original - target);
    corrected += Math.abs(revised - target);
    hits += Number(Math.abs(revised - target) <= m.radius);
  }
  return [
    raw / data.length,
    corrected / data.length,
    count,
    hits / data.length,
  ];
}
if (typeof module !== "undefined") module.exports = evaluateGuard;
else
  Promise.all(
    ["guard", "audit"].map((n) => fetch(n + ".json").then((r) => r.json())),
  )
    .then(([m, data]) => {
      const slider = document.querySelector("#offset"),
        both = document.querySelector("#both");
      function refresh() {
        const offset = Number(slider.value);
        const [a, b, n, h] = evaluateGuard(m, data, offset, both.checked);
        document.querySelector("#amount").textContent =
          offset.toFixed(1) + " °C";
        document.querySelector("#guardResults").textContent =
          "Mean absolute error across " +
          data.length.toLocaleString("en-US") +
          " forecasts was " +
          a.toFixed(3) +
          " °C with heat balance alone and " +
          b.toFixed(3) +
          " °C with the cross-check. It flagged " +
          n +
          " readings. The revised interval covered " +
          (100 * h).toFixed(1) +
          "% of outcomes.";
      }
      slider.oninput = both.onchange = refresh;
      refresh();
    })
    .catch(
      () =>
        (document.querySelector("#guardResults").textContent =
          "Could not load the sensor study. Reload to retry."),
    );
