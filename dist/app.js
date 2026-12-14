"use strict";
const $ = (id) => document.getElementById(id),
  fmt = (v, n = 2) => Number(v).toFixed(n),
  pct = (v) => fmt(v * 100, 1) + "%";
const metric = (label, v) =>
  "<div><small>" +
  label +
  "</small><b>" +
  (v == null ? "—" : fmt(v) + "<span> °C</span>") +
  "</b></div>";
const stamp = (r) =>
  r[0].slice(8, 10) +
  (r[0].slice(5, 7) === "11" ? " Nov " : " Dec ") +
  r[0].slice(11) +
  ":00";
const table = (id, head, rows) =>
  ($(id).innerHTML =
    '<div class="scroller"><table><thead><tr>' +
    head.map((x) => "<th>" + x + "</th>").join("") +
    "</tr></thead><tbody>" +
    rows
      .map(
        (r) =>
          "<tr>" +
          r
            .map(
              (x) =>
                "<td" +
                (Array.isArray(x) ? ' class="best"' : "") +
                ">" +
                x +
                "</td>",
            )
            .join("") +
          "</tr>",
      )
      .join("") +
    "</tbody></table></div>");
let modelPack,
  extra,
  results,
  rows,
  cases = [],
  span = 48,
  timer,
  current;
