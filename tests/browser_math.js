const fs = require("node:fs"),
  assert = require("node:assert/strict");
const { thermal, forecast } = require("../dist/engine.js");
const pack = require("../dist/model.json"),
  q = require("../dist/followup.json").heat_radius,
  rows = require("../dist/readings.json");
const [keys, ...data] = fs
  .readFileSync("docs/forecasts.csv", "utf8")
  .trim()
  .split(/\r?\n/)
  .map((s) => s.split(","));
let count = 0;
for (const line of data) {
  const stamp = line[0].replace(" ", "T").slice(0, 13),
    i = rows.findIndex((r) => r[0] === stamp);
  const x = rows.slice(i - 6, i + 1).map((r) => r.slice(1));
  for (const name of [...Object.keys(pack.models), "Heat balance"]) {
    const p = forecast(pack, q, x, +stamp.slice(-2), name);
    assert(Math.abs(p.y - Number(line[keys.indexOf(name)])) < 1e-10);
    count++;
  }
  x[6][2] = null;
  assert.equal(forecast(pack, q, x, 0, pack.selected), null);
}
assert.equal(count, 5568);
assert(thermal(1, 20, 1).every((v) => v === 50));
assert(thermal(1.2, 20, 1)[6] > 50);
assert(thermal(1, 20, 1.3)[6] < 50);
console.log(
  count +
    " browser-equation comparisons passed at 1e-10 C tolerance. Missing-input and simulated heat tests passed.",
);
