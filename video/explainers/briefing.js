// C2O course briefings: scenes declared as data on top of explainer.js.
//
// A briefing page (onboard.html, pdr.html, …) sets its labels with EX.labels({en, fr}) and then
// calls BR.build({ scene: [part, part, …], … }). Each part is drawn once, hidden, and revealed in
// order while the narrator speaks (beats spread over the first ~80 % of the narration). Parts:
//
//   {kind: "flow",  y, items: [{k, s, cls}], arrows: true}      boxes in a row, optional arrows
//   {kind: "cards", y, cols, h, items: [{k, lines: [..], cls}]}  a grid of cards
//   {kind: "rows",  y, head: [..], cols: [x, …], items: [{k, cells: [..], cls}]}   a table
//   {kind: "time",  y, items: [{t, k, m, cls}]}                   time blocks (minutes), width ∝ m; t above
//   {kind: "lines", y, items: [k, …], cls}                        lines of text
//   {kind: "note",  a, b}                                         the bar at the bottom
//
// k, s, lines and cells are label keys (EX.t), or literal text when they start with "=".
// cls: on | ok | warn | bad (colour for meaning only). Identifiers stay English in both languages.
/* global window, EX */
(function () {
  "use strict";
  const T = (k) => (typeof k === "string" && k.startsWith("=") ? k.slice(1) : EX.t(k));
  const groups = [];
  let uid = 0;

  function box(parent, x, y, w, h, cls) {
    const g = EX.el("g", { id: "br" + uid++, class: "br-blk ex-hidden" + (cls ? " " + cls : "") }, parent);
    EX.el("rect", { x, y, width: w, height: h, rx: 8 }, g);
    return g;
  }
  function txt(parent, x, y, k, cls, extra, maxW) {
    const n = EX.el("text", Object.assign({ x, y, class: cls || "", text: T(k) }, extra || {}), parent);
    if (maxW) fit(n, maxW);
    return n;
  }
  // Shrink a label until it fits its box (French runs about 20 % longer than English).
  function fit(n, maxW) {
    let size = parseFloat(getComputedStyle(n).fontSize) || 18;
    while (n.getComputedTextLength() > maxW && size > 11) {
      size -= 1;
      n.style.fontSize = size + "px";
    }
  }

  const draw = {
    flow(p, root) {
      const n = p.items.length, gap = 40, w = Math.min(260, (1200 - gap * (n - 1)) / n), h = p.h || 104;
      return p.items.map((it, i) => {
        const x = 40 + i * (w + gap), g = box(root, x, p.y, w, h, it.cls);
        txt(g, x + 16, p.y + 40, it.k, "big", null, w - 28);
        if (it.s) txt(g, x + 16, p.y + 72, it.s, "small muted", null, w - 28);
        if (it.s2) txt(g, x + 16, p.y + 94, it.s2, "small muted", null, w - 28);
        if (p.arrows !== false && i < n - 1)
          EX.el("path", { d: `M ${x + w + 6} ${p.y + h / 2} l ${gap - 14} 0 m -8 -6 l 8 6 l -8 6`, class: "wire-acc" }, g);
        return g;
      });
    },
    cards(p, root) {
      const cols = p.cols || 3, gap = 20, w = (1200 - gap * (cols - 1)) / cols, h = p.h || 150;
      return p.items.map((it, i) => {
        const x = 40 + (i % cols) * (w + gap), y = p.y + Math.floor(i / cols) * (h + gap);
        const g = box(root, x, y, w, h, it.cls);
        txt(g, x + 18, y + 36, it.k, "big", null, w - 32);
        (it.lines || []).forEach((l, j) => txt(g, x + 18, y + 70 + j * 26, l, "small" + (j ? " muted" : ""), null, w - 32));
        return g;
      });
    },
    rows(p, root) {
      const out = [], cols = p.cols || [40, 420, 820], h = p.h || 44;
      if (p.head) {
        const g = EX.el("g", { id: "br" + uid++, class: "ex-hidden" }, root);
        p.head.forEach((k, j) => txt(g, cols[j] + 18, p.y - 12, k, "small", { style: "fill:var(--accent)" }));
        out.push(g);
      }
      p.items.forEach((it, i) => {
        const y = p.y + i * (h + 8), g = box(root, 40, y, 1200, h, it.cls);
        const edge = (j) => (j + 1 < cols.length ? cols[j + 1] : 1240) - cols[j] - 30;
        txt(g, cols[0] + 18, y + h / 2 + 7, it.k, "", null, edge(0));
        (it.cells || []).forEach((c, j) => txt(g, cols[j + 1] + 18, y + h / 2 + 6, c, "small", null, edge(j + 1)));
        out.push(g);
      });
      return out;
    },
    time(p, root) {
      const total = p.items.reduce((a, it) => a + it.m, 0), scale = 1200 / total;
      let x = 40;
      return p.items.map((it, i) => {
        const w = it.m * scale, g = box(root, x, p.y, w - 4, 70, it.cls);
        txt(g, x + 4, p.y - 10 - (w < 130 && i % 2 ? 22 : 0), it.t, "small mono muted");   // narrow blocks: stagger the times
        if (w > 70) txt(g, x + 10, p.y + 42, it.k, w > 150 ? "" : "small", null, w - 22);
        else txt(g, x + 4, p.y + 100 + (i % 2) * 22, it.k, "small");
        x += w;
        return g;
      });
    },
    lines(p, root) {
      return p.items.map((k, i) => {
        const g = EX.el("g", { id: "br" + uid++, class: "ex-hidden" }, root);
        txt(g, 40, p.y + i * (p.step || 40), k, p.cls || "");
        return g;
      });
    },
  };

  function build(spec) {
    const stage = document.getElementById("stage");
    const note = document.getElementById("note");
    for (const [name, parts] of Object.entries(spec)) {
      const root = EX.el("g", { id: "sc-" + name, class: "ex-hidden" }, stage);
      stage.insertBefore(root, note);
      groups.push(root);
      const reveal = [];
      let nb = null;
      parts.forEach((p) => {
        if (p.kind === "note") { nb = p; return; }
        if (p.caption) {
          const g = EX.el("g", { id: "br" + uid++, class: "ex-hidden" }, root);
          txt(g, 40, p.y - (p.kind === "time" ? 58 : p.kind === "rows" && p.head ? 44 : 18), p.caption, "small muted");
          reveal.push(g);
        }
        draw[p.kind](p, root).forEach((g) => reveal.push(g));
      });
      EX.scene(name, (beat) => {
        groups.forEach((g) => (g === root ? EX.show(g) : EX.hide(g, 200)));
        EX.hide("note", 150);
        const span = nb ? 0.62 : 0.8;
        reveal.forEach((g, i) => beat(0.03 + (span * i) / Math.max(1, reveal.length), () => EX.show(g)));
        if (nb) beat(0.72, () => { EX.text("note-a", nb.a); EX.text("note-b", nb.b); EX.show("note"); });
      });
    }
  }

  window.BR = { build };
})();