function chart(id, points) {
  const el = $(id),
    w = el.clientWidth || 650,
    h = 221,
    l = 36,
    r = w - 20,
    b = h - 28,
    top = 14;
  const values = points.flatMap((p) =>
    p.f ? [p.v, p.f.y - p.f.q, p.f.y + p.f.q] : [p.v],
  );
  const lo = Math.floor(Math.min(...values)),
    hi = Math.max(lo + 1, Math.ceil(Math.max(...values)));
  const X = (i) => l + ((r - l) * i) / Math.max(1, points.length - 1),
    Y = (v) => b - ((v - lo) * (b - top)) / (hi - lo);
  let svg =
    '<svg role="img" aria-label="' +
    (id === "chart"
      ? "Rolling top-oil forecasts against observations"
      : "Simulated oil temperature") +
    '" viewBox="0 0 ' +
    w +
    " " +
    h +
    '">';
  const label = (x, y, v, anchor = "middle") =>
    '<text font-family="Arial" font-size="12" text-anchor="' +
    anchor +
    '" x="' +
    x +
    '" y="' +
    y +
    '" fill="#425675">' +
    v +
    "</text>";
  for (let j = 0; j < 5; j++) {
    const v = lo + ((hi - lo) * j) / 4;
    svg +=
      '<path stroke="#d9e4e8" stroke-dasharray="4 4" d="M' +
      l +
      " " +
      Y(v) +
      "H" +
      r +
      '"/>' +
      label(l - 8, Y(v) + 4, fmt(v, 1), "end");
  }
  const n = Math.min(points.length - 1, w < 500 ? 3 : 6);
  for (let j = 0; j <= n; j++) {
    const i = n ? Math.round((j * (points.length - 1)) / n) : 0;
    svg += label(X(i), h - 4, points[i].tick);
  }
  const coords = (fn, ps) => ps.map((i) => X(i) + "," + Y(fn(points[i])));
  const indexes = points.map((_, i) => i);
  const parts = [[]];
  points.forEach((p, i) => (p.f ? parts.at(-1).push(i) : parts.push([])));
  for (const ps of parts.filter((a) => a.length)) {
    svg +=
      '<polygon fill="#d5e5ff" fill-opacity=".85" points="' +
      coords((p) => p.f.y + p.f.q, ps)
        .concat(coords((p) => p.f.y - p.f.q, ps).reverse())
        .join(" ") +
      '"/>';
  }
  svg +=
    '<polyline fill="none" stroke="#0c1836" stroke-width="2.6" stroke-linejoin="round" points="' +
    coords((p) => p.v, indexes).join(" ") +
    '"/>';
  for (const ps of parts.filter((a) => a.length)) {
    svg +=
      '<polyline fill="none" stroke="#df4915" stroke-width="2.6" stroke-dasharray="6 4" stroke-linejoin="round" points="' +
      coords((p) => p.f.y, ps).join(" ") +
      '"/>';
  }
  const last = points.at(-1);
  for (const [v, color] of [
    [last.v, "#0c1836"],
    [last.f?.y, "#df4915"],
  ]) {
    if (v !== undefined)
      svg +=
        '<circle cx="' +
        X(points.length - 1) +
        '" cy="' +
        Y(v) +
        '" r="4.8" fill="' +
        color +
        '" stroke="white" stroke-width="1.5"/>';
  }
  el.innerHTML = svg + '</svg><div hidden class="tooltip"></div>';
  const tip = el.lastChild;
  el.onpointermove = (e) => {
    const pos = Math.max(
      l,
      Math.min(r, e.clientX - el.getBoundingClientRect().left),
    );
    const p = points[Math.round(((pos - l) / (r - l)) * (points.length - 1))];
    tip.hidden = false;
    tip.innerHTML =
      p.time +
      " · " +
      fmt(p.v) +
      " °C" +
      (p.f ? "<br>Forecast " + fmt(p.f.y) + " °C" : "");
    tip.style.left =
      Math.max(0, Math.min(pos - 65, w - tip.offsetWidth)) + "px";
  };
  el.onpointerleave = () => (tip.hidden = true);
}
function evaluate(j) {
  const i = cases[j],
    origin = rows[i],
    target = rows[i + 6],
    mode = $("sensor").value;
  const x = rows.slice(i - 6, i + 1).map((r) => r.slice(1));
  x.forEach((r) => {
    if (mode === "2") r[0] += 2;
    if (mode === "scale") r[2] *= 1.2;
  });
  if (mode === "missing") x[6][2] = null;
  const key = $("model").value;
  const f = forecast(
    modelPack,
    extra.heat_radius,
    x,
    +origin[0].slice(11),
    key,
  );
  return {
    i,
    origin,
    target,
    history: x,
    f,
    v: target[1],
    tick: target[0].slice(11) + ":00",
    time: stamp(target),
    mode,
    key,
  };
}
function render() {
  const j = +$("position").value,
    p = evaluate(j),
    { target, origin, f, v, history, key, mode } = p;
  const error = f ? Math.abs(v - f.y) : null;
  current = {
    version: modelPack.version,
    model: key,
    scenario: $("sensor").selectedOptions[0].text,
    origin: origin[0],
    history_oil_air_current: history,
    target: target[0],
    measured_c: v,
    forecast: f,
    abstain: !f,
  };
  $("when").textContent = stamp(target) + " · 2024";
  $("metrics").innerHTML =
    metric("Forecast", f?.y) +
    metric("Measured", v) +
    metric("Absolute error", error);
  const ps = [p];
  for (
    let k = j - 1;
    k >= 0 && ps.length <= span && cases[k] + 1 === cases[k + 1];
    k--
  )
    ps.unshift(evaluate(k));
  chart("chart", ps);
  $("origin").textContent =
    (mode === "0" ? "MEASURED" : "ALTERED INPUT") +
    " · " +
    stamp(origin) +
    " · 6 H EARLIER";
  $("readings").innerHTML = ["Top oil", "Ambient", "Current"]
    .map(
      (label, k) =>
        '<div class="reading">' +
        label +
        "<b>" +
        (history[6][k] == null
          ? "Missing"
          : fmt(history[6][k]) + (k === 2 ? " A" : " °C")) +
        "</b></div>",
    )
    .join("");
  $("next").disabled = mode === "missing";
  if (!f) {
    $("equation").textContent =
      "Forecast withheld. " +
      (mode === "missing"
        ? "Current is missing."
        : "A reading exceeds the training range.") +
      " The chart retains the measured oil temperatures.";
    $("bars").innerHTML = "";
    $("review").innerHTML =
      '<span class="pill warn">Insufficient input</span><br>Restore original readings to compare forecasts.';
    return;
  }
  $("equation").textContent =
    key +
    " starts at " +
    fmt(history[6][0]) +
    " °C and predicts a change of " +
    fmt(f.y - history[6][0]) +
    " °C.";
  const terms = Object.entries(f.terms).sort(
    (a, b) => Math.abs(b[1]) - Math.abs(a[1]),
  );
  const scale = 50 / Math.max(0.001, Math.abs(terms[0][1]));
  $("bars").innerHTML = terms
    .map(
      ([name, v]) =>
        '<div class="term"><span>' +
        name +
        '</span><div><i style="width:' +
        Math.abs(v) * scale +
        "%;left:" +
        (50 + Math.min(v, 0) * scale) +
        "%;background:" +
        (v < 0 ? "#647d91" : "#ff6836") +
        '"></i></div>' +
        (v > 0 ? "+" : "") +
        fmt(v, 3) +
        " °C</div>",
    )
    .join("");
  const miss = error > f.q;
  $("review").innerHTML =
    '<span class="pill ' +
    (miss ? "warn" : "") +
    '">' +
    (miss ? "Outside interval" : "Inside interval") +
    "</span><br>" +
    stamp(target) +
    " measured " +
    fmt(v) +
    " °C. The interval was " +
    fmt(f.y - f.q) +
    " to " +
    fmt(f.y + f.q) +
    " °C." +
    (mode === "0" ? "" : " Artificial sensor change applied to inputs only.");
}
function stop() {
  clearInterval(timer);
  timer = null;
  $("play").textContent = "▶";
  $("play").setAttribute("aria-label", "Play replay");
}
function jump(i) {
  $("position").value = i;
  render();
}
function lab() {
  const load = $("k").value / 100,
    a = +$("a").value,
    c = $("c").value / 100,
    vs = thermal(load, a, c);
  $("kOut").textContent = pct(load);
  $("aOut").textContent = a + " °C";
  $("cOut").textContent = pct(c);
  $("simMetrics").innerHTML =
    metric("Start", vs[0]) +
    metric("After 6 h", vs[6]) +
    metric("After 24 h", vs[24]);
  chart(
    "simChart",
    vs.map((v, i) => ({ v, time: i + " h", tick: i + " h" })),
  );
}
function compare() {
  const { validation, test, monthly, stress, counts } = results;
  table(
    "comparison",
    ["Model", "Sept °C", "Test °C", "RMSE °C"],
    Object.keys(test).map((n) => [
      n,
      fmt(validation[n].mae, 3),
      fmt(test[n].mae, 3),
      fmt(test[n].rmse, 3),
    ]),
  );
  $("coverage").textContent = pct(test[results.selection].coverage);
  $("coverageNote").textContent =
    "Trend ridge missed " +
    results.flags +
    " of " +
    counts[3].toLocaleString("en-US") +
    " outcomes. The interval radius was ±" +
    fmt(modelPack.models[results.selection].radius) +
    " °C.";
  table(
    "monthly",
    ["Month", "MAE °C", "Coverage"],
    Object.entries(monthly).map(([k, v]) => [
      k === "11" ? "November" : "December",
      fmt(v.mae, 3),
      pct(v.coverage),
    ]),
  );
  table(
    "stress",
    [
      "Input",
      "Accepted",
      "Trend °C",
      "Thermal °C",
      "Heat °C",
      "Trend coverage",
    ],
    Object.entries(stress).map(([k, v]) => [
      k.replace(" C", " °C"),
      v.accepted,
      ...["Trend ridge", "Thermal ridge", "Heat balance"].map((n) =>
        v.accepted ? fmt(v[n], 3) : "—",
      ),
      v.accepted ? pct(v.coverage) : "—",
    ]),
  );
  const hist = Object.values(extra.history);
  table(
    "roll",
    ["Model", "May", "Jun", "Jul", "Aug", "Sep"],
    Object.keys(test).map((n) => [
      n,
      ...hist.map((m) =>
        m[n] === Math.min(...Object.values(m)) ? [fmt(m[n], 3)] : fmt(m[n], 3),
      ),
    ]),
  );
  table(
    "splits",
    ["Window", "Purpose", "Examples"],
    ["Jan–Aug", "Sep", "Oct", "Nov–Dec"].map((v, i) => [
      v,
      ["Fit", "Select", "Calibrate", "Test"][i],
      counts[i],
    ]),
  );
}
function route() {
  stop();
  const id = ["replay", "benchmark", "lab", "research"].includes(
    location.hash.slice(1),
  )
    ? location.hash.slice(1)
    : "replay";
  document.querySelectorAll("section").forEach((s) => (s.hidden = s.id !== id));
  document
    .querySelectorAll("nav a")
    .forEach((a) => a.classList.toggle("active", a.hash === "#" + id));
  if (id === "lab") lab();
  if (id === "replay") render();
  window.scrollTo(0, 0);
}
async function init() {
  [modelPack, extra, results, rows] = await Promise.all(
    ["model", "followup", "results", "readings"].map(async (n) => {
      const r = await fetch(n + ".json");
      if (!r.ok) throw Error(n);
      return r.json();
    }),
  );
  const ms = (i) => Date.parse(rows[i][0] + ":00:00Z");
  for (let i = 6; i < rows.length - 6; i++)
    if (ms(i + 6) - ms(i - 6) === 43200000) cases.push(i);
  if (cases.length !== results.counts[3]) throw Error("incomplete holdout");
  $("position").max = cases.length - 1;
  $("position").value = 200;
  for (const id of ["position", "sensor", "model"])
    $(id).oninput = () => {
      stop();
      render();
    };
  $("play").onclick = () => {
    if (timer) return stop();
    $("play").textContent = "Ⅱ";
    $("play").setAttribute("aria-label", "Pause replay");
    timer = setInterval(
      () => jump((+$("position").value + 1) % cases.length),
      650,
    );
  };
  $("short").onclick = $("long").onclick = (e) => {
    span = e.target.id === "short" ? 24 : 48;
    for (const id of ["short", "long"])
      $(id).classList.toggle("active", e.target.id === id);
    render();
  };
  $("next").onclick = () => {
    stop();
    for (let k = 1; k <= cases.length; k++) {
      const j = (+$("position").value + k) % cases.length,
        p = evaluate(j);
      if (p.f && Math.abs(p.v - p.f.y) > p.f.q) return jump(j);
    }
  };
  $("miss").onclick = () => {
    stop();
    $("sensor").value = "0";
    $("model").value = results.selection;
    jump(
      cases.findIndex(
        (i) => rows[i][0] === results.worst.replace(" ", "T").slice(0, 13),
      ),
    );
  };
  $("export").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([JSON.stringify(current, null, 2)], {
        type: "application/json",
      }),
    );
    a.download = "gridsense-case.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  for (const id of ["k", "a", "c"]) $(id).oninput = lab;
  $("reset").onclick = () => {
    ["k", "a", "c"].forEach((id, i) => ($(id).value = [105, 25, 100][i]));
    lab();
  };
  compare();
  window.onhashchange = route;
  window.onresize = () => {
    if (!$("lab").hidden) lab();
    if (!$("replay").hidden) render();
  };
  $("loading").hidden = true;
  route();
}
init().catch(() => {
  $("loading").hidden = false;
  $("loading").textContent =
    "Could not load the benchmark. Check your connection and reload.";
});
