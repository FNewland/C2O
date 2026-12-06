/* c2o-web viz: dependency-free SVG charts and diagrams for the engineering tools.
   MIT (tools/LICENSE). Docs: docs/plan_2026-12/TOOLS_GRAPHIC_UI.md.

   C2OViz.render(box, viz, T)            verdict tiles and panels of one run's view spec
   C2OViz.compare(box, mine, ex, T, o)   the same, for a user's run beside the EOSAT-1 example
   C2OViz.panel(box, panel, T)           one panel
   C2OViz.preview(box, tool, doc, T)     input preview for the editor (null when none)

   View spec: {verdicts: [tile], panels: [panel]} (c2o_web/adapters/__init__.py).
   Text fields are a catalogue key, {k, kw} or {raw}. Every text goes in with textContent.
   Every panel: figure + caption + plain sentence + SVG (role="img", title, description)
   + legend (>= 2 series) + tooltip on hover and keyboard focus + a data table twin.
   Panels are drawn at the width of their box (redrawn when it changes), so text stays
   12 px from 375 px phones to desktops. */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const LANG = (document.body && document.body.dataset.lang) || document.documentElement.lang || "en";
  const LOCALE = LANG === "fr" ? "fr-CA" : "en-CA";
  const REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const DASH = { example: "6 4", limit: "6 4" };
  let uid = 0;

  /* ------------------------------------------------------------ helpers */
  function h(tag, attrs, text) {
    const n = document.createElement(tag);
    for (const k in attrs || {}) {
      const v = attrs[k];
      if (v === false || v === undefined || v === null) continue;
      n.setAttribute(k, v === true ? "" : v);
    }
    if (text !== undefined && text !== null) n.textContent = text;
    return n;
  }
  function el(name, attrs, parent) {
    const n = document.createElementNS(NS, name);
    for (const k in attrs || {}) if (attrs[k] !== undefined && attrs[k] !== null) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function svgText(parent, x, y, str, attrs) {
    const t = el("text", Object.assign({ x: x, y: y }, attrs || {}), parent);
    t.textContent = str;
    return t;
  }
  const isNum = (v) => typeof v === "number" && isFinite(v);

  function fmt(v, o) {
    o = o || {};
    if (!isNum(v)) return "–";
    if (v === 0) v = 0;                       // no "-0"
    const a = Math.abs(v);
    if (a !== 0 && (a < 1e-3 || a >= 1e6)) {
      const e = Math.floor(Math.log10(a));
      const m = v / Math.pow(10, e);
      return new Intl.NumberFormat(LOCALE, { maximumFractionDigits: 2 }).format(m) + "×10" + sup(e);
    }
    const digits = o.digits !== undefined ? o.digits : (a >= 100 ? 0 : a >= 10 ? 1 : a >= 1 ? 2 : 3);
    return new Intl.NumberFormat(LOCALE, { maximumFractionDigits: digits, minimumFractionDigits: o.fixed ? digits : 0 }).format(v);
  }
  function sup(e) {
    const m = { "-": "⁻", "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹" };
    return String(e).split("").map((c) => m[c] || c).join("");
  }
  function signed(v, o) { return (isNum(v) && v > 0 ? "+" : "") + fmt(v, o); }

  /* text: key | {k, kw} | {raw} */
  function makeTx(T) {
    return function tx(t) {
      if (t === undefined || t === null) return "";
      if (typeof t === "string") return T(t);
      if (t.raw !== undefined) return String(t.raw);
      if (t.k) {
        const kw = {};
        for (const k in t.kw || {}) {
          const v = t.kw[k];
          kw[k] = isNum(v) ? fmt(v) : (v && typeof v === "object") ? tx(v) : v;
        }
        return T(t.k, kw);
      }
      return String(t);
    };
  }
  function axisLabel(tx, ax) {
    const l = tx(ax.label);
    const u = typeof ax.unit === "string" && ax.unit.indexOf("viz.") === 0 ? tx(ax.unit) : ax.unit;
    return u ? l + " (" + u + ")" : l;
  }

  /* scales and ticks */
  function scale(kind, d0, d1, r0, r1) {
    if (kind === "log") {
      const l0 = Math.log10(d0), l1 = Math.log10(d1);
      const f = (v) => r0 + (Math.log10(v) - l0) / (l1 - l0 || 1) * (r1 - r0);
      f.inv = (p) => Math.pow(10, l0 + (p - r0) / (r1 - r0) * (l1 - l0));
      return f;
    }
    const f = (v) => r0 + (v - d0) / (d1 - d0 || 1) * (r1 - r0);
    f.inv = (p) => d0 + (p - r0) / (r1 - r0) * (d1 - d0);
    return f;
  }
  function ticks(kind, d0, d1, n) {
    n = n || 6;
    if (kind === "log") {
      const out = [];
      const e0 = Math.floor(Math.log10(d0)), e1 = Math.ceil(Math.log10(d1));
      const every = Math.max(1, Math.ceil((e1 - e0) / n));
      for (let e = e0; e <= e1; e += every) {
        const v = Math.pow(10, e);
        if (v >= d0 * 0.999 && v <= d1 * 1.001) out.push(v);
      }
      if (out.length < 4) {
        [2, 5].forEach((m) => { for (let e = e0; e <= e1; e++) { const v = m * Math.pow(10, e); if (v >= d0 && v <= d1) out.push(v); } });
        out.sort((a, b) => a - b);
      }
      return out.length ? out : [d0, d1];
    }
    const span = d1 - d0 || 1, raw = span / n, mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => span / s <= n + 1) || raw;
    const out = [];
    for (let v = Math.ceil(d0 / step - 1e-9) * step; v <= d1 + step * 1e-9; v += step) out.push(+v.toPrecision(12));
    return out;
  }
  function niceDomain(lo, hi, kind, zero) {
    if (kind === "log") {
      if (!(lo > 0)) lo = hi > 0 ? hi / 1000 : 1;
      if (!(hi > 0)) hi = lo * 10;
      if (hi === lo) { lo /= 2; hi *= 2; }
      return [Math.pow(10, Math.floor(Math.log10(lo) * 4) / 4), Math.pow(10, Math.ceil(Math.log10(hi) * 4) / 4)];
    }
    if (zero) { lo = Math.min(lo, 0); hi = Math.max(hi, 0); }
    if (hi === lo) { lo -= 1; hi += 1; }
    const t = ticks("linear", lo, hi, 6);
    const step = t.length > 1 ? t[1] - t[0] : (hi - lo);
    return [Math.floor(lo / step + 1e-9) * step, Math.ceil(hi / step - 1e-9) * step];
  }
  function extent(vals, kind) {
    const v = vals.filter((x) => isNum(x) && (kind !== "log" || x > 0));
    if (!v.length) return null;
    return [Math.min.apply(null, v), Math.max.apply(null, v)];
  }

  /* ------------------------------------------------------------ figure shell */
  function shell(parent, panel, tx, extraCls) {
    const id = "viz" + (++uid);
    const fig = h("figure", { class: "viz" + (extraCls ? " " + extraCls : ""), id: id, "data-panel": panel.id || "" });
    const cap = h("figcaption", { id: id + "-cap" }, tx(panel.title));
    if (panel.who) cap.appendChild(h("span", { class: "who" }, tx(panel.who)));
    fig.appendChild(cap);
    if (panel.say) fig.appendChild(h("p", { class: "say", id: id + "-say" }, tx(panel.say)));
    const body = h("div", { class: "viz-body" });
    fig.appendChild(body);
    const tip = h("div", { class: "viz-tip", hidden: true, role: "presentation" });
    fig.appendChild(tip);
    parent.appendChild(fig);
    return { id: id, fig: fig, body: body, tip: tip };
  }
  function svgRoot(s, W, H, title, desc) {
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img",
      "aria-labelledby": s.id + "-t " + s.id + "-d", focusable: "false" });
    el("title", { id: s.id + "-t" }, svg).textContent = title;
    el("desc", { id: s.id + "-d" }, svg).textContent = desc;
    const defs = el("defs", {}, svg);
    const pat = el("pattern", { id: s.id + "-hatch", width: 7, height: 7, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, defs);
    el("rect", { width: 7, height: 7, class: "viz-hatch-bg" }, pat);
    el("line", { x1: 0, y1: 0, x2: 0, y2: 7, class: "viz-hatch-line", "stroke-width": 1.5 }, pat);
    return svg;
  }
  /* draw now and again when the box width changes */
  function responsive(s, drawFn) {
    let lastW = 0;
    const go = () => {
      const w = Math.round(s.body.clientWidth || s.fig.clientWidth || 640);
      if (Math.abs(w - lastW) < 4) return;
      lastW = w;
      s.body.textContent = "";
      drawFn(Math.max(280, w));
    };
    go();
    if (window.ResizeObserver) {
      let tmr = null;
      new ResizeObserver(() => { clearTimeout(tmr); tmr = setTimeout(go, REDUCED ? 0 : 80); }).observe(s.body);
    }
  }
  function legend(s, items) {
    if (!items || items.length < 2) return;
    const ul = h("ul", { class: "viz-legend" });
    items.forEach((it) => {
      const li = h("li");
      const sw = el("svg", { viewBox: "0 0 28 10", "aria-hidden": "true" });
      if (it.mark === "rect") el("rect", { x: 2, y: 1, width: 24, height: 8, rx: 2, class: it.cls }, sw);
      else if (it.mark === "hatch") {
        const p = el("pattern", { id: s.id + "-lh", width: 5, height: 5, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, el("defs", {}, sw));
        el("rect", { width: 5, height: 5, class: "viz-hatch-bg" }, p);
        el("line", { x1: 0, y1: 0, x2: 0, y2: 5, class: "viz-hatch-line", "stroke-width": 1.5 }, p);
        el("rect", { x: 0, y: 0, width: 28, height: 10, fill: `url(#${s.id}-lh)` }, sw);
      } else el("line", { x1: 1, x2: 27, y1: 5, y2: 5, class: (it.cls || "") + " viz-line", "stroke-width": it.w || 2.5,
        "stroke-dasharray": it.dash || null }, sw);
      li.appendChild(sw);
      li.appendChild(document.createTextNode(it.name));
      ul.appendChild(li);
    });
    s.fig.insertBefore(ul, s.tip);
  }
  function tableTwin(s, tx, caption, head, rows, note, label) {
    const det = h("details", { class: "viz-table" });
    det.appendChild(h("summary", {}, label ? tx({ k: "viz.table_of", kw: { s: { raw: label } } }) : tx("viz.table")));
    const wrap = h("div", { class: "table-wrap", role: "region", tabindex: "0", "aria-label": caption });
    const tbl = h("table");
    tbl.appendChild(h("caption", {}, caption));
    const thead = h("thead"), tr = h("tr");
    head.forEach((c) => tr.appendChild(h("th", { scope: "col" }, c)));
    thead.appendChild(tr); tbl.appendChild(thead);
    const tb = h("tbody");
    rows.forEach((r) => {
      const row = h("tr");
      r.forEach((c, i) => row.appendChild(h(i === 0 ? "th" : "td", i === 0 ? { scope: "row" } : { class: typeof c === "string" && /^[−+\-\d]/.test(c) ? "num" : null }, c)));
      tb.appendChild(row);
    });
    tbl.appendChild(tb); wrap.appendChild(tbl); det.appendChild(wrap);
    if (note) det.appendChild(h("p", { class: "note" }, note));
    s.fig.appendChild(det);
  }
  function showTip(s, x, y, head, rows) {
    const tip = s.tip;
    tip.textContent = "";
    if (head) tip.appendChild(h("div", { class: "h" }, head));
    rows.forEach((r) => {
      const d = h("div", { class: "r" });
      if (r.cls) { const k = h("span", { class: "k" }); k.style.borderColor = "var(" + r.cls + ")"; if (r.dash) k.style.borderTopStyle = "dashed"; d.appendChild(k); }
      d.appendChild(h("b", {}, r.value));
      d.appendChild(h("span", { class: "n" }, r.name));
      tip.appendChild(d);
    });
    tip.hidden = false;
    const fw = s.fig.clientWidth, tw = tip.offsetWidth;
    let left = x + 14;
    if (left + tw > fw - 4) left = Math.max(4, x - tw - 14);
    tip.style.left = left + "px";
    tip.style.top = Math.max(0, y - 10) + "px";
  }
  function hideTip(s) { s.tip.hidden = true; }
  /* position of an SVG point in the figure's box */
  function figPos(s, svg, px, py) {
    const r = svg.getBoundingClientRect(), f = s.fig.getBoundingClientRect();
    const k = r.width / (svg.viewBox.baseVal.width || r.width);
    return [r.left - f.left + px * k, r.top - f.top + py * k];
  }
  function colourVar(cls) {
    const m = /c-(\d|other)/.exec(cls || "");
    return m ? (m[1] === "other" ? "--viz-other" : "--viz-" + m[1]) : "--tx2";
  }
  function statusWord(tx, st) {
    return st === "pass" ? tx("viz.pass") : st === "fail" ? tx("viz.fail") : st === "warn" ? tx("viz.warn") : tx("viz.info");
  }
  const ICON = { pass: "✓", fail: "✗", warn: "!", info: "i" };

  /* ------------------------------------------------------------ tiles */
  function tiles(parent, list, tx, ref) {
    if (!list || !list.length) return;
    const ul = h("ul", { class: "viz-tiles", "aria-label": tx("viz.verdicts") });
    list.forEach((t, i) => {
      const st = t.status || "info";
      const li = h("li", { class: "viz-tile " + st });
      li.appendChild(h("span", { class: "lbl" }, tx(t.label)));
      const v = h("span", { class: isNum(t.value) ? "val" : "val txt" }, isNum(t.value) ? fmt(t.value, { digits: t.digits }) : (t.text ? tx(t.text) : "–"));
      const unit = t.unit ? tx(t.unit) : "";
      if (unit) v.appendChild(h("span", { class: "u" }, unit));
      li.appendChild(v);
      if (isNum(t.limit)) li.appendChild(h("span", { class: "req" }, tx({ k: "viz.requirement", kw: { cmp: t.cmp || "≥", v: fmt(t.limit, { digits: t.digits }), u: unit } })));
      const o = h("span", { class: "outcome " + (st === "info" ? "busy" : st) });
      o.appendChild(h("span", { class: "icon", "aria-hidden": "true" }, ICON[st] || "i"));
      o.appendChild(h("span", {}, statusWord(tx, st)));
      li.appendChild(o);
      if (t.say) li.appendChild(h("span", { class: "say" }, tx(t.say)));
      if (ref && ref[i] && isNum(ref[i].value)) li.appendChild(h("span", { class: "ref" }, tx({ k: "viz.example_value", kw: { v: fmt(ref[i].value, { digits: t.digits }), u: unit } })));
      ul.appendChild(li);
    });
    parent.appendChild(ul);
  }

  /* ------------------------------------------------------------ line chart
     {x:{label,unit,scale}, y:{label,unit,scale,min,max,zero}, series:[{name,x,y,role,cls}],
      bands:[[x0,x1],...], bands_label, hlines:[{y,label}], vlines:[{x,label}],
      zone:{y0,y1,label}, markers:[{x,y,label}]} */
  function line(parent, p, tx) {
    const s = shell(parent, p, tx);
    const series = (p.series || []).filter((se) => se && se.x && se.y);
    series.forEach((se, i) => { se.name = tx(se.name); se._cls = se.cls || (se.role === "example" ? "c-other" : "c-" + ((se.slot !== undefined ? se.slot : i) % 8 + 1)); });
    const xk = p.x.scale || "linear", yk = p.y.scale || "linear";
    let xs = [], ys = [];
    series.forEach((se) => { xs = xs.concat(se.x); ys = ys.concat(se.y); });
    (p.hlines || []).forEach((l) => ys.push(l.y));
    (p.vlines || []).forEach((l) => xs.push(l.x));
    (p.markers || []).forEach((m) => { xs.push(m.x); ys.push(m.y); });
    if (p.zone) { ys.push(p.zone.y0); ys.push(p.zone.y1); }
    const xe = extent(xs, xk) || [0, 1], ye = extent(ys, yk) || [0, 1];
    if (isNum(p.y.min)) ye[0] = Math.min(ye[0], p.y.min);
    if (isNum(p.y.max)) ye[1] = Math.max(ye[1], p.y.max);
    const xd = xk === "log" ? niceDomain(xe[0], xe[1], "log") : [xe[0], xe[1]];
    const yd = niceDomain(ye[0], ye[1], yk, p.y.zero);
    const xTitle = axisLabel(tx, p.x), yTitle = axisLabel(tx, p.y);
    const title = tx(p.title);
    const desc = tx({ k: "viz.desc.line", kw: { n: series.length, names: series.map((se) => se.name).join(", "),
      x: xTitle, x0: fmt(xd[0]), x1: fmt(xd[1]), y: yTitle, y0: fmt(yd[0]), y1: fmt(yd[1]) } }) +
      (p.hlines || []).map((l) => " " + tx(l.label) + " " + fmt(l.y) + (p.y.unit ? " " + p.y.unit : ".")).join("") +
      ((p.bands || []).length ? " " + tx(p.bands_label || "viz.band") + ": " + p.bands.map((b) => fmt(b[0]) + "–" + fmt(b[1])).join(", ") + "." : "");

    responsive(s, (W) => {
      const narrow = W < 560;
      const endLabels = !narrow && series.length <= 6;
      const yTicks = ticks(yk, yd[0], yd[1], 5);
      const longest = Math.max.apply(null, [0].concat(series.map((se) => se.name.length)));
      const m = { l: Math.max(56, 30 + 6.6 * Math.max.apply(null, yTicks.map((v) => fmt(v).length))), r: endLabels ? Math.min(200, Math.max(132, 14 + 6.4 * Math.min(28, longest))) : 16, t: narrow ? 30 : 12, b: 46 };
      if (narrow) m.l -= 14;
      const H = Math.round(Math.min(380, Math.max(230, W * 0.48)));
      const X = scale(xk, xd[0], xd[1], m.l, W - m.r), Y = scale(yk, yd[0], yd[1], H - m.b, m.t);
      const svg = svgRoot(s, W, H, title, desc);
      svg.setAttribute("tabindex", "0");
      svg.setAttribute("aria-describedby", s.id + "-help");
      // zone, bands
      if (p.zone) el("rect", { class: "viz-zone", x: m.l, width: W - m.r - m.l, y: Y(Math.min(yd[1], p.zone.y1)),
        height: Math.max(0, Y(Math.max(yd[0], p.zone.y0)) - Y(Math.min(yd[1], p.zone.y1))) }, svg);
      (p.bands || []).forEach((b) => {
        const x0 = Math.max(m.l, X(b[0])), x1 = Math.min(W - m.r, X(b[1]));
        if (x1 > x0) el("rect", { x: x0, y: m.t, width: x1 - x0, height: H - m.b - m.t, fill: `url(#${s.id}-hatch)` }, svg);
      });
      // grid + axes
      const grid = el("g", { class: "viz-grid", "aria-hidden": "true" }, svg);
      const ax = el("g", { class: "viz-axis", "aria-hidden": "true" }, svg);
      const xt = ticks(xk, xd[0], xd[1], narrow ? 4 : 7), yt = yTicks;
      let lastEnd = -Infinity;
      xt.forEach((v) => {
        el("line", { x1: X(v), x2: X(v), y1: m.t, y2: H - m.b }, grid);
        const lab = fmt(v), half = lab.length * 3.4 + 4;
        if (X(v) - half < lastEnd) return;              // a label that would touch the last one is left out
        lastEnd = X(v) + half;
        svgText(ax, X(v), H - m.b + 16, lab, { "text-anchor": "middle", class: "tick" });
      });
      yt.forEach((v) => {
        el("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v) }, grid);
        svgText(ax, m.l - 6, Y(v) + 4, fmt(v), { "text-anchor": "end", class: "tick" });
      });
      el("line", { x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b }, ax);
      svgText(ax, (m.l + W - m.r) / 2, H - 8, xTitle, { "text-anchor": "middle", class: "axis-title" });
      const ym = (m.t + H - m.b) / 2;
      if (narrow) svgText(ax, 4, 14, yTitle, { class: "axis-title" });
      else svgText(ax, 13, ym, yTitle, { "text-anchor": "middle", class: "axis-title", transform: `rotate(-90 13 ${ym})` });
      // limit lines
      const labels = [];
      (p.hlines || []).forEach((l) => {
        if (!isNum(l.y) || l.y < yd[0] || l.y > yd[1]) return;
        el("line", { class: "viz-limit", x1: m.l, x2: W - m.r, y1: Y(l.y), y2: Y(l.y) }, svg);
        const txt = tx(l.label) + " " + fmt(l.y) + (p.y.unit && p.y.unit !== "%" ? " " + p.y.unit : (p.y.unit || ""));
        // a limit label too long for the right margin goes above its line, inside the plot, never cut
        if (endLabels && txt.length <= Math.floor((m.r - 14) / 6.4)) labels.push({ y: Y(l.y), x: W - m.r, text: txt, limit: true });
        else svgText(svg, W - m.r - 4, Y(l.y) - 5, txt, { "text-anchor": "end", class: "viz-limit-text" });
      });
      (p.vlines || []).forEach((l) => {
        if (!isNum(l.x) || l.x < xd[0] || l.x > xd[1]) return;
        el("line", { class: "viz-limit", x1: X(l.x), x2: X(l.x), y1: m.t, y2: H - m.b }, svg);
        svgText(svg, X(l.x) + 4, m.t + 12, tx(l.label), { class: "viz-limit-text" });
      });
      // series
      const pts = series.map((se) => {
        const out = [];
        for (let k = 0; k < se.x.length; k++) {
          const xv = se.x[k], yv = se.y[k];
          if (!isNum(xv) || !isNum(yv) || (xk === "log" && xv <= 0) || (yk === "log" && yv <= 0)) continue;
          out.push([X(xv), Y(yv), xv, yv]);
        }
        return out;
      });
      if (series.length === 1 && p.area !== false && yk !== "log" && pts[0].length > 1) {
        const base = Y(Math.max(yd[0], 0) < yd[0] ? yd[0] : Math.max(yd[0], Math.min(0, yd[1])));
        el("path", { class: "viz-wash " + series[0]._cls, d: "M" + pts[0].map((q) => q[0].toFixed(1) + "," + q[1].toFixed(1)).join("L") +
          `L${pts[0][pts[0].length - 1][0].toFixed(1)},${base}L${pts[0][0][0].toFixed(1)},${base}Z` }, svg);
      }
      series.forEach((se, i) => {
        if (!pts[i].length) return;
        el("path", { class: "viz-line " + se._cls, d: "M" + pts[i].map((q) => q[0].toFixed(1) + "," + q[1].toFixed(1)).join("L"),
          "stroke-dasharray": se.role === "example" ? DASH.example : (se.dash || null), "stroke-width": se.role === "example" ? 1.8 : 2 }, svg);
        const last = pts[i][pts[i].length - 1];
        if (endLabels) labels.push({ y: last[1], x: last[0], text: se.name, cls: se._cls });
      });
      (p.markers || []).forEach((mk) => {
        if (!isNum(mk.x) || !isNum(mk.y)) return;
        el("circle", { cx: X(mk.x), cy: Y(mk.y), r: 5, class: "viz-dot " + (mk.cls || (mk.status ? "st-" + mk.status : "c-1")) }, svg);
        const right = X(mk.x) > m.l + 0.7 * (W - m.r - m.l);
        svgText(svg, X(mk.x) + (right ? -8 : 8), Y(mk.y) + (Y(mk.y) < m.t + 30 ? 18 : -8), tx(mk.label), { class: "strong", "text-anchor": right ? "end" : "start" });
      });
      // direct end labels, nudged apart, with a leader line to the end of the line
      labels.sort((a, b) => a.y - b.y);
      for (let k = 1; k < labels.length; k++) if (labels[k].y - labels[k - 1].y < 14) labels[k].y = labels[k - 1].y + 14;
      const over = labels.length ? labels[labels.length - 1].y - (H - m.b) : 0;
      if (over > 0) labels.forEach((l) => { l.y -= over; });
      labels.forEach((l) => {
        const lx = W - m.r + 10;
        if (!l.limit) el("line", { class: "viz-leader", x1: l.x + 2, y1: l.y0 !== undefined ? l.y0 : l.y, x2: lx - 2, y2: l.y }, svg);
        const maxc = Math.floor((m.r - 14) / 6.4);
        const t = svgText(svg, lx, l.y + 4, l.text.length > maxc ? l.text.slice(0, maxc - 1) + "…" : l.text, { class: l.limit ? "viz-limit-text" : "strong" });
        if (l.text.length > maxc) el("title", {}, t).textContent = l.text;
      });
      // crosshair: nearest x of the longest series, every series listed
      const ref = pts.reduce((a, b) => (b.length > a.length ? b : a), []);
      if (ref.length) {
        const cross = el("line", { class: "viz-cross", y1: m.t, y2: H - m.b, visibility: "hidden" }, svg);
        const dots = series.map((se) => el("circle", { r: 4, class: "viz-dot " + se._cls, visibility: "hidden" }, svg));
        let idx = -1;
        const show = (k) => {
          idx = Math.max(0, Math.min(ref.length - 1, k));
          const xv = ref[idx][2], px = ref[idx][0];
          cross.setAttribute("x1", px); cross.setAttribute("x2", px); cross.setAttribute("visibility", "visible");
          const rows = [];
          series.forEach((se, i) => {
            const q = nearest(pts[i], xv);
            if (!q) { dots[i].setAttribute("visibility", "hidden"); return; }
            dots[i].setAttribute("cx", q[0]); dots[i].setAttribute("cy", q[1]); dots[i].setAttribute("visibility", "visible");
            rows.push({ value: fmt(q[3]) + (p.y.unit ? " " + p.y.unit : ""), name: se.name, cls: colourVar(se._cls), dash: se.role === "example" });
          });
          rows.sort((a, b) => 0);
          const pos = figPos(s, svg, px, m.t + 10);
          showTip(s, pos[0], pos[1], xTitle.split(" (")[0] + " " + fmt(xv) + (p.x.unit ? " " + p.x.unit : ""), rows);
        };
        const hide = () => { cross.setAttribute("visibility", "hidden"); dots.forEach((d) => d.setAttribute("visibility", "hidden")); hideTip(s); };
        svg.addEventListener("pointermove", (ev) => {
          const r = svg.getBoundingClientRect();
          const px = (ev.clientX - r.left) * (W / r.width);
          if (px < m.l || px > W - m.r) { hide(); return; }
          const xv = X.inv(px);
          let best = 0, bd = Infinity;
          for (let k = 0; k < ref.length; k++) { const d = Math.abs(ref[k][2] - xv); if (d < bd) { bd = d; best = k; } }
          show(best);
        });
        svg.addEventListener("pointerleave", hide);
        svg.addEventListener("blur", hide);
        svg.addEventListener("focus", () => show(idx < 0 ? 0 : idx));
        svg.addEventListener("keydown", (ev) => {
          const step = ev.shiftKey ? Math.max(1, Math.round(ref.length / 20)) : 1;
          if (ev.key === "ArrowRight") { show(idx + step); ev.preventDefault(); }
          else if (ev.key === "ArrowLeft") { show(idx - step); ev.preventDefault(); }
          else if (ev.key === "Home") { show(0); ev.preventDefault(); }
          else if (ev.key === "End") { show(ref.length - 1); ev.preventDefault(); }
          else if (ev.key === "Escape") hide();
        });
      }
      s.body.appendChild(svg);
      s.body.appendChild(h("span", { id: s.id + "-help", class: "visually-hidden" }, tx("viz.keys_line")));
    });
    const leg = series.map((se) => ({ name: se.name, cls: se._cls, dash: se.role === "example" ? DASH.example : se.dash }));
    if ((p.hlines || []).length && series.length > 1) p.hlines.forEach((l) => leg.push({ name: tx(l.label) + " " + fmt(l.y) + (p.y.unit ? " " + p.y.unit : ""), cls: "viz-limit", dash: DASH.limit, w: 1.5 }));
    if ((p.bands || []).length) leg.push({ name: tx(p.bands_label || "viz.band"), mark: "hatch" });
    legend(s, leg.length >= 2 ? leg : []);
    // table twin: one x column per distinct x set, sampled to 150 rows
    const same = series.length > 1 && series.every((se) => se.x.length === series[0].x.length && se.x.every((v, k) => v === series[0].x[k]));
    const groups = same ? [series] : series.map((se) => [se]);
    groups.forEach((g) => {
      const n = g[0].x.length, step = Math.max(1, Math.ceil(n / 150));
      const rows = [];
      for (let k = 0; k < n; k += step) rows.push([fmt(g[0].x[k])].concat(g.map((se) => fmt(se.y[k]))));
      tableTwin(s, tx, same || series.length === 1 ? title : title + " · " + g[0].name, [xTitle].concat(g.map((se) => series.length === 1 ? yTitle : se.name + (p.y.unit ? " (" + p.y.unit + ")" : ""))), rows,
        step > 1 ? tx({ k: "viz.sampled", kw: { step: step, n: n } }) : null, groups.length > 1 ? g[0].name : null);
    });
    return s.fig;
  }
  function nearest(arr, xv) {
    if (!arr.length) return null;
    let lo = 0, hi = arr.length - 1;
    if (arr[hi][2] < arr[lo][2]) { let best = arr[0], bd = Infinity; arr.forEach((q) => { const d = Math.abs(q[2] - xv); if (d < bd) { bd = d; best = q; } }); return best; }
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (arr[mid][2] < xv) lo = mid; else hi = mid; }
    return Math.abs(arr[lo][2] - xv) <= Math.abs(arr[hi][2] - xv) ? arr[lo] : arr[hi];
  }

  /* ------------------------------------------------------------ horizontal bars
     {unit, x:{label}, items:[{name, value, limit, cmp, status, ref, note}], zero:true,
      scale:"linear"|"log", sort:false} : one bar per row on one baseline, the requirement as a
      tick on each row, the value at the tip, an icon + word when the row has a status. */
  function bars(parent, p, tx) {
    const s = shell(parent, p, tx);
    const items = (p.items || []).filter((it) => isNum(it.value));
    const xk = p.scale || "linear";
    const vals = [];
    items.forEach((it) => { vals.push(it.value); if (isNum(it.limit)) vals.push(it.limit); if (isNum(it.ref)) vals.push(it.ref); });
    if (isNum(p.target)) vals.push(p.target);
    const e = extent(vals, xk) || [0, 1];
    const d = xk === "log" ? niceDomain(e[0], e[1], "log") : niceDomain(e[0], e[1], "linear", p.zero !== false);
    // a narrow domain away from zero (12.000 to 12.030 kg) needs more digits than fmt's default, or every
    // tick reads "12": digits follow the tick step, and values get one more
    const tk0 = xk === "log" ? [] : ticks(xk, d[0], d[1], 6);
    const step = tk0.length > 1 ? Math.abs(tk0[1] - tk0[0]) : 0;
    const same = tk0.some((v, k) => k > 0 && fmt(v) === fmt(tk0[k - 1]));
    const tdig = same && step > 0 ? Math.max(0, Math.ceil(-Math.log10(step) - 1e-9)) : undefined;
    const fv = (v) => fmt(v, tdig !== undefined ? { digits: tdig + 1 } : undefined);
    const ft = (v) => fmt(v, tdig !== undefined ? { digits: tdig } : undefined);
    const title = tx(p.title), xTitle = axisLabel(tx, p.x || { label: "viz.value", unit: p.unit });
    const anyStatus = items.some((it) => it.status && it.status !== "info");
    const desc = tx({ k: "viz.desc.bars", kw: { n: items.length, x: xTitle } }) + " " +
      items.map((it) => tx(it.name) + " " + fv(it.value) + (p.unit ? " " + p.unit : "") + (isNum(it.limit) ? " (" + tx("viz.limit") + " " + fmt(it.limit) + ")" : "") + (it.status && it.status !== "info" ? " " + statusWord(tx, it.status) : "")).join("; ") + ".";
    responsive(s, (W) => {
      const narrow = W < 520;
      const nameW = narrow ? 0 : Math.min(220, Math.max(90, W * 0.28));
      const rowH = narrow ? 44 : 30, barH = Math.min(18, rowH - 12);
      const m = { l: narrow ? 8 : nameW + 12, r: narrow ? 16 : anyStatus ? 160 : 76, t: 8, b: 40 };
      const H = m.t + m.b + rowH * items.length;
      const X = scale(xk, d[0], d[1], m.l, W - m.r);
      const svg = svgRoot(s, W, H, title, desc);
      const grid = el("g", { class: "viz-grid", "aria-hidden": "true" }, svg);
      const ax = el("g", { class: "viz-axis", "aria-hidden": "true" }, svg);
      let lastEnd = -Infinity;
      ticks(xk, d[0], d[1], narrow ? 3 : 6).forEach((v) => {
        el("line", { x1: X(v), x2: X(v), y1: m.t, y2: H - m.b }, grid);
        const lab = ft(v), half = lab.length * 3.4 + 4;
        if (X(v) - half < lastEnd) return;              // a label that would touch the last one is left out
        lastEnd = X(v) + half;
        svgText(ax, X(v), H - m.b + 16, lab, { "text-anchor": "middle", class: "tick" });
      });
      svgText(ax, (m.l + W - m.r) / 2, H - 6, xTitle, { "text-anchor": "middle", class: "axis-title" });
      const x0 = xk === "log" ? m.l : X(Math.max(d[0], Math.min(0, d[1])));
      el("line", { x1: x0, x2: x0, y1: m.t, y2: H - m.b }, ax);
      if (isNum(p.target)) {
        el("line", { class: "viz-limit", x1: X(p.target), x2: X(p.target), y1: m.t, y2: H - m.b }, svg);
      }
      items.forEach((it, i) => {
        const yTop = m.t + i * rowH;
        const by = yTop + (narrow ? 20 : (rowH - barH) / 2);
        const g = el("g", { class: "viz-item", tabindex: "0", role: "img",
          "aria-label": tx(it.name) + ": " + fv(it.value) + (p.unit ? " " + p.unit : "") + (isNum(it.limit) ? ", " + tx("viz.limit") + " " + fmt(it.limit) : "") + (it.status && it.status !== "info" ? ", " + statusWord(tx, it.status) : "") }, svg);
        el("rect", { class: "viz-hit", x: 0, y: yTop, width: W, height: rowH }, g);
        if (narrow) {
          const vt = fv(it.value) + (p.unit ? " " + p.unit : "") + (it.status && it.status !== "info" ? "  " + ICON[it.status] + " " + statusWord(tx, it.status) : "");
          const nm = tx(it.name), max = Math.max(8, Math.floor((W - m.l - 14 - vt.length * 6.6) / 6.8));
          const t = svgText(g, m.l, yTop + 13, nm.length > max ? nm.slice(0, max - 1) + "…" : nm, { class: "strong" });
          if (nm.length > max) el("title", {}, t).textContent = nm;
        } else {
          const nm = tx(it.name), max = Math.floor(nameW / 6.6);
          const t = svgText(g, nameW + 4, by + barH / 2 + 4, nm.length > max ? nm.slice(0, max - 1) + "…" : nm, { "text-anchor": "end" });
          if (nm.length > max) el("title", {}, t).textContent = nm;
        }
        const xv = X(xk === "log" ? Math.max(it.value, d[0]) : it.value);
        const a = Math.min(x0, xv), w = Math.max(1, Math.abs(xv - x0));
        const cls = it.cls || (it.status === "fail" ? "st-fail" : p.cls || "c-1");
        el("path", { class: "viz-bar " + cls, d: roundBar(a, by, w, barH, xv >= x0) }, g);
        if (isNum(it.ref)) el("line", { x1: X(it.ref), x2: X(it.ref), y1: by - 3, y2: by + barH + 3, class: "c-other", "stroke-width": 3, "stroke-dasharray": "3 2" }, g);
        if (isNum(it.limit)) {
          el("line", { x1: X(it.limit), x2: X(it.limit), y1: by - 4, y2: by + barH + 4, class: "viz-limit", "stroke-dasharray": null, "stroke-width": 2 }, g);
        }
        const valTxt = fv(it.value) + (p.unit ? " " + p.unit : "");
        if (narrow) {
          // phones: the value sits on the name line, right-aligned, clear of the bar and the requirement tick
          svgText(g, W - 6, yTop + 13, valTxt + (it.status && it.status !== "info" ? "  " + ICON[it.status] + " " + statusWord(tx, it.status) : ""), { "text-anchor": "end", class: "strong tick" });
        } else {
          const room = xv - 6 - valTxt.length * 6.6 > nameW + 8;     // space left of a negative bar
          const after = xv >= x0 || !room;
          // past the requirement tick when the tick sits just beyond the bar end
          const tickX = isNum(it.limit) ? X(it.limit) : -Infinity;
          let lx = after ? Math.max(xv, x0) + 6 : xv - 6;
          if (after && tickX >= lx - 8 && tickX <= lx + valTxt.length * 6.6) lx = tickX + 6;
          svgText(g, Math.min(lx, W - m.r + 4), by + barH / 2 + 4, valTxt, { "text-anchor": after ? "start" : "end", class: "strong tick" });
          if (it.status && it.status !== "info") {
            svgText(g, W - 6, by + barH / 2 + 4, ICON[it.status] + " " + statusWord(tx, it.status), { "text-anchor": "end", class: "viz-icon " + (it.status === "fail" ? "strong" : "") });
          }
        }
        el("rect", { class: "viz-focus", x: 1, y: yTop + 1, width: W - 2, height: rowH - 2, rx: 3, fill: "none" }, g);
        const tipRows = [{ value: valTxt, name: tx(p.value_label || "viz.value") }];
        if (isNum(it.limit)) tipRows.push({ value: (it.cmp || "") + " " + fmt(it.limit) + (p.unit ? " " + p.unit : ""), name: tx("viz.limit") });
        if (isNum(it.ref)) tipRows.push({ value: fmt(it.ref) + (p.unit ? " " + p.unit : ""), name: tx("viz.example"), cls: "--viz-other", dash: true });
        if (it.note) tipRows.push({ value: "", name: tx(it.note) });
        const on = () => { const pos = figPos(s, svg, Math.min(xv, W - 160), yTop); showTip(s, pos[0], pos[1], tx(it.name), tipRows); };
        g.addEventListener("pointerenter", on); g.addEventListener("focus", on);
        g.addEventListener("pointerleave", () => hideTip(s)); g.addEventListener("blur", () => hideTip(s));
      });
      s.body.appendChild(svg);
    });
    const leg = [];
    if (items.some((it) => isNum(it.limit))) leg.push({ name: tx(p.limit_label || "viz.limit"), cls: "viz-limit", w: 2 }, { name: tx(p.value_label || "viz.value"), mark: "rect", cls: p.cls || "c-1" });
    if (items.some((it) => isNum(it.ref))) leg.push({ name: tx("viz.example"), cls: "c-other", dash: "3 2" });
    legend(s, leg);
    const head = [tx("viz.item"), xTitle];
    if (items.some((it) => isNum(it.limit))) head.push(tx("viz.limit"));
    if (items.some((it) => isNum(it.ref))) head.push(tx("viz.example"));
    if (anyStatus) head.push(tx("viz.status"));
    tableTwin(s, tx, title, head, items.map((it) => {
      const r = [tx(it.name), fv(it.value)];
      if (head.indexOf(tx("viz.limit")) >= 0) r.push(isNum(it.limit) ? (it.cmp || "") + " " + fmt(it.limit) : "–");
      if (head.indexOf(tx("viz.example")) >= 0) r.push(isNum(it.ref) ? fmt(it.ref) : "–");
      if (anyStatus) r.push(it.status ? ICON[it.status] + " " + statusWord(tx, it.status) : "–");
      return r;
    }));
    return s.fig;
  }
  /* a bar with 4 px rounded data end and a square base */
  function roundBar(x, y, w, hgt, rightEnd) {
    const r = Math.min(4, w / 2, hgt / 2);
    if (rightEnd) return `M${x},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + hgt - r}Q${x + w},${y + hgt} ${x + w - r},${y + hgt}H${x}Z`;
    return `M${x + w},${y}H${x + r}Q${x},${y} ${x},${y + r}V${y + hgt - r}Q${x},${y + hgt} ${x + r},${y + hgt}H${x + w}Z`;
  }
  function roundCol(x, y0, w, y1) {           // vertical bar from y0 (base) to y1 (data end)
    const up = y1 < y0, hgt = Math.abs(y1 - y0), r = Math.min(4, w / 2, hgt / 2);
    if (up) return `M${x},${y0}V${y1 + r}Q${x},${y1} ${x + r},${y1}H${x + w - r}Q${x + w},${y1} ${x + w},${y1 + r}V${y0}Z`;
    return `M${x},${y0}V${y1 - r}Q${x},${y1} ${x + r},${y1}H${x + w - r}Q${x + w},${y1} ${x + w},${y1 - r}V${y0}Z`;
  }

  /* ------------------------------------------------------------ waterfall
     {unit, steps:[{name, value, kind:"start"|"delta"|"total", note}], limit:{value,label},
      y:{label}} : running total, gains up, losses down, totals from zero, the requirement line. */
  function waterfall(parent, p, tx) {
    const s = shell(parent, p, tx);
    const steps = (p.steps || []).filter((st) => isNum(st.value));
    let run = 0;
    const segs = steps.map((st) => {
      let a, b;
      if (st.kind === "start" || st.kind === "total") { a = 0; b = st.kind === "total" && !isNum(st.value) ? run : st.value; run = b; }
      else { a = run; b = run + st.value; run = b; }
      return { st: st, a: a, b: b };
    });
    const vals = [0];
    segs.forEach((g) => { vals.push(g.a, g.b); });
    if (p.limit && isNum(p.limit.value)) vals.push(p.limit.value);
    const e = extent(vals, "linear");
    const d = niceDomain(e[0], e[1], "linear", true);
    const title = tx(p.title), yTitle = axisLabel(tx, p.y || { label: "viz.value", unit: p.unit });
    const desc = tx({ k: "viz.desc.waterfall", kw: { n: steps.length, y: yTitle } }) + " " +
      segs.map((g) => tx(g.st.name) + " " + (g.st.kind === "delta" ? signed(g.st.value) : fmt(g.b))).join("; ") +
      (p.limit && isNum(p.limit.value) ? ". " + tx(p.limit.label || "viz.limit") + " " + fmt(p.limit.value) : "") + ".";
    responsive(s, (W) => {
      // horizontal layout at every width: one row per step reads on a phone and on a desktop
      const nameW = Math.min(240, Math.max(110, W * 0.32));
      const rowH = 26, barH = 16;
      const m = { l: nameW + 10, r: 76, t: 8, b: 40 };
      const H = m.t + m.b + rowH * segs.length;
      const X = scale("linear", d[0], d[1], m.l, W - m.r);
      const svg = svgRoot(s, W, H, title, desc);
      const grid = el("g", { class: "viz-grid", "aria-hidden": "true" }, svg);
      const ax = el("g", { class: "viz-axis", "aria-hidden": "true" }, svg);
      ticks("linear", d[0], d[1], W < 520 ? 3 : 6).forEach((v) => {
        el("line", { x1: X(v), x2: X(v), y1: m.t, y2: H - m.b }, grid);
        svgText(ax, X(v), H - m.b + 16, fmt(v), { "text-anchor": "middle", class: "tick" });
      });
      el("line", { x1: X(0), x2: X(0), y1: m.t, y2: H - m.b }, ax);
      svgText(ax, (m.l + W - m.r) / 2, H - 6, yTitle, { "text-anchor": "middle", class: "axis-title" });
      if (p.limit && isNum(p.limit.value)) {
        el("line", { class: "viz-limit", x1: X(p.limit.value), x2: X(p.limit.value), y1: m.t - 4, y2: H - m.b }, svg);
      }
      segs.forEach((g, i) => {
        const y = m.t + i * rowH + (rowH - barH) / 2;
        const lo = Math.min(g.a, g.b), hi = Math.max(g.a, g.b);
        const kind = g.st.kind || "delta";
        const cls = kind === "delta" ? (g.st.value >= 0 ? "c-1" : "c-2") : (g.st.status === "fail" ? "st-fail" : "c-other");
        const gEl = el("g", { class: "viz-item", tabindex: "0", role: "img", "aria-label": tx(g.st.name) + ": " + (kind === "delta" ? signed(g.st.value) : fmt(g.b)) + (p.unit ? " " + p.unit : "") }, svg);
        el("rect", { class: "viz-hit", x: 0, y: m.t + i * rowH, width: W, height: rowH }, gEl);
        const nm = tx(g.st.name), max = Math.floor(nameW / 7.4);
        const t = svgText(gEl, nameW, y + barH / 2 + 4, nm.length > max ? nm.slice(0, max - 1) + "…" : nm, { "text-anchor": "end", class: kind === "delta" ? "" : "strong" });
        if (nm.length > max) el("title", {}, t).textContent = nm;
        const w = Math.max(1.5, X(hi) - X(lo));
        el("path", { class: "viz-bar " + cls, d: kind === "delta" ? `M${X(lo)},${y}h${w}v${barH}h${-w}Z` : roundBar(X(lo), y, w, barH, g.b >= 0) }, gEl);
        if (i < segs.length - 1) el("line", { x1: X(g.b), x2: X(g.b), y1: y + barH, y2: y + rowH + (rowH - barH) / 2, class: "viz-leader" }, gEl);
        const lab = kind === "delta" ? signed(g.st.value) : fmt(g.b);
        svgText(gEl, Math.min(X(hi) + 5, W - m.r + 6), y + barH / 2 + 4, lab, { class: "tick" + (kind === "delta" ? "" : " strong") });
        el("rect", { class: "viz-focus", x: 1, y: m.t + i * rowH + 1, width: W - 2, height: rowH - 2, rx: 3, fill: "none" }, gEl);
        const rows = [{ value: lab + (p.unit ? " " + p.unit : ""), name: kind === "delta" ? tx("viz.step") : tx("viz.running_total") }];
        if (kind === "delta") rows.push({ value: fmt(g.b) + (p.unit ? " " + p.unit : ""), name: tx("viz.running_total") });
        if (g.st.note) rows.push({ value: "", name: tx(g.st.note) });
        const on = () => { const pos = figPos(s, svg, Math.min(X(hi), W - 170), m.t + i * rowH); showTip(s, pos[0], pos[1], nm, rows); };
        gEl.addEventListener("pointerenter", on); gEl.addEventListener("focus", on);
        gEl.addEventListener("pointerleave", () => hideTip(s)); gEl.addEventListener("blur", () => hideTip(s));
      });
      s.body.appendChild(svg);
    });
    const leg = [];
    if (segs.some((g) => g.st.kind === "delta" && g.st.value >= 0)) leg.push({ name: tx(p.gain_label || "viz.gain"), mark: "rect", cls: "c-1" });
    if (segs.some((g) => g.st.kind === "delta" && g.st.value < 0)) leg.push({ name: tx(p.loss_label || "viz.loss"), mark: "rect", cls: "c-2" });
    leg.push({ name: tx("viz.total"), mark: "rect", cls: "c-other" });
    if (p.limit && isNum(p.limit.value)) leg.push({ name: tx(p.limit.label || "viz.limit") + " " + fmt(p.limit.value) + (p.unit ? " " + p.unit : ""), cls: "viz-limit", dash: DASH.limit, w: 1.5 });
    legend(s, leg);
    tableTwin(s, tx, title, [tx("viz.item"), tx("viz.step") + (p.unit ? " (" + p.unit + ")" : ""), tx("viz.running_total") + (p.unit ? " (" + p.unit + ")" : "")],
      segs.map((g) => [tx(g.st.name), g.st.kind === "delta" ? signed(g.st.value) : "", fmt(g.b)]));
    return s.fig;
  }

  /* ------------------------------------------------------------ stacked bars (part of a whole)
     {unit, groups:[{name, parts:[{name,value}], total:{value,label}}], x:{label}} */
  function stack(parent, p, tx) {
    const s = shell(parent, p, tx);
    const groups = p.groups || [];
    const names = [];
    groups.forEach((g) => g.parts.forEach((pt) => { const n = tx(pt.name); if (names.indexOf(n) < 0) names.push(n); }));
    const vals = [0];
    groups.forEach((g) => { vals.push(g.parts.reduce((a, pt) => a + (isNum(pt.value) ? Math.max(0, pt.value) : 0), 0)); if (g.total && isNum(g.total.value)) vals.push(g.total.value); });
    const d = niceDomain(0, Math.max.apply(null, vals), "linear", true);
    const title = tx(p.title), xTitle = axisLabel(tx, p.x || { label: "viz.value", unit: p.unit });
    const desc = tx({ k: "viz.desc.stack", kw: { n: groups.length, x: xTitle } }) + " " + groups.map((g) => tx(g.name) + ": " +
      g.parts.map((pt) => tx(pt.name) + " " + fmt(pt.value)).join(", ") + (g.total ? "; " + tx(g.total.label) + " " + fmt(g.total.value) : "")).join(". ") + ".";
    const slot = (nm) => "c-" + (names.indexOf(nm) % 8 + 1);
    responsive(s, (W) => {
      const narrow = W < 520;
      const nameW = narrow ? 0 : Math.min(200, Math.max(90, W * 0.24));
      const rowH = narrow ? 52 : 40, barH = 24;
      const m = { l: narrow ? 8 : nameW + 12, r: 80, t: 8, b: 40 };
      const H = m.t + m.b + rowH * groups.length;
      const X = scale("linear", d[0], d[1], m.l, W - m.r);
      const svg = svgRoot(s, W, H, title, desc);
      const grid = el("g", { class: "viz-grid", "aria-hidden": "true" }, svg);
      const ax = el("g", { class: "viz-axis", "aria-hidden": "true" }, svg);
      ticks("linear", d[0], d[1], narrow ? 3 : 6).forEach((v) => {
        el("line", { x1: X(v), x2: X(v), y1: m.t, y2: H - m.b }, grid);
        svgText(ax, X(v), H - m.b + 16, fmt(v), { "text-anchor": "middle", class: "tick" });
      });
      svgText(ax, (m.l + W - m.r) / 2, H - 6, xTitle, { "text-anchor": "middle", class: "axis-title" });
      groups.forEach((g, i) => {
        const yTop = m.t + i * rowH, by = yTop + (narrow ? 22 : (rowH - barH) / 2);
        if (narrow) svgText(svg, m.l, yTop + 14, tx(g.name), { class: "strong" });
        else svgText(svg, nameW + 4, by + barH / 2 + 4, tx(g.name), { "text-anchor": "end" });
        let acc = 0;
        g.parts.forEach((pt) => {
          if (!isNum(pt.value) || pt.value <= 0) return;
          const x0 = X(acc), x1 = X(acc + pt.value);
          acc += pt.value;
          const w = Math.max(0.5, x1 - x0 - 2);
          const nm = tx(pt.name);
          const gEl = el("g", { class: "viz-item", tabindex: "0", role: "img", "aria-label": tx(g.name) + ", " + nm + ": " + fmt(pt.value) + (p.unit ? " " + p.unit : "") }, svg);
          el("rect", { class: "viz-bar " + slot(nm), x: x0, y: by, width: w, height: barH, rx: 2 }, gEl);
          el("rect", { class: "viz-focus", x: x0 - 1, y: by - 1, width: w + 2, height: barH + 2, rx: 3, fill: "none" }, gEl);
          const on = () => { const pos = figPos(s, svg, x0, by); showTip(s, pos[0], pos[1], tx(g.name), [{ value: fmt(pt.value) + (p.unit ? " " + p.unit : ""), name: nm, cls: colourVar(slot(nm)) }]); };
          gEl.addEventListener("pointerenter", on); gEl.addEventListener("focus", on);
          gEl.addEventListener("pointerleave", () => hideTip(s)); gEl.addEventListener("blur", () => hideTip(s));
        });
        svgText(svg, X(acc) + 6, by + barH / 2 + 4, fmt(acc), { class: "strong tick" });
        if (g.total && isNum(g.total.value)) {
          el("line", { class: "viz-limit", x1: X(g.total.value), x2: X(g.total.value), y1: by - 6, y2: by + barH + 6, "stroke-dasharray": null, "stroke-width": 2 }, svg);
          // one label for a run of rows with the same total (a model mass repeated on every mode row reads as noise)
          const prev = i > 0 ? groups[i - 1].total : null;
          if (!(prev && prev.value === g.total.value && tx(prev.label) === tx(g.total.label)))
            svgText(svg, X(g.total.value), by - 8, tx(g.total.label) + " " + fmt(g.total.value), { "text-anchor": X(g.total.value) > W - m.r - 60 ? "end" : "middle", class: "viz-limit-text" });
        }
      });
      s.body.appendChild(svg);
    });
    legend(s, names.map((n) => ({ name: n, mark: "rect", cls: slot(n) })).concat(groups.some((g) => g.total) ? [{ name: tx(p.total_label || "viz.available"), cls: "viz-limit", w: 2 }] : []));
    const head = [tx("viz.item")].concat(names).concat([tx("viz.total")]);
    if (groups.some((g) => g.total)) head.push(tx(p.total_label || "viz.available"));
    tableTwin(s, tx, title, head, groups.map((g) => {
      const r = [tx(g.name)];
      let sum = 0;
      names.forEach((n) => { const pt = g.parts.find((q) => tx(q.name) === n); r.push(pt ? fmt(pt.value) : "–"); if (pt && isNum(pt.value)) sum += pt.value; });
      r.push(fmt(sum));
      if (groups.some((q) => q.total)) r.push(g.total ? fmt(g.total.value) : "–");
      return r;
    }));
    return s.fig;
  }

  /* ------------------------------------------------------------ ranges against limits
     {unit, items:[{name, lo, hi, mean, lim_lo, lim_hi, unc, status, ref_lo, ref_hi}]} */
  function ranges(parent, p, tx) {
    const s = shell(parent, p, tx);
    const items = (p.items || []).filter((it) => isNum(it.lo) && isNum(it.hi));
    const vals = [];
    items.forEach((it) => { [it.lo, it.hi, it.lim_lo, it.lim_hi, it.ref_lo, it.ref_hi].forEach((v) => { if (isNum(v)) vals.push(v); });
      if (isNum(it.unc)) { vals.push(it.lo - it.unc, it.hi + it.unc); } });
    const e = extent(vals, "linear") || [0, 1];
    const d = niceDomain(e[0], e[1], "linear", false);
    const title = tx(p.title), xTitle = axisLabel(tx, p.x || { label: "viz.value", unit: p.unit });
    const anyLim = items.some((it) => isNum(it.lim_lo) || isNum(it.lim_hi));
    const desc = tx({ k: "viz.desc.ranges", kw: { n: items.length, x: xTitle } }) + " " + items.map((it) => tx(it.name) + " " + fmt(it.lo) + " … " + fmt(it.hi) +
      (anyLim && (isNum(it.lim_lo) || isNum(it.lim_hi)) ? " (" + tx("viz.allowed") + " " + fmt(it.lim_lo) + " … " + fmt(it.lim_hi) + ")" : "") + (it.status ? " " + statusWord(tx, it.status) : "")).join("; ") + ".";
    responsive(s, (W) => {
      const narrow = W < 560;
      const nameW = narrow ? 0 : Math.min(170, Math.max(80, W * 0.2));
      const rowH = narrow ? 46 : 30, barH = 10, trackH = 18;
      const m = { l: narrow ? 8 : nameW + 12, r: narrow ? 12 : 170, t: 8, b: 40 };
      const H = m.t + m.b + rowH * items.length;
      const X = scale("linear", d[0], d[1], m.l, W - m.r);
      const svg = svgRoot(s, W, H, title, desc);
      const grid = el("g", { class: "viz-grid", "aria-hidden": "true" }, svg);
      const ax = el("g", { class: "viz-axis", "aria-hidden": "true" }, svg);
      ticks("linear", d[0], d[1], narrow ? 4 : 7).forEach((v) => {
        el("line", { x1: X(v), x2: X(v), y1: m.t, y2: H - m.b }, grid);
        svgText(ax, X(v), H - m.b + 16, fmt(v), { "text-anchor": "middle", class: "tick" });
      });
      svgText(ax, (m.l + W - m.r) / 2, H - 6, xTitle, { "text-anchor": "middle", class: "axis-title" });
      items.forEach((it, i) => {
        const yTop = m.t + i * rowH, cy = yTop + (narrow ? 30 : rowH / 2);
        const g = el("g", { class: "viz-item", tabindex: "0", role: "img", "aria-label": tx(it.name) + ": " + fmt(it.lo) + " … " + fmt(it.hi) + (p.unit ? " " + p.unit : "") +
          ((isNum(it.lim_lo) || isNum(it.lim_hi)) ? ", " + tx("viz.allowed") + " " + fmt(it.lim_lo) + " … " + fmt(it.lim_hi) : "") + (it.status ? ", " + statusWord(tx, it.status) : "") }, svg);
        el("rect", { class: "viz-hit", x: 0, y: yTop, width: W, height: rowH }, g);
        const nm = tx(it.name);
        if (narrow) svgText(g, m.l, yTop + 13, nm + (it.status && it.status !== "info" ? "  " + ICON[it.status] + " " + statusWord(tx, it.status) : ""), { class: "strong" });
        else svgText(g, nameW + 4, cy + 4, nm.length > 24 ? nm.slice(0, 23) + "…" : nm, { "text-anchor": "end" });
        if (isNum(it.lim_lo) || isNum(it.lim_hi)) {
          const a = X(isNum(it.lim_lo) ? it.lim_lo : d[0]), b = X(isNum(it.lim_hi) ? it.lim_hi : d[1]);
          el("rect", { class: "viz-bar-track", x: a, y: cy - trackH / 2, width: Math.max(1, b - a), height: trackH, rx: 2 }, g);
          if (isNum(it.lim_lo)) el("line", { x1: a, x2: a, y1: cy - trackH / 2 - 2, y2: cy + trackH / 2 + 2, class: "viz-limit", "stroke-dasharray": null, "stroke-width": 2 }, g);
          if (isNum(it.lim_hi)) el("line", { x1: b, x2: b, y1: cy - trackH / 2 - 2, y2: cy + trackH / 2 + 2, class: "viz-limit", "stroke-dasharray": null, "stroke-width": 2 }, g);
        }
        if (isNum(it.mark_lo) && isNum(it.mark_hi)) {
          el("line", { x1: X(it.mark_lo), x2: X(it.mark_hi), y1: cy - trackH / 2 - 3, y2: cy - trackH / 2 - 3, class: "viz-mark", "stroke-width": 3 }, g);
        }
        if (isNum(it.ref_lo) && isNum(it.ref_hi)) el("line", { x1: X(it.ref_lo), x2: X(it.ref_hi), y1: cy + trackH / 2 + 3, y2: cy + trackH / 2 + 3, class: "c-other", "stroke-width": 3, "stroke-dasharray": "3 2" }, g);
        if (isNum(it.unc) && it.unc > 0) {
          el("line", { x1: X(it.lo - it.unc), x2: X(it.hi + it.unc), y1: cy, y2: cy, class: "viz-leader", "stroke-width": 1.5 }, g);
          [it.lo - it.unc, it.hi + it.unc].forEach((v) => el("line", { x1: X(v), x2: X(v), y1: cy - 4, y2: cy + 4, class: "viz-leader", "stroke-width": 1.5 }, g));
        }
        const cls = it.status === "fail" ? "st-fail" : "c-1";
        el("rect", { class: "viz-bar " + cls, x: X(it.lo), y: cy - barH / 2, width: Math.max(2, X(it.hi) - X(it.lo)), height: barH, rx: 3 }, g);
        if (isNum(it.mean)) el("line", { x1: X(it.mean), x2: X(it.mean), y1: cy - barH / 2 - 2, y2: cy + barH / 2 + 2, stroke: "var(--s1)", "stroke-width": 2 }, g);
        if (!narrow) {
          const txt = (it.status && it.status !== "info" ? ICON[it.status] + " " : "") + (it.margin_text ? tx(it.margin_text) : (fmt(it.lo) + " … " + fmt(it.hi)));
          const max = Math.floor((m.r - 10) / 6.4);
          const t = svgText(g, W - m.r + 8, cy + 4, txt.length > max ? txt.slice(0, max - 1) + "…" : txt, { class: it.status === "fail" ? "strong" : "" });
          if (txt.length > max) el("title", {}, t).textContent = txt;
        }
        el("rect", { class: "viz-focus", x: 1, y: yTop + 1, width: W - 2, height: rowH - 2, rx: 3, fill: "none" }, g);
        const rows = [{ value: fmt(it.lo) + " … " + fmt(it.hi) + (p.unit ? " " + p.unit : ""), name: tx(p.range_label || "viz.predicted") }];
        if (isNum(it.lim_lo) || isNum(it.lim_hi)) rows.push({ value: fmt(it.lim_lo) + " … " + fmt(it.lim_hi) + (p.unit ? " " + p.unit : ""), name: tx("viz.allowed") });
        if (isNum(it.unc)) rows.push({ value: "± " + fmt(it.unc), name: tx("viz.uncertainty") });
        if (it.margin_text) rows.push({ value: tx(it.margin_text), name: "" });
        if (isNum(it.ref_lo)) rows.push({ value: fmt(it.ref_lo) + " … " + fmt(it.ref_hi), name: tx("viz.example"), cls: "--viz-other", dash: true });
        if (isNum(it.mark_lo)) rows.push({ value: fmt(it.mark_lo) + " … " + fmt(it.mark_hi), name: tx(p.mark_label || "viz.mark"), cls: "--tx" });
        const on = () => { const pos = figPos(s, svg, X(it.lo), yTop); showTip(s, pos[0], pos[1], nm, rows); };
        g.addEventListener("pointerenter", on); g.addEventListener("focus", on);
        g.addEventListener("pointerleave", () => hideTip(s)); g.addEventListener("blur", () => hideTip(s));
      });
      s.body.appendChild(svg);
    });
    const leg = [{ name: tx(p.range_label || "viz.predicted"), mark: "rect", cls: "c-1" }];
    if (anyLim) leg.push({ name: tx("viz.allowed"), mark: "rect", cls: "viz-bar-track" });
    if (items.some((it) => isNum(it.unc))) leg.push({ name: tx("viz.uncertainty"), cls: "viz-leader", w: 1.5 });
    if (items.some((it) => isNum(it.ref_lo))) leg.push({ name: tx("viz.example"), cls: "c-other", dash: "3 2" });
    if (items.some((it) => isNum(it.mark_lo))) leg.push({ name: tx(p.mark_label || "viz.mark"), cls: "viz-mark", w: 3 });
    legend(s, leg);
    const head = [tx("viz.item"), tx(p.range_label || "viz.predicted") + (p.unit ? " (" + p.unit + ")" : "")];
    if (anyLim) head.push(tx("viz.allowed") + (p.unit ? " (" + p.unit + ")" : ""));
    head.push(tx("viz.margin"), tx("viz.status"));
    tableTwin(s, tx, title, head, items.map((it) => {
      const r = [tx(it.name), fmt(it.lo) + " … " + fmt(it.hi)];
      if (anyLim) r.push(isNum(it.lim_lo) || isNum(it.lim_hi) ? fmt(it.lim_lo) + " … " + fmt(it.lim_hi) : "–");
      r.push(it.margin_text ? tx(it.margin_text) : "–", it.status ? ICON[it.status] + " " + statusWord(tx, it.status) : "–");
      return r;
    }));
    return s.fig;
  }

  /* ------------------------------------------------------------ status matrix
     {rows:[text], cols:[text], cells:[[{v, status}]], key:[{v, label, status}]} */
  function matrix(parent, p, tx) {
    const s = shell(parent, p, tx);
    const wrap = h("div", { class: "table-wrap", role: "region", tabindex: "0", "aria-label": tx(p.title) });
    const tbl = h("table", { class: "viz-matrix" });
    tbl.appendChild(h("caption", { class: "visually-hidden" }, tx(p.title)));
    const thead = h("thead"), tr = h("tr");
    tr.appendChild(h("th", { scope: "col" }, tx(p.corner || "viz.item")));
    (p.cols || []).forEach((c) => tr.appendChild(h("th", { scope: "col" }, tx(c))));
    thead.appendChild(tr); tbl.appendChild(thead);
    const tb = h("tbody");
    (p.rows || []).forEach((rname, i) => {
      const row = h("tr");
      row.appendChild(h("th", { scope: "row" }, tx(rname)));
      ((p.cells || [])[i] || []).forEach((c) => {
        const td = h("td", { class: "cell " + (c && c.status ? "m-" + c.status : "") });
        if (c && (c.v || c.status)) {
          const sp = h("span", { class: "outcome " + (c.status === "info" || !c.status ? "busy" : c.status) });
          if (c.status) sp.appendChild(h("span", { class: "icon", "aria-hidden": "true" }, ICON[c.status] || ""));
          sp.appendChild(h("span", {}, c.v ? tx(c.v) : statusWord(tx, c.status)));
          td.appendChild(sp);
        }
        row.appendChild(td);
      });
      tb.appendChild(row);
    });
    tbl.appendChild(tb); wrap.appendChild(tbl);
    s.body.appendChild(wrap);
    if (p.key && p.key.length) {
      const ul = h("ul", { class: "viz-legend" });
      p.key.forEach((k) => { const li = h("li"); li.appendChild(h("strong", {}, tx(k.v))); li.appendChild(document.createTextNode(" " + tx(k.label))); ul.appendChild(li); });
      s.fig.insertBefore(ul, s.tip);
    }
    return s.fig;
  }

  /* ------------------------------------------------------------ gantt / sequence
     {unit, items:[{name, start, end, status, lane}], x:{label}} */
  function gantt(parent, p, tx) {
    const s = shell(parent, p, tx);
    const items = (p.items || []).filter((it) => isNum(it.start) && isNum(it.end));
    const lanes = [];
    items.forEach((it) => { const l = tx(it.lane || it.name); if (lanes.indexOf(l) < 0) lanes.push(l); });
    const e = extent([].concat(items.map((i) => i.start), items.map((i) => i.end), (p.vlines || []).map((l) => l.x)), "linear") || [0, 1];
    const d = [Math.min(0, e[0]), e[1]];
    const title = tx(p.title), xTitle = axisLabel(tx, p.x || { label: "viz.time", unit: p.unit });
    const desc = tx({ k: "viz.desc.gantt", kw: { n: items.length, x: xTitle } }) + " " + items.map((it) => tx(it.name) + " " + fmt(it.start) + "–" + fmt(it.end) + (it.status ? " " + statusWord(tx, it.status) : "")).join("; ") + ".";
    responsive(s, (W) => {
      const narrow = W < 520;
      const nameW = narrow ? 0 : Math.min(200, Math.max(90, W * 0.25));
      const rowH = narrow ? 42 : 26, barH = 14;
      const m = { l: narrow ? 8 : nameW + 12, r: 16, t: 8, b: 40 };
      const H = m.t + m.b + rowH * lanes.length;
      const X = scale("linear", d[0], d[1], m.l, W - m.r);
      const svg = svgRoot(s, W, H, title, desc);
      const grid = el("g", { class: "viz-grid", "aria-hidden": "true" }, svg);
      const ax = el("g", { class: "viz-axis", "aria-hidden": "true" }, svg);
      ticks("linear", d[0], d[1], narrow ? 4 : 8).forEach((v) => {
        el("line", { x1: X(v), x2: X(v), y1: m.t, y2: H - m.b }, grid);
        svgText(ax, X(v), H - m.b + 16, fmt(v), { "text-anchor": "middle", class: "tick" });
      });
      svgText(ax, (m.l + W - m.r) / 2, H - 6, xTitle, { "text-anchor": "middle", class: "axis-title" });
      (p.vlines || []).forEach((l) => {
        if (!isNum(l.x) || l.x < d[0] || l.x > d[1] * 1.0001) return;
        el("line", { class: "viz-limit", x1: X(l.x), x2: X(l.x), y1: m.t, y2: H - m.b }, svg);
        svgText(svg, Math.min(X(l.x) + 4, W - 80), m.t + 10, tx(l.label), { class: "viz-limit-text" });
      });
      lanes.forEach((l, i) => { if (narrow) svgText(svg, m.l, m.t + i * rowH + 12, l, { class: "strong" }); else svgText(svg, nameW + 4, m.t + i * rowH + rowH / 2 + 4, l.length > 28 ? l.slice(0, 27) + "…" : l, { "text-anchor": "end" }); });
      items.forEach((it) => {
        const i = lanes.indexOf(tx(it.lane || it.name));
        const y = m.t + i * rowH + (narrow ? 20 : (rowH - barH) / 2);
        const cls = it.status === "fail" ? "st-fail" : it.status === "pass" ? "c-1" : it.status === "warn" ? "st-warn" : "c-other";
        const g = el("g", { class: "viz-item", tabindex: "0", role: "img", "aria-label": tx(it.name) + ": " + fmt(it.start) + "–" + fmt(it.end) + (p.unit ? " " + p.unit : "") + (it.status ? ", " + statusWord(tx, it.status) : "") }, svg);
        const w = Math.max(3, X(it.end) - X(it.start));
        el("rect", { class: "viz-bar " + cls, x: X(it.start), y: y, width: w, height: barH, rx: 3 }, g);
        if (it.status && it.status !== "info" && w > 16) svgText(g, X(it.start) + 4, y + barH - 3, ICON[it.status], { class: "viz-icon on-dark" });
        el("rect", { class: "viz-focus", x: X(it.start) - 2, y: y - 2, width: w + 4, height: barH + 4, rx: 3, fill: "none" }, g);
        const on = () => { const pos = figPos(s, svg, X(it.start), y); showTip(s, pos[0], pos[1], tx(it.name), [{ value: fmt(it.start) + "–" + fmt(it.end) + (p.unit ? " " + p.unit : ""), name: it.status ? statusWord(tx, it.status) : "" }]); };
        g.addEventListener("pointerenter", on); g.addEventListener("focus", on);
        g.addEventListener("pointerleave", () => hideTip(s)); g.addEventListener("blur", () => hideTip(s));
      });
      s.body.appendChild(svg);
    });
    const st = {};
    items.forEach((it) => { if (it.status) st[it.status] = true; });
    const sl = p.status_labels || {};
    legend(s, Object.keys(st).map((k) => ({ name: ICON[k] + " " + (sl[k] ? tx(sl[k]) : statusWord(tx, k)), mark: "rect", cls: k === "fail" ? "st-fail" : k === "pass" ? "c-1" : k === "warn" ? "st-warn" : "c-other" }))
      .concat((p.vlines || []).length ? [{ name: tx(p.vlines[0].label), cls: "viz-limit", dash: DASH.limit, w: 1.5 }] : []));
    tableTwin(s, tx, title, [tx("viz.item"), tx("viz.start"), tx("viz.end"), tx("viz.status")], items.map((it) => [tx(it.name), fmt(it.start), fmt(it.end), it.status ? ICON[it.status] + " " + statusWord(tx, it.status) : "–"]));
    return s.fig;
  }

  /* ------------------------------------------------------------ temperature colour */
  function tempClass(v, mid, step) {
    if (!isNum(v)) return "t-0";
    const k = (v - mid) / step;
    if (k <= -2.5) return "t-c3"; if (k <= -1.5) return "t-c2"; if (k <= -0.5) return "t-c1";
    if (k < 0.5) return "t-0"; if (k < 1.5) return "t-h1"; if (k < 2.5) return "t-h2"; return "t-h3";
  }
  const DARK_FILL = { "t-c3": true, "t-c2": true, "t-h2": true, "t-h3": true };
  function onFill(cls) {
    const dark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    let isDark = !!DARK_FILL[cls];
    if (dark && (cls === "t-c3" || cls === "t-h3")) isDark = false;
    if (dark && (cls === "t-c1" || cls === "t-h1" || cls === "t-0")) isDark = true;
    return isDark ? "on-dark" : "on-light";
  }
  function scaleLegend(s, tx, mid, step, unit) {
    const div = h("div", { class: "viz-scale" });
    div.appendChild(h("span", {}, tx("viz.colder")));
    const sw = el("svg", { viewBox: "0 0 140 12", "aria-hidden": "true" });
    ["t-c3", "t-c2", "t-c1", "t-0", "t-h1", "t-h2", "t-h3"].forEach((c, i) => el("rect", { x: i * 20, y: 0, width: 18, height: 12, rx: 2, class: c }, sw));
    div.appendChild(sw);
    div.appendChild(h("span", {}, tx("viz.hotter")));
    div.appendChild(h("span", { class: "note" }, tx({ k: "viz.temp_scale", kw: { mid: fmt(mid), step: fmt(step), u: unit } })));
    s.fig.insertBefore(div, s.tip);
  }

  /* ------------------------------------------------------------ thermal node layout
     {layout:"thermal", unit:"°C", nodes:[{id, name, value, lo, hi, status}], mid, step} */
  function network(parent, p, tx) {
    const s = shell(parent, p, tx);
    const nodes = p.nodes || [];
    const mid = isNum(p.mid) ? p.mid : 15, step = isNum(p.step) ? p.step : 15;
    const title = tx(p.title);
    const desc = tx({ k: "viz.desc.network", kw: { n: nodes.length } }) + " " + nodes.map((n) => n.name + " " + fmt(n.value) + " " + (p.unit || "") + (n.status && n.status !== "info" ? " " + statusWord(tx, n.status) : "")).join("; ") + ".";
    const by = {};
    nodes.forEach((n) => { by[n.id] = n; });
    responsive(s, (W) => {
      // the wide layout needs about 380 px of body between the wings; below that (a half-width compare
      // column) the stacked layout keeps the inner units readable
      const narrow = W < 680;
      const Hh = narrow ? 420 : 340;
      const svg = svgRoot(s, W, Hh, title, desc);
      // layout: wings left and right, six panels around a body box, internal units inside
      const bw = narrow ? W - 40 : Math.min(420, W - 300), bh = narrow ? 250 : 220;
      const bx = (W - bw) / 2, byy = narrow ? 70 : 60;
      el("rect", { class: "viz-body-outline", x: bx, y: byy, width: bw, height: bh, rx: 6 }, svg);
      const placed = [], centre = {};
      const linkLayer = el("g", { class: "viz-links", "aria-hidden": "true" }, svg);
      const box = (n, x, y, w, hh) => {
        if (!n) return;
        centre[n.id] = [x + w / 2, y + hh / 2];
        const cls = tempClass(n.value, mid, step);
        const g = el("g", { class: "viz-item", tabindex: "0", role: "img", "aria-label": n.name + ": " + fmt(n.value) + " " + (p.unit || "") +
          (isNum(n.lo) ? ", " + tx("viz.range") + " " + fmt(n.lo) + " … " + fmt(n.hi) : "") + (n.status && n.status !== "info" ? ", " + statusWord(tx, n.status) : "") }, svg);
        el("rect", { class: "viz-node-box " + cls, x: x, y: y, width: w, height: hh, rx: 4 }, g);
        const fc = onFill(cls);
        const nm = n.short || n.name;
        svgText(g, x + w / 2, y + hh / 2 - 3, nm.length > Math.floor(w / 6.8) ? nm.slice(0, Math.floor(w / 6.8) - 1) + "…" : nm, { "text-anchor": "middle", class: fc });
        svgText(g, x + w / 2, y + hh / 2 + 12, (n.status === "fail" ? "✗ " : "") + fmt(n.value, { digits: 0 }) + " " + (p.unit || ""), { "text-anchor": "middle", class: fc + " strong" });
        el("rect", { class: "viz-focus", x: x - 2, y: y - 2, width: w + 4, height: hh + 4, rx: 5, fill: "none" }, g);
        const rows = [{ value: fmt(n.value) + " " + (p.unit || ""), name: tx(p.value_label || "viz.mean") }];
        if (isNum(n.lo)) rows.push({ value: fmt(n.lo) + " … " + fmt(n.hi) + " " + (p.unit || ""), name: tx("viz.range") });
        if (isNum(n.lim_lo) || isNum(n.lim_hi)) rows.push({ value: fmt(n.lim_lo) + " … " + fmt(n.lim_hi), name: tx("viz.allowed") });
        if (n.status && n.status !== "info") rows.push({ value: ICON[n.status], name: statusWord(tx, n.status) });
        const on = () => { const pos = figPos(s, svg, x, y); showTip(s, pos[0], pos[1], n.name, rows); };
        g.addEventListener("pointerenter", on); g.addEventListener("focus", on);
        g.addEventListener("pointerleave", () => hideTip(s)); g.addEventListener("blur", () => hideTip(s));
        placed.push(n.id);
      };
      const pw = narrow ? 70 : 84, ph = 34;
      box(by.panel_pz, bx + bw / 2 - pw / 2, byy - ph / 2, pw, ph);               // +Z top
      box(by.panel_mz, bx + bw / 2 - pw / 2, byy + bh - ph / 2, pw, ph);          // -Z bottom
      box(by.panel_px, bx + 8, byy + 8, pw, ph);                                  // +X, -X corners inside
      box(by.panel_mx, bx + bw - pw - 8, byy + 8, pw, ph);
      box(by.panel_py, bx - pw / 2, byy + bh / 2 - ph / 2, pw, ph);               // +Y left edge
      box(by.panel_my, bx + bw - pw / 2, byy + bh / 2 - ph / 2, pw, ph);          // -Y right edge
      if (!narrow) {
        const ww = Math.min(110, bx - pw / 2 - 20);
        if (by.wing_py) el("line", { x1: 8 + ww, x2: bx - pw / 2, y1: byy + bh / 2, y2: byy + bh / 2, class: "viz-body-outline" }, svg);
        if (by.wing_my) el("line", { x1: bx + bw + pw / 2, x2: W - 8 - ww, y1: byy + bh / 2, y2: byy + bh / 2, class: "viz-body-outline" }, svg);
        box(by.wing_py, 8, byy + bh / 2 - 60, Math.min(110, bx - pw / 2 - 20), 120);
        box(by.wing_my, W - 8 - Math.min(110, bx - pw / 2 - 20), byy + bh / 2 - 60, Math.min(110, bx - pw / 2 - 20), 120);
      } else {
        box(by.wing_py, 8, byy - 62, (W - 24) / 2, 30);
        box(by.wing_my, W / 2 + 4, byy - 62, (W - 24) / 2, 30);
      }
      const inner = nodes.filter((n) => placed.indexOf(n.id) < 0 && centre[n.id] === undefined);
      const cols = narrow ? 2 : 3, gap = 8;
      const iw = (bw - 2 * pw - 2 * gap - (cols - 1) * gap) / cols;
      const innerW = narrow ? (bw - 3 * gap - 60) / 2 : iw;
      const x0 = narrow ? bx + 30 + gap : bx + pw / 2 + pw / 2 + gap + 4;
      const rowsN = Math.ceil(inner.length / cols);
      const ih = Math.min(40, (bh - 2 * ph - (rowsN + 1) * gap) / Math.max(1, rowsN));
      inner.forEach((n, k) => {
        const c = k % cols, r = Math.floor(k / cols);
        box(n, x0 + c * (innerW + gap), byy + ph + gap + r * (ih + gap) + (narrow ? 12 : -4), innerW, ih);
      });
      // the network's links behind the nodes: conductive solid, radiative dashed, width by conductance
      const gs = (p.links || []).map((l) => l[2]).filter((g) => isNum(g) && g > 0);
      const gmax = Math.max.apply(null, gs.concat([1e-9])), gmin = Math.min.apply(null, gs.concat([gmax]));
      (p.links || []).forEach((l) => {
        const a = centre[l[0]], b = centre[l[1]];
        if (!a || !b) return;
        const wdt = gmax > gmin ? 1 + 3 * Math.log(l[2] / gmin) / Math.log(gmax / gmin) : 2;
        el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: "viz-link" + (l[3] === "rad" ? " rad" : ""), "stroke-width": wdt.toFixed(2) }, linkLayer);
      });
      s.body.appendChild(svg);
    });
    scaleLegend(s, tx, mid, step, p.unit || "");
    if ((p.links || []).length) legend(s, [{ name: tx("viz.th.conductive"), cls: "viz-link", w: 2.5 }, { name: tx("viz.th.radiative"), cls: "viz-link rad", dash: "4 3", w: 2 }]);
    tableTwin(s, tx, title, [tx("viz.node"), tx(p.value_label || "viz.mean") + " (" + (p.unit || "") + ")", tx("viz.range"), tx("viz.status")],
      nodes.map((n) => [n.name, fmt(n.value), isNum(n.lo) ? fmt(n.lo) + " … " + fmt(n.hi) : "–", n.status ? ICON[n.status] + " " + statusWord(tx, n.status) : "–"]));
    if ((p.links || []).length) {
      const nm = {}; nodes.forEach((n) => { nm[n.id] = n.name; });
      tableTwin(s, tx, tx("viz.th.links"), [tx("viz.th.from"), tx("viz.th.to"), tx("viz.th.kind"), tx("viz.th.value")],
        p.links.map((l) => [nm[l[0]] || l[0], nm[l[1]] || l[1], tx(l[3] === "rad" ? "viz.th.radiative" : "viz.th.conductive"),
          fmt(l[2]) + (l[3] === "rad" ? " m²" : " W/K")]), null, tx("viz.th.links"));
    }
    return s.fig;
  }

  /* ------------------------------------------------------------ cube net (per-face values)
     {unit, faces:{px,mx,py,my,pz,mz:{value,label}}, scale:"sequential"} */
  function cubenet(parent, p, tx) {
    const s = shell(parent, p, tx);
    const order = ["pz", "my", "px", "py", "mx", "mz"];
    const f = p.faces || {};
    const vals = order.map((k) => f[k] && f[k].value).filter(isNum);
    const lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals);
    const seq = (v) => "s-" + (hi > lo ? Math.min(5, 1 + Math.floor((v - lo) / (hi - lo) * 4.999)) : 3);
    const title = tx(p.title);
    const desc = tx({ k: "viz.desc.cubenet", kw: {} }) + " " + order.filter((k) => f[k]).map((k) => (f[k].label || k) + " " + fmt(f[k].value) + " " + (p.unit || "")).join("; ") + ".";
    responsive(s, (W) => {
      const cell = Math.min(110, (W - 20) / 4), Hh = cell * 3 + 20;
      const svg = svgRoot(s, W, Hh, title, desc);
      const x0 = (W - 4 * cell) / 2;
      const pos = { pz: [1, 0], my: [0, 1], px: [1, 1], py: [2, 1], mx: [3, 1], mz: [1, 2] };
      order.forEach((k) => {
        if (!f[k]) return;
        const [c, r] = pos[k], x = x0 + c * cell, y = 10 + r * cell;
        const cls = seq(f[k].value);
        const g = el("g", { class: "viz-item", tabindex: "0", role: "img", "aria-label": (f[k].label || k) + ": " + fmt(f[k].value) + " " + (p.unit || "") }, svg);
        el("rect", { class: "viz-node-box " + cls, x: x + 1, y: y + 1, width: cell - 2, height: cell - 2, rx: 3 }, g);
        const fc = (cls === "s-1" || cls === "s-2") ? "on-light" : "on-dark";
        svgText(g, x + cell / 2, y + cell / 2 - 4, f[k].label || k, { "text-anchor": "middle", class: fc });
        svgText(g, x + cell / 2, y + cell / 2 + 14, fmt(f[k].value), { "text-anchor": "middle", class: fc + " strong" });
        el("rect", { class: "viz-focus", x: x, y: y, width: cell, height: cell, rx: 4, fill: "none" }, g);
      });
      s.body.appendChild(svg);
    });
    tableTwin(s, tx, title, [tx("viz.face"), tx("viz.value") + (p.unit ? " (" + p.unit + ")" : "")], order.filter((k) => f[k]).map((k) => [f[k].label || k, fmt(f[k].value)]));
    return s.fig;
  }

  /* ------------------------------------------------------------ orbit sketch (input preview)
     {alt_km, inc_deg, beta_deg, ecl_frac} */
  function orbit(parent, p, tx) {
    const s = shell(parent, p, tx);
    const Re = 6371, a = Re + (isNum(p.alt_km) ? p.alt_km : 500);
    const beta = isNum(p.beta_deg) ? p.beta_deg : 0, inc = isNum(p.inc_deg) ? p.inc_deg : null;
    const ecl = Math.abs(beta) < 90 ? Math.max(0, (1 / Math.PI) * Math.acos(Math.min(1, Math.sqrt(Math.max(0, a * a - Re * Re)) / (a * Math.cos(beta * Math.PI / 180))))) : 0;
    const eclFrac = isNum(p.ecl_frac) ? p.ecl_frac : ecl;
    const period = 2 * Math.PI * Math.sqrt(Math.pow(a * 1e3, 3) / 3.986004418e14) / 60;
    const title = tx(p.title || "viz.orbit");
    const desc = tx({ k: "viz.desc.orbit", kw: { alt: fmt(a - Re), period: fmt(period), ecl: fmt(eclFrac * 100), beta: fmt(beta) } });
    responsive(s, (W) => {
      const Hh = Math.min(260, W * 0.6);
      const svg = svgRoot(s, W, Hh, title, desc);
      const cx = W * 0.38, cy = Hh / 2, R = Hh * 0.27, ro = R * a / Re;
      const sx = ro, sy = ro * Math.max(0.12, Math.abs(Math.cos(beta * Math.PI / 180)) * 0.35 + 0.1);
      // sun arrow on the right
      el("line", { x1: W - 30, x2: cx + ro + 30, y1: cy, y2: cy, class: "viz-leader", "stroke-width": 1.5, "marker-end": "" }, svg);
      svgText(svg, W - 30, cy - 8, "☀ " + tx("viz.sun"), { "text-anchor": "end" });
      // shadow cylinder behind Earth
      el("rect", { x: cx - ro - 20, y: cy - R, width: ro + 20, height: 2 * R, fill: `url(#${s.id}-hatch)` }, svg);
      el("circle", { cx: cx, cy: cy, r: R, class: "viz-earth" }, svg);
      el("ellipse", { cx: cx, cy: cy, rx: sx, ry: sy, class: "viz-orbit" }, svg);
      // eclipse arc: the part of the orbit inside the shadow (left side)
      const half = Math.PI * eclFrac;
      const p1 = [cx - sx * Math.cos(half), cy - sy * Math.sin(half)], p2 = [cx - sx * Math.cos(half), cy + sy * Math.sin(half)];
      if (eclFrac > 0) el("path", { class: "viz-orbit-shadow", d: `M${p1[0]},${p1[1]}A${sx},${sy} 0 0 0 ${p2[0]},${p2[1]}` }, svg);
      const tx0 = Math.min(W - 150, cx + ro + 40);
      svgText(svg, 10, 18, tx({ k: "viz.orbit_alt", kw: { alt: fmt(a - Re, { digits: 0 }) } }), { class: "strong" });
      svgText(svg, 10, 36, tx({ k: "viz.orbit_period", kw: { p: fmt(period, { digits: 1 }) } }));
      svgText(svg, 10, Hh - 28, tx({ k: "viz.orbit_beta", kw: { b: fmt(beta, { digits: 1 }) } }) + (inc !== null ? " · " + tx({ k: "viz.orbit_inc", kw: { i: fmt(inc, { digits: 1 }) } }) : ""));
      svgText(svg, 10, Hh - 10, tx({ k: "viz.orbit_ecl", kw: { e: fmt(eclFrac * 100, { digits: 1 }), m: fmt(eclFrac * period, { digits: 1 }) } }), { class: "strong" });
      void tx0;
      s.body.appendChild(svg);
    });
    legend(s, [{ name: tx("viz.orbit_path"), cls: "c-1" }, { name: tx("viz.eclipse"), cls: "viz-mark", dash: "2 3", w: 4 }]);
    return s.fig;
  }

  /* ------------------------------------------------------------ PCB stack-up cross-section
     {layers:[{name, kind:"copper"|"prepreg"|"core"|..., um, role, net}]} : drawn to scale, with a
     minimum height so thin copper stays visible; copper hatched, dielectric plain. */
  function stackup(parent, p, tx) {
    const s = shell(parent, p, tx);
    const layers = (p.layers || []).filter((l) => isNum(l.um));
    const total = layers.reduce((a, l) => a + l.um, 0);
    const title = tx(p.title);
    const desc = tx({ k: "viz.desc.stackup", kw: { n: layers.length, t: fmt(total / 1000) } }) + " " + layers.map((l) => l.name + " " + l.kind + " " + fmt(l.um) + " µm").join("; ") + ".";
    responsive(s, (W) => {
      const scaleH = 300 / (total || 1);
      const hs = layers.map((l) => Math.max(l.kind === "copper" ? 12 : 16, l.um * scaleH));
      const H = hs.reduce((a, b) => a + b, 0) + 24;
      const svg = svgRoot(s, W, H, title, desc);
      const x0 = W < 520 ? 44 : 90, w = W < 520 ? W * 0.34 : Math.min(300, W * 0.36);
      let y = 12;
      layers.forEach((l, i) => {
        const hh = hs[i], cu = l.kind === "copper";
        const g = el("g", { class: "viz-item", tabindex: "0", role: "img", "aria-label": l.name + ", " + l.kind + ", " + fmt(l.um) + " µm" + (l.role ? ", " + l.role : "") + (l.net ? ", " + l.net : "") }, svg);
        el("rect", { x: x0, y: y + 1, width: w, height: Math.max(2, hh - 2), class: cu ? "viz-cu" : "viz-dielectric", rx: 1 }, g);
        if (cu) el("rect", { x: x0, y: y + 1, width: w, height: Math.max(2, hh - 2), fill: `url(#${s.id}-hatch)` }, g);
        svgText(g, x0 - 6, y + hh / 2 + 4, l.name, { "text-anchor": "end", class: cu ? "strong" : "" });
        svgText(g, x0 + w + 8, y + hh / 2 + 4, fmt(l.um) + " µm · " + (cu ? tx("viz.pc.copper") : l.kind) + (l.role && W >= 520 ? " · " + l.role : "") + (l.net && W >= 520 ? " · " + l.net : ""), { class: "tick" });
        el("rect", { class: "viz-focus", x: x0 - 2, y: y, width: w + 4, height: hh, rx: 2, fill: "none" }, g);
        y += hh;
      });
      s.body.appendChild(svg);
    });
    legend(s, [{ name: tx("viz.pc.copper"), mark: "rect", cls: "viz-cu" }, { name: tx("viz.pc.dielectric"), mark: "rect", cls: "viz-dielectric" }]);
    tableTwin(s, tx, title, [tx("viz.pc.layer"), tx("viz.pc.kind"), tx("viz.pc.thickness") + " (µm)", tx("viz.pc.role")],
      layers.map((l) => [l.name, l.kind, fmt(l.um), [l.role, l.net].filter(Boolean).join(" · ") || "–"]));
    return s.fig;
  }

  /* ------------------------------------------------------------ layered node-link diagram
     {nodes:[{id, name, sub, layer, shape:"box"|"and"|"or"|"vote"|"event"|"source"|"load", status, tip:[[name,value]]}],
      edges:[{from, to, label, dash}], direction:"down"|"right", key:[{shape, label}], node_label, link_label}
     Fault trees (gates drawn with their symbol and named), power trees, wiring diagrams, trace graphs. */
  function graph(parent, p, tx) {
    const s = shell(parent, p, tx);
    const nodes = (p.nodes || []).slice(), edges = (p.edges || []).filter((e) => e && e.from !== undefined && e.to !== undefined);
    const by = {};
    nodes.forEach((n) => { by[n.id] = n; n._name = tx(n.name); n._sub = n.sub ? tx(n.sub) : ""; });
    // layers: given, or the longest path from a node with no incoming edge
    const inc = {}; edges.forEach((e) => { (inc[e.to] = inc[e.to] || []).push(e.from); });
    const memo = {};
    const depth = (id, seen) => {
      if (memo[id] !== undefined) return memo[id];
      if (seen[id]) return 0;
      seen[id] = true;
      const ps = (inc[id] || []).filter((q) => by[q]);
      const d = ps.length ? 1 + Math.max.apply(null, ps.map((q) => depth(q, seen))) : 0;
      memo[id] = d; return d;
    };
    nodes.forEach((n) => { n._layer = isNum(n.layer) ? n.layer : depth(n.id, {}); });
    const nl = Math.max.apply(null, [0].concat(nodes.map((n) => n._layer))) + 1;
    const layers = []; for (let i = 0; i < nl; i++) layers.push([]);
    nodes.forEach((n) => layers[n._layer].push(n));
    // order each layer by the mean position of its parents (one sweep down)
    for (let i = 1; i < nl; i++) {
      const pos = {}; layers[i - 1].forEach((n, k) => { pos[n.id] = k; });
      layers[i].forEach((n, k) => { const ps = (inc[n.id] || []).filter((q) => pos[q] !== undefined); n._bar = ps.length ? ps.reduce((a, q) => a + pos[q], 0) / ps.length : k + 1000; });
      layers[i].sort((a, b) => a._bar - b._bar);
    }
    const title = tx(p.title);
    const desc = tx({ k: "viz.desc.graph", kw: { n: nodes.length, m: edges.length } }) + " " + nodes.map((n) => n._name + (n._sub ? " (" + n._sub + ")" : "") +
      (n.status && n.status !== "info" ? " " + statusWord(tx, n.status) : "") + ((inc[n.id] || []).length ? " ← " + inc[n.id].map((q) => by[q] ? by[q]._name : q).join(", ") : "")).join("; ") + ".";
    const right = p.direction === "right";
    responsive(s, (W) => {
      const narrow = W < 520;
      const widest = Math.max.apply(null, layers.map((l) => l.length));
      const gx = narrow ? 10 : 18, gy = right ? 14 : 46, nh = 42;
      // a wide layer narrows the boxes first (down to 112 px); what still does not fit scrolls sideways
      const nw = narrow ? 104 : (right ? 150 : Math.max(112, Math.min(150, (W - 20) / Math.max(1, widest) - gx)));
      let Wd, Hd;
      if (right) { Wd = Math.max(W, nl * (nw + 56) + 20); Hd = widest * (nh + gy) + 30; }
      else { Wd = Math.max(W, widest * (nw + gx) + 20); Hd = nl * (nh + gy) + 20; }
      const svg = svgRoot(s, Wd, Hd, title, desc);
      svg.setAttribute("width", Wd); svg.style.width = Wd > W ? Wd + "px" : "100%"; svg.style.maxWidth = "none";
      s.body.classList.toggle("viz-scroll", Wd > W);          // never cut off: the wider drawing scrolls
      if (Wd > W) { s.body.setAttribute("tabindex", "0"); s.body.setAttribute("role", "region"); s.body.setAttribute("aria-label", title); }
      let hint = s.fig.querySelector(".viz-scroll-hint");
      if (Wd > W && !hint) { hint = h("p", { class: "viz-scroll-hint note" }, tx("viz.scroll_hint")); s.body.after(hint); }
      if (hint) hint.hidden = !(Wd > W);
      const at = {};
      layers.forEach((l, i) => {
        l.forEach((n, k) => {
          let x, y;
          if (right) { const span = l.length * (nh + gy); x = 10 + i * (Wd - 20 - nw) / Math.max(1, nl - 1); y = (Hd - span) / 2 + k * (nh + gy) + gy / 2; if (nl === 1) x = (Wd - nw) / 2; }
          else { const span = l.length * (nw + gx) - gx; x = (Wd - span) / 2 + k * (nw + gx); y = 10 + i * (nh + gy) + (p.gate_room ? 10 : 0); }
          at[n.id] = { x: x, y: y };
        });
      });
      const eg = el("g", { "aria-hidden": "true" }, svg);
      edges.forEach((e) => {
        const a = at[e.from], b = at[e.to];
        if (!a || !b) return;
        let d;
        if (right && Math.abs(a.x - b.x) < 1) { const x1 = a.x + nw, y1 = a.y + nh / 2, y2 = b.y + nh / 2, bx = x1 + 18 + Math.min(40, Math.abs(y2 - y1) / 6); d = `M${x1},${y1}C${bx},${y1} ${bx},${y2} ${x1},${y2}`; }
        else if (right) { const x1 = a.x + nw, y1 = a.y + nh / 2, x2 = b.x, y2 = b.y + nh / 2, mx = (x1 + x2) / 2; d = `M${x1},${y1}C${mx},${y1} ${mx},${y2} ${x2},${y2}`; }
        else { const x1 = a.x + nw / 2, y1 = a.y + nh, x2 = b.x + nw / 2, y2 = b.y, my = (y1 + y2) / 2; d = `M${x1},${y1}C${x1},${my} ${x2},${my} ${x2},${y2}`; }
        el("path", { d: d, class: "viz-edge" + (e.cls ? " " + e.cls : ""), "stroke-dasharray": e.dash ? "5 3" : null }, eg);
        if (e.label && !narrow) {
          const lx = right ? (a.x + nw + b.x) / 2 : (a.x + b.x + nw) / 2, ly = right ? (a.y + b.y + nh) / 2 - 4 : (a.y + nh + b.y) / 2 + 4;
          const lt = tx(e.label);
          const bg = el("rect", { class: "viz-edge-label-bg", x: lx - lt.length * 3.3 - 3, y: ly - 11, width: lt.length * 6.6 + 6, height: 15, rx: 2 }, eg);
          void bg;
          svgText(eg, lx, ly, lt, { "text-anchor": "middle", class: "tick" });
        }
      });
      nodes.forEach((n) => {
        const q = at[n.id]; if (!q) return;
        const shape = n.shape || "box";
        const g = el("g", { class: "viz-item", tabindex: "0", role: "img", "aria-label": n._name + (n._sub ? ", " + n._sub : "") +
          (shape === "and" || shape === "or" || shape === "vote" ? ", " + tx("viz.gate." + shape) : "") + (n.status && n.status !== "info" ? ", " + statusWord(tx, n.status) : "") }, svg);
        const cls = n.status === "fail" ? "viz-node st-fail-line" : n.status === "warn" ? "viz-node st-warn-line" : "viz-node" + (shape === "event" ? " viz-node-event" : "");
        if (shape === "event") el("rect", { class: cls, x: q.x, y: q.y, width: nw, height: nh, rx: nh / 2 }, g);
        else el("rect", { class: cls, x: q.x, y: q.y, width: nw, height: nh, rx: 3 }, g);
        if (shape === "and" || shape === "or" || shape === "vote") {           // gate symbol above the box, its word inside
          const cx = q.x + nw / 2, gy0 = q.y - 2;
          if (!right) {
            const gw = 18, gh = 12;
            const dsym = shape === "and" ? `M${cx - gw / 2},${gy0}V${gy0 - gh / 2}A${gw / 2},${gh / 1.2} 0 0 1 ${cx + gw / 2},${gy0 - gh / 2}V${gy0}Z`
              : `M${cx - gw / 2},${gy0}Q${cx},${gy0 - 5} ${cx + gw / 2},${gy0}Q${cx + gw / 2},${gy0 - gh * 0.7} ${cx},${gy0 - gh - 2}Q${cx - gw / 2},${gy0 - gh * 0.7} ${cx - gw / 2},${gy0}Z`;
            el("path", { d: dsym, class: "viz-gate" }, g);
          }
        }
        if (n.status === "pass" || n.status === "fail" || n.status === "warn") svgText(g, q.x + nw - 6, q.y + 14, ICON[n.status], { "text-anchor": "end", class: "viz-icon" + (n.status === "fail" ? " strong" : "") });
        const max = Math.floor((nw - 18) / 6.6);
        const nm = n._name.length > max ? n._name.slice(0, max - 1) + "…" : n._name;
        svgText(g, q.x + 8, q.y + 17, nm, { class: "strong" });
        const sub = (shape === "and" || shape === "or" || shape === "vote" ? tx("viz.gate." + shape) + (n._sub ? " · " : "") : "") + n._sub;
        if (sub) svgText(g, q.x + 8, q.y + 33, sub.length > max + 2 ? sub.slice(0, max + 1) + "…" : sub, { class: "tick" });
        el("rect", { class: "viz-focus", x: q.x - 3, y: q.y - 3, width: nw + 6, height: nh + 6, rx: 4, fill: "none" }, g);
        const rows = [];
        if (n._sub) rows.push({ value: n._sub, name: "" });
        (n.tip || []).forEach((r) => rows.push({ value: tx(r[1]), name: tx(r[0]) }));
        if ((inc[n.id] || []).length) rows.push({ value: inc[n.id].map((x) => by[x] ? by[x]._name : x).join(", "), name: tx(p.parent_label || "viz.from") });
        if (n.status && n.status !== "info") rows.push({ value: ICON[n.status], name: statusWord(tx, n.status) });
        const on = () => { const pos = figPos(s, svg, q.x, q.y + nh); showTip(s, pos[0], pos[1], n._name, rows); };
        g.addEventListener("pointerenter", on); g.addEventListener("focus", on);
        g.addEventListener("pointerleave", () => hideTip(s)); g.addEventListener("blur", () => hideTip(s));
      });
      const wrap = h("div", { class: "viz-scroll" });
      wrap.appendChild(svg);
      s.body.appendChild(wrap);
    });
    if (p.key && p.key.length >= 2) legend(s, p.key.map((k) => ({ name: tx(k.label), mark: k.mark || "rect", cls: k.cls || "viz-node", w: 2 })));
    tableTwin(s, tx, title, [tx(p.node_label || "viz.node"), tx("viz.detail"), tx(p.parent_label || "viz.from"), tx("viz.status")],
      nodes.map((n) => [n._name, ((n.shape === "and" || n.shape === "or" || n.shape === "vote") ? tx("viz.gate." + n.shape) + " " : "") + n._sub,
        (inc[n.id] || []).map((x) => by[x] ? by[x]._name : x).join(", ") || "–", n.status ? ICON[n.status] + " " + statusWord(tx, n.status) : "–"]));
    if (edges.some((e) => e.tip)) {
      const nm = (id) => (by[id] ? by[id]._name : id);
      tableTwin(s, tx, tx({ k: "viz.links_of", kw: { t: { raw: title } } }), [tx("viz.th.from"), tx("viz.th.to"), tx("viz.th.value"), tx("viz.detail")],
        edges.map((e) => [nm(e.from), nm(e.to), e.label ? tx(e.label) : "–", e.tip ? tx(e.tip) : "–"]), null, tx("viz.th.links"));
    }
    return s.fig;
  }

  /* ------------------------------------------------------------ message sequence (SIL test steps)
     {lanes:[left, right], steps:[{name, out, back:[text], status, note}]} : one row per step, the
     telecommand as an arrow from the left lifeline, what came back as an arrow from the right. */
  function sequence(parent, p, tx) {
    const s = shell(parent, p, tx);
    const steps = p.steps || [];
    const lanes = (p.lanes || ["viz.seq.ground", "viz.seq.space"]).map((l) => tx(l));
    const title = tx(p.title);
    const desc = tx({ k: "viz.desc.sequence", kw: { n: steps.length, a: lanes[0], b: lanes[1] } }) + " " +
      steps.map((st, i) => (i + 1) + ". " + tx(st.name) + (st.status ? " " + statusWord(tx, st.status) : "")).join("; ") + ".";
    responsive(s, (W) => {
      const narrow = W < 560;
      const rowH = narrow ? 64 : 50, top = 34;
      const xl = narrow ? 18 : Math.min(260, W * 0.3), xr = narrow ? W - 90 : W - 150;
      const H = top + steps.length * rowH + 10;
      const svg = svgRoot(s, W, H, title, desc);
      svgText(svg, xl, 16, lanes[0], { "text-anchor": narrow ? "start" : "middle", class: "strong" });
      svgText(svg, xr, 16, lanes[1], { "text-anchor": narrow ? "end" : "middle", class: "strong" });
      el("line", { x1: xl, x2: xl, y1: 22, y2: H - 4, class: "viz-lifeline" }, svg);
      el("line", { x1: xr, x2: xr, y1: 22, y2: H - 4, class: "viz-lifeline" }, svg);
      steps.forEach((st, i) => {
        const y0 = top + i * rowH;
        const g = el("g", { class: "viz-item", tabindex: "0", role: "img", "aria-label": (i + 1) + ". " + tx(st.name) + (st.out ? ", " + tx(st.out) : "") +
          ((st.back || []).length ? ", " + st.back.map((b) => tx(b)).join(", ") : "") + (st.status ? ", " + statusWord(tx, st.status) : "") }, svg);
        el("rect", { class: "viz-hit", x: 0, y: y0 - 2, width: W, height: rowH }, g);
        const nm = (i + 1) + ". " + tx(st.name);
        if (!narrow) {
          const max = Math.floor((xl - 16) / 6.6);
          const t = svgText(g, xl - 10, y0 + 14, nm.length > max ? nm.slice(0, max - 1) + "…" : nm, { "text-anchor": "end" });
          if (nm.length > max) el("title", {}, t).textContent = nm;
        } else svgText(g, xl + 4, y0 + 10, nm.length > 48 ? nm.slice(0, 47) + "…" : nm, { class: "strong" });
        const ya = y0 + (narrow ? 24 : 16), yb = y0 + (narrow ? 46 : 36);
        if (st.out) {
          el("line", { x1: xl, x2: xr - 6, y1: ya, y2: ya, class: "viz-msg" }, g);
          el("path", { d: `M${xr - 8},${ya - 4}L${xr},${ya}L${xr - 8},${ya + 4}Z`, class: "viz-msg-head" }, g);
          svgText(g, (xl + xr) / 2, ya - 3, tx(st.out), { "text-anchor": "middle", class: "tick" });
        }
        if ((st.back || []).length) {
          el("line", { x1: xr, x2: xl + 6, y1: yb, y2: yb, class: "viz-msg back" }, g);
          el("path", { d: `M${xl + 8},${yb - 4}L${xl},${yb}L${xl + 8},${yb + 4}Z`, class: "viz-msg-head" }, g);
          const bt = st.back.map((b) => tx(b)).join(" · ");
          const max = Math.floor((xr - xl - 10) / 6.4);
          svgText(g, (xl + xr) / 2, yb - 3, bt.length > max ? bt.slice(0, max - 1) + "…" : bt, { "text-anchor": "middle", class: "tick" });
        }
        if (st.status) svgText(g, W - 6, narrow ? y0 + 10 : y0 + 26, ICON[st.status] + " " + statusWord(tx, st.status), { "text-anchor": "end", class: "viz-icon" + (st.status === "fail" ? " strong" : "") });
        el("rect", { class: "viz-focus", x: 1, y: y0 - 1, width: W - 2, height: rowH - 2, rx: 3, fill: "none" }, g);
        const rows = [];
        if (st.out) rows.push({ value: tx(st.out), name: lanes[0] + " → " + lanes[1] });
        (st.back || []).forEach((b) => rows.push({ value: tx(b), name: lanes[1] + " → " + lanes[0] }));
        if (st.note) rows.push({ value: tx(st.note), name: "" });
        if (st.status) rows.push({ value: ICON[st.status], name: statusWord(tx, st.status) });
        const on = () => { const pos = figPos(s, svg, xl + 20, y0 + rowH); showTip(s, pos[0], pos[1], nm, rows); };
        g.addEventListener("pointerenter", on); g.addEventListener("focus", on);
        g.addEventListener("pointerleave", () => hideTip(s)); g.addEventListener("blur", () => hideTip(s));
      });
      s.body.appendChild(svg);
    });
    tableTwin(s, tx, title, [tx("viz.step"), lanes[0] + " → " + lanes[1], lanes[1] + " → " + lanes[0], tx("viz.status")],
      steps.map((st, i) => [(i + 1) + ". " + tx(st.name), st.out ? tx(st.out) : "–", (st.back || []).map((b) => tx(b)).join("; ") || "–",
        st.status ? ICON[st.status] + " " + statusWord(tx, st.status) : "–"]));
    return s.fig;
  }

  /* ------------------------------------------------------------ plan view to scale
     {unit:"mm", x:{label}, y:{label}, rects:[{x0,x1,y0,y1,label,role:"allowed"|"body"|"swath"|"keep"}],
      points:[{x,y,label,status}], arrows:[{x0,y0,x1,y1,label}]} : the allowed box, the outline and the
      measured point, drawn with equal scales on both axes. */
  function plan(parent, p, tx) {
    const s = shell(parent, p, tx);
    const rects = p.rects || [], pts = (p.points || []).filter((q) => isNum(q.x) && isNum(q.y)), arrows = p.arrows || [];
    const xs = [], ys = [];
    rects.forEach((r) => { xs.push(r.x0, r.x1); ys.push(r.y0, r.y1); });
    pts.forEach((q) => { xs.push(q.x); ys.push(q.y); });
    arrows.forEach((a) => { xs.push(a.x0, a.x1); ys.push(a.y0, a.y1); });
    const xe = extent(xs, "linear") || [0, 1], ye = extent(ys, "linear") || [0, 1];
    const padx = (xe[1] - xe[0]) * 0.08 || 1, pady = (ye[1] - ye[0]) * 0.08 || 1;
    const xd = [xe[0] - padx, xe[1] + padx], yd = [ye[0] - pady, ye[1] + pady];
    const title = tx(p.title), u = p.unit || "";
    const xTitle = axisLabel(tx, p.x || { label: "x", unit: u }), yTitle = axisLabel(tx, p.y || { label: "y", unit: u });
    const desc = tx({ k: "viz.desc.plan", kw: { x: xTitle, y: yTitle } }) + " " + rects.map((r) => tx(r.label) + " " + fmt(r.x0) + "…" + fmt(r.x1) + " × " + fmt(r.y0) + "…" + fmt(r.y1) + " " + u).join("; ") +
      (pts.length ? "; " + pts.map((q) => tx(q.label) + " (" + fmt(q.x) + ", " + fmt(q.y) + ") " + u + (q.status ? " " + statusWord(tx, q.status) : "")).join("; ") : "") + ".";
    responsive(s, (W) => {
      const m = { l: 56, r: 16, t: 14, b: 44 };
      const pw = W - m.l - m.r;
      const k = pw / (xd[1] - xd[0]);
      let ph = (yd[1] - yd[0]) * k;
      let kk = k;
      if (ph > 420) { kk = 420 / (yd[1] - yd[0]); ph = 420; }
      const H = Math.round(ph + m.t + m.b);
      const x0 = m.l + (pw - (xd[1] - xd[0]) * kk) / 2;
      const X = (v) => x0 + (v - xd[0]) * kk, Y = (v) => m.t + ph - (v - yd[0]) * kk;
      const svg = svgRoot(s, W, H, title, desc);
      const grid = el("g", { class: "viz-grid", "aria-hidden": "true" }, svg);
      const ax = el("g", { class: "viz-axis", "aria-hidden": "true" }, svg);
      ticks("linear", xd[0], xd[1], W < 520 ? 4 : 7).forEach((v) => { el("line", { x1: X(v), x2: X(v), y1: m.t, y2: m.t + ph }, grid); svgText(ax, X(v), m.t + ph + 16, fmt(v), { "text-anchor": "middle", class: "tick" }); });
      ticks("linear", yd[0], yd[1], 5).forEach((v) => { el("line", { x1: X(xd[0]), x2: X(xd[1]), y1: Y(v), y2: Y(v) }, grid); svgText(ax, X(xd[0]) - 6, Y(v) + 4, fmt(v), { "text-anchor": "end", class: "tick" }); });
      svgText(ax, (X(xd[0]) + X(xd[1])) / 2, H - 6, xTitle, { "text-anchor": "middle", class: "axis-title" });
      const yx = Math.max(12, X(xd[0]) - 44), ymid = (m.t + m.t + ph) / 2;
      svgText(ax, yx, ymid, yTitle, { "text-anchor": "middle", class: "axis-title", transform: `rotate(-90 ${yx} ${ymid})` });
      rects.forEach((r) => {
        const cls = { allowed: "viz-allowed", body: "viz-body-rect", swath: "viz-swath", keep: "viz-keep" }[r.role] || "viz-body-rect";
        el("rect", { class: cls, x: X(Math.min(r.x0, r.x1)), y: Y(Math.max(r.y0, r.y1)), width: Math.abs(X(r.x1) - X(r.x0)), height: Math.abs(Y(r.y0) - Y(r.y1)) }, svg);
        if (r.label) {
          if (r.role === "allowed")              // bottom right inside the box, clear of the outline's label at top left
            svgText(svg, X(Math.max(r.x0, r.x1)) - 4, Y(Math.min(r.y0, r.y1)) - 6, tx(r.label), { class: "viz-limit-text", "text-anchor": "end" });
          else svgText(svg, X(Math.min(r.x0, r.x1)) + 4, Y(Math.max(r.y0, r.y1)) + 14, tx(r.label), { class: "tick" });
        }
      });
      arrows.forEach((a) => {
        el("line", { x1: X(a.x0), y1: Y(a.y0), x2: X(a.x1), y2: Y(a.y1), class: "viz-msg" }, svg);
        if (a.label) svgText(svg, (X(a.x0) + X(a.x1)) / 2, (Y(a.y0) + Y(a.y1)) / 2 - 5, tx(a.label), { "text-anchor": "middle", class: "tick" });
      });
      const placed = [];          // label boxes already drawn: points close together get stacked labels
      pts.forEach((q) => {
        const g = el("g", { class: "viz-item", tabindex: "0", role: "img", "aria-label": tx(q.label) + ": " + fmt(q.x) + ", " + fmt(q.y) + " " + u + (q.status ? ", " + statusWord(tx, q.status) : "") }, svg);
        el("circle", { cx: X(q.x), cy: Y(q.y), r: 12, class: "viz-hit" }, g);
        el("circle", { cx: X(q.x), cy: Y(q.y), r: 5, class: "viz-dot " + (q.status === "fail" ? "st-fail" : "c-1") }, g);
        const rt = X(q.x) > W * 0.7;
        const label = (q.status && q.status !== "info" ? ICON[q.status] + " " : "") + tx(q.label);
        const lw = 7 * label.length, lx = X(q.x) + (rt ? -9 : 9);
        const box = (y) => ({ x0: rt ? lx - lw : lx, x1: rt ? lx : lx + lw, y0: y - 12, y1: y + 3 });
        let ly = Y(q.y) - 8;
        const hits = (b) => placed.some((o) => b.x0 < o.x1 && o.x0 < b.x1 && b.y0 < o.y1 && o.y0 < b.y1);
        while (hits(box(ly)) && ly < H) ly += 16;
        placed.push(box(ly));
        if (ly !== Y(q.y) - 8) el("line", { x1: X(q.x) + (rt ? -4 : 4), y1: Y(q.y), x2: lx + (rt ? 2 : -2), y2: ly - 4, class: "viz-leader" }, g);
        svgText(g, lx, ly, label, { class: "strong", "text-anchor": rt ? "end" : "start" });
        el("circle", { cx: X(q.x), cy: Y(q.y), r: 9, class: "viz-focus", fill: "none" }, g);
        const on = () => { const pos = figPos(s, svg, X(q.x), Y(q.y)); showTip(s, pos[0], pos[1], tx(q.label), [{ value: "(" + fmt(q.x) + ", " + fmt(q.y) + ") " + u, name: "" }].concat(q.status ? [{ value: ICON[q.status], name: statusWord(tx, q.status) }] : [])); };
        g.addEventListener("pointerenter", on); g.addEventListener("focus", on);
        g.addEventListener("pointerleave", () => hideTip(s)); g.addEventListener("blur", () => hideTip(s));
      });
      s.body.appendChild(svg);
    });
    const leg = [];
    const seen = {};
    rects.forEach((r) => { const role = r.role || "body"; if (!seen[role]) { seen[role] = true; leg.push({ name: tx(r.key || ("viz.plan." + role)), mark: "rect", cls: { allowed: "viz-allowed", body: "viz-body-rect", swath: "viz-swath", keep: "viz-keep" }[role] || "viz-body-rect" }); } });
    if (pts.length) leg.push({ name: tx(p.point_label || "viz.plan.point"), mark: "rect", cls: "c-1" });
    legend(s, leg);
    tableTwin(s, tx, title, [tx("viz.item"), xTitle, yTitle],
      rects.map((r) => [tx(r.label || ("viz.plan." + (r.role || "body"))), fmt(r.x0) + " … " + fmt(r.x1), fmt(r.y0) + " … " + fmt(r.y1)])
        .concat(pts.map((q) => [tx(q.label) + (q.status ? " " + ICON[q.status] : ""), fmt(q.x), fmt(q.y)])));
    return s.fig;
  }

  /* ------------------------------------------------------------ dispatch */
  const DRAW = { line: line, bars: bars, waterfall: waterfall, stack: stack, ranges: ranges, matrix: matrix,
    gantt: gantt, network: network, cubenet: cubenet, orbit: orbit, stackup: stackup, graph: graph,
    sequence: sequence, plan: plan };

  function panel(box, p, T) {
    const tx = makeTx(T);
    const fn = DRAW[p.type];
    if (!fn) return null;
    if (typeof p.unit === "string" && p.unit.indexOf("viz.") === 0) p = Object.assign({}, p, { unit: tx(p.unit) });
    try { return fn(box, p, tx); } catch (e) {
      box.appendChild(h("p", { class: "note" }, tx("viz.draw_error") + " (" + (p.id || p.type) + ")"));
      if (window.console) console.error(e);
      return null;
    }
  }

  function render(box, viz, T) {
    if (!viz) return;
    const tx = makeTx(T);
    tiles(box, viz.verdicts, tx);
    const wrap = h("div", { class: "viz-panels" });
    box.appendChild(wrap);
    (viz.panels || []).forEach((p) => panel(wrap, p, T));
  }

  /* mine beside the worked example: line panels overlaid, other panels paired */
  function compare(box, mine, example, T, o) {
    o = o || {};
    const tx = makeTx(T);
    const mineName = o.mine || tx("viz.mine"), exName = o.example || tx("viz.example");
    box.appendChild(h("p", { class: "viz-compare-note" }, tx({ k: "viz.compare_note", kw: { mine: mineName, ex: exName } })));
    tiles(box, (mine && mine.verdicts) || [], tx, example && example.verdicts);
    const wrap = h("div", { class: "viz-panels" });
    box.appendChild(wrap);
    const exPanels = {};
    ((example && example.panels) || []).forEach((p) => { exPanels[p.id] = p; });
    ((mine && mine.panels) || []).forEach((p) => {
      const ex = exPanels[p.id];
      if (ex && p.type === "line" && !o.paired) {
        const q = JSON.parse(JSON.stringify(p));
        // at most three pairs: each of my series in its colour, the example's series of the same name in grey dashes
        const mineS = q.series.slice(0, 3), names = mineS.map((se) => tx(se.name));
        const exS = (ex.series || []).filter((se) => names.indexOf(tx(se.name)) >= 0);
        q.series = mineS.map((se, i) => Object.assign(se, { name: tx(se.name) + " · " + mineName, slot: i }));
        (exS.length ? exS : (ex.series || []).slice(0, 3)).forEach((se) => q.series.push(Object.assign({}, se, { name: tx(se.name) + " · " + exName, role: "example" })));
        if (p.series.length > 3) q.say = { k: "viz.compare_first3", kw: { n: p.series.length } };
        q.bands = p.bands; q.area = false;
        panel(wrap, q, T);
      } else if (ex && p.type === "bars" && !o.paired) {
        const q = JSON.parse(JSON.stringify(p));
        const ref = {};
        ex.items.forEach((it) => { ref[JSON.stringify(it.name)] = it.value; });
        q.items.forEach((it) => { const r = ref[JSON.stringify(it.name)]; if (isNum(r)) it.ref = r; });
        panel(wrap, q, T);
      } else if (ex) {
        const pair = h("div", { class: "viz-pair" });
        wrap.appendChild(pair);
        panel(pair, Object.assign({}, p, { who: { raw: mineName } }), T);
        panel(pair, Object.assign({}, ex, { who: { raw: exName } }), T);
      } else panel(wrap, p, T);
    });
  }

  /* input previews, drawn from the case being edited (doc = parsed YAML) */
  const PREVIEWS = {};
  function qty(v) {
    if (isNum(v)) return v;
    if (typeof v === "string") { const m = /^\s*([+-]?\d*\.?\d+(?:[eE][+-]?\d+)?)/.exec(v); return m ? parseFloat(m[1]) : null; }
    if (v && typeof v === "object" && "eosat1" in v) return null;
    return null;
  }
  function find(doc, keys) {
    let out = null;
    (function walk(o, depth) {
      if (out !== null || !o || typeof o !== "object" || depth > 4) return;
      for (const k in o) { if (keys.indexOf(k) >= 0 && qty(o[k]) !== null) { out = qty(o[k]); return; } }
      for (const k in o) walk(o[k], depth + 1);
    })(doc, 0);
    return out;
  }
  PREVIEWS.orbit = function (doc) {
    const alt = find(doc, ["altitude", "altitude_km", "alt", "alt_km", "h_km"]);
    const beta = find(doc, ["beta", "beta_deg"]);
    const inc = find(doc, ["inclination", "inclination_deg", "inc_deg"]);
    const hasOrbit = doc && doc.orbit && typeof doc.orbit === "object";
    if (alt === null && beta === null && !hasOrbit) return null;
    return { type: "orbit", id: "preview-orbit", title: "viz.preview_orbit", say: alt === null ? "viz.preview_orbit_say_ref" : "viz.preview_orbit_say",
      alt_km: alt !== null ? (alt > 1e4 ? alt / 1e3 : alt) : 513, beta_deg: beta !== null ? beta : 0, inc_deg: inc };
  };
  /* a length in µm from "35 um", "0.10 mm", "1.6mm" */
  function um(v) {
    if (isNum(v)) return v;
    const m = /^\s*([\d.eE+-]+)\s*(um|µm|mm|mil|m)?\s*$/.exec(String(v || ""));
    if (!m) return null;
    const x = parseFloat(m[1]), u = m[2] || "um";
    return u === "mm" ? x * 1000 : u === "mil" ? x * 25.4 : u === "m" ? x * 1e6 : x;
  }
  function tempC(v) {
    const m = /^\s*([+-]?[\d.]+)\s*(degC|°C|C|K)?\s*$/.exec(String(v || ""));
    if (!m) return null;
    return m[2] === "K" ? parseFloat(m[1]) - 273.15 : parseFloat(m[1]);
  }
  PREVIEWS.stackup = function (doc) {
    if (!doc || !Array.isArray(doc.layers) || !doc.layers.length) return null;
    const layers = doc.layers.filter((l) => l && typeof l === "object").map((l) => ({ name: String(l.name || ""), kind: String(l.type || ""),
      um: um(l.thickness), role: String(l.role || l.material || ""), net: String(l.net || "") }));
    const t = layers.reduce((a, l) => a + (l.um || 0), 0);
    return { type: "stackup", id: "preview-stackup", title: "viz.preview_stackup", say: { k: "viz.preview_stackup_say", kw: { t: t / 1000, n: layers.filter((l) => l.kind === "copper").length } }, layers: layers };
  };
  PREVIEWS.limits = function (doc) {
    const lim = doc && doc.limits;
    if (!lim || typeof lim !== "object") return PREVIEWS.orbit(doc);
    const items = [];
    for (const n in lim) {
      const v = lim[n];
      if (!Array.isArray(v) || v.length < 2) continue;
      const lo = tempC(v[0]), hi = tempC(v[1]);
      if (isNum(lo) && isNum(hi)) items.push({ name: { raw: n }, lo: lo, hi: hi, lim_lo: lo, lim_hi: hi });
    }
    if (!items.length) return PREVIEWS.orbit(doc);
    return { type: "ranges", id: "preview-limits", title: "viz.preview_limits", say: { k: "viz.preview_limits_say", kw: { n: items.length } },
      unit: "°C", x: { label: "viz.ax.temp", unit: "°C" }, items: items, range_label: "viz.allowed" };
  };
  PREVIEWS.link = function (doc) {
    const els = (doc && Array.isArray(doc.elevations) ? doc.elevations : []).map(qty).filter(isNum);
    if (els.length < 1) return PREVIEWS.orbit(doc);
    const h = find(doc, ["altitude", "altitude_km", "alt_km"]);
    const alt = h !== null ? (h > 1e4 ? h / 1e3 : h) : 513, Re = 6371;
    const slant = (e) => { const r = e * Math.PI / 180; return Math.sqrt(Math.pow(Re + alt, 2) - Math.pow(Re * Math.cos(r), 2)) - Re * Math.sin(r); };
    const xs = [], ys = [];
    for (let e = 0; e <= 90; e += 2) { xs.push(e); ys.push(slant(e)); }
    return { type: "line", id: "preview-link", title: "viz.preview_link", say: { k: "viz.preview_link_say", kw: { h: alt, r0: slant(Math.min.apply(null, els)), e0: Math.min.apply(null, els) } },
      x: { label: "viz.preview_elev", unit: "°" }, y: { label: "viz.preview_range", unit: "km", zero: true },
      series: [{ name: "viz.preview_range", x: xs, y: ys }], vlines: els.map((e) => ({ x: e, label: { raw: e + "°" } })), area: false };
  };
  PREVIEWS.connectors = function (doc) {
    const units = doc && Array.isArray(doc.units) ? doc.units : null;
    if (!units) return null;
    const rows = [], cells = [];
    units.forEach((u) => (u && Array.isArray(u.connectors) ? u.connectors : []).forEach((c) => {
      rows.push({ raw: (u.id || "") + "." + (c.id || "") });
      cells.push([{ v: { raw: String(c.family || "–") } }, { v: { raw: (c.classes || []).join(", ") || "–" } }]);
    }));
    if (!rows.length) return null;
    return { type: "matrix", id: "preview-connectors", title: "viz.preview_connectors", say: { k: "viz.preview_connectors_say", kw: { n: rows.length, u: units.length } },
      corner: "viz.hn.unit", rows: rows, cols: ["viz.preview_family", "viz.preview_classes"], cells: cells };
  };
  const TOOL_PREVIEW = { powerbal: "orbit", thermnet: "limits", orbenv: "orbit", dvbud: "orbit", sclink: "link", adcsbud: "orbit", mmod: "orbit",
    radenv: "orbit", pcb: "stackup", harness: "connectors" };
  function preview(box, tool, doc, T) {
    const k = TOOL_PREVIEW[tool];
    if (!k || !doc) return null;
    const p = PREVIEWS[k](doc);
    if (!p) return null;
    return panel(box, p, T);
  }

  window.C2OViz = { render: render, compare: compare, panel: panel, preview: preview, fmt: fmt,
    _test: { ticks: ticks, niceDomain: niceDomain, tempClass: tempClass } };
})();
