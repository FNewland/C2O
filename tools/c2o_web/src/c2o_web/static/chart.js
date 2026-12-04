/* c2o-web charts: accessible SVG line charts for the per-tool views. MIT (tools/LICENSE).
   Every series has its own line pattern and a direct label at its end, so no
   series is told apart by colour alone; shaded spans are hatched and named in
   the legend; every chart has a text description and a data table. */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const DASH = ["", "8 4", "2 4", "10 4 2 4", "1 3", "14 4", "5 3 1 3", "16 3 4 3"];
  let uid = 0;

  function el(name, attrs, parent) {
    const n = document.createElementNS(NS, name);
    for (const k in attrs || {}) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function h(tag, attrs, text) {
    const n = document.createElement(tag);
    for (const k in attrs || {}) n.setAttribute(k, attrs[k]);
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function fmt(v) {
    if (v === null || v === undefined || !isFinite(v)) return "–";
    const a = Math.abs(v);
    if (a !== 0 && (a < 1e-3 || a >= 1e5)) return v.toExponential(2);
    return String(Math.round(v * 1000) / 1000);
  }
  function scale(kind, d0, d1, r0, r1) {
    if (kind === "log") {
      const l0 = Math.log10(d0), l1 = Math.log10(d1);
      return (v) => r0 + (Math.log10(v) - l0) / (l1 - l0 || 1) * (r1 - r0);
    }
    return (v) => r0 + (v - d0) / (d1 - d0 || 1) * (r1 - r0);
  }
  function ticks(kind, d0, d1) {
    if (kind === "log") {
      const out = [];
      for (let e = Math.floor(Math.log10(d0)); e <= Math.ceil(Math.log10(d1)); e++) {
        const v = Math.pow(10, e);
        if (v >= d0 * 0.999 && v <= d1 * 1.001) out.push(v);
      }
      return out.length ? out : [d0, d1];
    }
    const span = d1 - d0 || 1, raw = span / 6, mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => span / s <= 7) || raw;
    const out = [];
    for (let v = Math.ceil(d0 / step) * step; v <= d1 + step * 1e-9; v += step) out.push(+v.toPrecision(12));
    return out;
  }
  function domain(vals, kind, pad) {
    let v = vals.filter((x) => x !== null && isFinite(x) && (kind !== "log" || x > 0));
    if (!v.length) return [kind === "log" ? 1 : 0, kind === "log" ? 10 : 1];
    let lo = Math.min.apply(null, v), hi = Math.max.apply(null, v);
    if (kind === "log") return [lo, hi === lo ? lo * 10 : hi];
    if (hi === lo) { lo -= 1; hi += 1; }
    const p = pad ? (hi - lo) * 0.05 : 0;
    return [lo - p, hi + p];
  }

  function draw(parent, chart, T) {
    const id = "c2ochart" + (++uid);
    const W = 760, H = 380, m = { l: 70, r: 150, t: 16, b: 52 };
    const fig = h("figure", { class: "chart" });
    const title = T(chart.title);
    fig.appendChild(h("figcaption", { id: id + "-cap" }, title));
    const xs = [], ys = [];
    chart.series.forEach((s) => { xs.push.apply(xs, s.x); ys.push.apply(ys, s.y); });
    (chart.hlines || []).forEach((l) => ys.push(l.y));
    const xk = chart.x.scale || "linear", yk = chart.y.scale || "linear";
    const [x0, x1] = domain(xs, xk, false), [y0, y1] = domain(ys, yk, true);
    const X = scale(xk, x0, x1, m.l, W - m.r), Y = scale(yk, y0, y1, H - m.b, m.t);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": id + "-t " + id + "-d" });
    el("title", { id: id + "-t" }, svg).textContent = title;
    const names = chart.series.map((s) => s.name).join(", ");
    el("desc", { id: id + "-d" }, svg).textContent = T("chart.desc", {
      n: chart.series.length, names: names, x: T(chart.x.label), x0: fmt(x0), x1: fmt(x1),
      y: T(chart.y.label), y0: fmt(y0), y1: fmt(y1) });
    const defs = el("defs", {}, svg);
    const pat = el("pattern", { id: id + "-hatch", width: 8, height: 8, patternUnits: "userSpaceOnUse",
      patternTransform: "rotate(45)" }, defs);
    el("rect", { width: 8, height: 8, class: "hatch-bg" }, pat);
    el("line", { x1: 0, y1: 0, x2: 0, y2: 8, class: "hatch-line", "stroke-width": 1.5 }, pat);
    (chart.bands || []).forEach((b) => {
      el("rect", { x: X(b[0]), y: m.t, width: Math.max(1, X(b[1]) - X(b[0])), height: H - m.b - m.t,
        fill: `url(#${id}-hatch)` }, svg);
    });
    const grid = el("g", { class: "grid", "aria-hidden": "true" }, svg);
    const ax = el("g", { class: "axis", "aria-hidden": "true" }, svg);
    ticks(xk, x0, x1).forEach((v) => {
      el("line", { x1: X(v), x2: X(v), y1: m.t, y2: H - m.b }, grid);
      const tx = el("text", { x: X(v), y: H - m.b + 16, "text-anchor": "middle" }, ax); tx.textContent = fmt(v);
    });
    ticks(yk, y0, y1).forEach((v) => {
      el("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v) }, grid);
      const ty = el("text", { x: m.l - 6, y: Y(v) + 4, "text-anchor": "end" }, ax); ty.textContent = fmt(v);
    });
    el("line", { x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b }, ax);
    el("line", { x1: m.l, x2: m.l, y1: m.t, y2: H - m.b }, ax);
    const xl = el("text", { x: (m.l + W - m.r) / 2, y: H - 10, "text-anchor": "middle" }, ax); xl.textContent = T(chart.x.label);
    const yl = el("text", { x: 14, y: (m.t + H - m.b) / 2, "text-anchor": "middle",
      transform: `rotate(-90 14 ${(m.t + H - m.b) / 2})` }, ax); yl.textContent = T(chart.y.label);
    const ends = [];
    chart.series.forEach((s, i) => {
      const pts = [];
      for (let k = 0; k < s.x.length; k++) {
        const xv = s.x[k], yv = s.y[k];
        if (xv === null || yv === null || !isFinite(xv) || !isFinite(yv)) continue;
        if ((xk === "log" && xv <= 0) || (yk === "log" && yv <= 0)) continue;
        pts.push(X(xv).toFixed(1) + "," + Y(yv).toFixed(1));
      }
      if (!pts.length) return;
      el("polyline", { class: `series s${(i % 8) + 1}`, points: pts.join(" "),
        "stroke-dasharray": DASH[i % DASH.length], "stroke-width": i === 0 ? 2.5 : 2 }, svg);
      const last = pts[pts.length - 1].split(",");
      ends.push({ y: +last[1], x: +last[0], name: s.name, i: i });
    });
    (chart.hlines || []).forEach((l) => {
      el("line", { class: "hline", x1: m.l, x2: W - m.r, y1: Y(l.y), y2: Y(l.y) }, svg);
      ends.push({ y: Y(l.y), x: W - m.r, name: l.name + " " + fmt(l.y), i: -1 });
    });
    ends.sort((a, b) => a.y - b.y);
    for (let k = 1; k < ends.length; k++) if (ends[k].y - ends[k - 1].y < 13) ends[k].y = ends[k - 1].y + 13;
    ends.forEach((e) => {
      const t = el("text", { x: W - m.r + 6, y: e.y + 4 }, svg);
      t.textContent = e.name.length > 22 ? e.name.slice(0, 21) + "…" : e.name;
      if (e.i >= 0) t.setAttribute("class", `t${(e.i % 8) + 1}`);
    });
    fig.appendChild(svg);
    // legend: pattern + name (the same patterns as the lines)
    const ul = h("ul", { class: "legend", "aria-label": T("chart.legend") });
    chart.series.forEach((s, i) => {
      const li = h("li");
      const sw = el("svg", { viewBox: "0 0 40 10", "aria-hidden": "true" });
      el("line", { x1: 0, x2: 40, y1: 5, y2: 5, class: `s${(i % 8) + 1}`, "stroke-width": 2.5,
        "stroke-dasharray": DASH[i % DASH.length] }, sw);
      li.appendChild(sw); li.appendChild(document.createTextNode(s.name)); ul.appendChild(li);
    });
    if ((chart.bands || []).length) {
      const li = h("li");
      const sw = el("svg", { viewBox: "0 0 40 10", "aria-hidden": "true" });
      el("rect", { width: 40, height: 10, fill: `url(#${id}-hatch)` }, sw);
      li.appendChild(sw);
      li.appendChild(document.createTextNode(T(chart.bands_label || "chart.band") + " " +
        T("chart.bands_list", { list: chart.bands.map((b) => fmt(b[0]) + "–" + fmt(b[1])).join(", ") })));
      ul.appendChild(li);
    }
    fig.appendChild(ul);
    fig.appendChild(dataTable(chart, T));
    parent.appendChild(fig);
    return fig;
  }

  function dataTable(chart, T) {
    const det = h("details");
    det.appendChild(h("summary", {}, T("chart.data_table")));
    const sameX = chart.series.every((s) => s.x.length === chart.series[0].x.length &&
      s.x.every((v, k) => v === chart.series[0].x[k]));
    const groups = sameX ? [chart.series] : chart.series.map((s) => [s]);
    groups.forEach((g) => {
      const wrap = h("div", { class: "table-wrap", role: "region", tabindex: "0" });
      const tbl = h("table");
      tbl.appendChild(h("caption", {}, sameX ? T(chart.title) : g[0].name));
      const thead = h("thead"), tr = h("tr");
      tr.appendChild(h("th", { scope: "col" }, T(chart.x.label)));
      g.forEach((s) => tr.appendChild(h("th", { scope: "col" }, sameX ? s.name : T(chart.y.label))));
      thead.appendChild(tr); tbl.appendChild(thead);
      const tb = h("tbody");
      const n = g[0].x.length, step = Math.max(1, Math.ceil(n / 120));
      for (let k = 0; k < n; k += step) {
        const r = h("tr");
        r.appendChild(h("td", { class: "num" }, fmt(g[0].x[k])));
        g.forEach((s) => r.appendChild(h("td", { class: "num" }, fmt(s.y[k]))));
        tb.appendChild(r);
      }
      tbl.appendChild(tb); wrap.appendChild(tbl); det.appendChild(wrap);
      if (step > 1) det.appendChild(h("p", { class: "note" }, T("chart.sampled", { step: step, n: n })));
    });
    return det;
  }

  window.C2OChart = { draw: draw };
})();
