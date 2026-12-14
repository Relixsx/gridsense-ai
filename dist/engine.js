"use strict";
function forecast(pack, radius, x, hour, key) {
  const [lo, hi] = pack.bounds;
  if (
    !Number.isInteger(hour) ||
    hour < 0 ||
    hour > 23 ||
    x.length !== 7 ||
    x.some(
      (r) =>
        r.length !== 3 ||
        r.some((v, j) => !Number.isFinite(v) || v < lo[j] || v > hi[j]),
    )
  )
    return null;
  const [o, a, i] = x[6],
    terms = {};
  let q = radius;
  if (key === "Heat balance") {
    const [c, k, h] = pack.heat;
    Object.assign(terms, {
      Constant: c,
      "Heat exchange": k * (a - o),
      "Current squared": h * i * i,
    });
  } else {
    const w = x.map((_, j) => Math.exp((j - 6) / 3)),
      angle = (hour * Math.PI) / 12;
    const mean = (fn) =>
      x.reduce((s, r, j) => s + w[j] * fn(r), 0) / w.reduce((s, b) => s + b, 0);
    const f = [
      o,
      a,
      i,
      ...x[6].map((v, j) => v - x[0][j]),
      Math.sin(angle),
      Math.cos(angle),
      i * i,
      mean((r) => r[2] ** 2),
      mean((r) => r[0] - r[1]),
    ];
    const m = pack.models[key];
    q = m.radius;
    terms.Constant = m.bias;
    m.coef.forEach(
      (c, j) => (terms[pack.names[j]] = (c * (f[j] - m.mean[j])) / m.scale[j]),
    );
  }
  return { terms, q, y: o + Object.values(terms).reduce((a, b) => a + b, 0) };
}
function thermal(load, ambient, cooling) {
  // Idealised step at t=0 from reference equilibrium. Time in hours.
  const asymptote = ambient + (6 + 24 * load ** 2) / cooling;
  return Array.from(
    { length: 25 },
    (_, h) => asymptote + (50 - asymptote) * Math.exp((-h * cooling) / 4),
  );
}
if (typeof module !== "undefined") module.exports = { forecast, thermal };
