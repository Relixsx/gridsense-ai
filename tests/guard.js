const fn = require("../dist/check.js"),
  m = require("../dist/guard.json"),
  data = require("../dist/audit.json"),
  assert = require("node:assert");
for (const r of m.rows) {
  const [a, b, n, h] = fn(m, data, r.bias, false);
  assert(
    Math.abs(a - r.heat) < 1e-10 &&
      Math.abs(b - r.guard) < 1e-10 &&
      n === r.flags &&
      Math.abs(h - r.coverage) < 1e-10,
  );
}
const common = fn(m, data, 2, true);
assert(common[2] === 39 && Math.abs(common[1] - 1.563932989) < 1e-8);
console.log("Six sensor experiments match Python.");
