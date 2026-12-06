/* c2o-web form editor: a form generated from a case's structure and its case type's
   allowed keys. MIT (tools/LICENSE).
   - "513 km" style quantities get a number field and a unit field;
   - {eosat1: key} references show the EOSAT-1 key and can be replaced by a value;
   - mappings are fieldsets, lists have Add and Remove buttons;
   - top-level keys the tool accepts but the case does not use can be added.
   Every control has a visible label; YAML keys stay in English (they are the file's words). */
(function () {
  "use strict";
  const QTY = /^\s*([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)\s+([^\d\s].*?)\s*$/;
  const NUM = /^\s*[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?\s*$/;
  let uid = 0;
  /* units offered in a list when a quantity's unit is one of these (the tools parse all of them) */
  const FAMILIES = [
    ["m", "km", "mm", "cm", "um"], ["kg", "g"], ["W", "mW", "kW"], ["s", "ms", "min", "h", "d", "yr"],
    ["deg", "rad", "arcsec", "arcmin"], ["K", "degC"], ["Hz", "kHz", "MHz", "GHz"], ["bit/s", "kbit/s", "Mbit/s"],
    ["V", "mV"], ["A", "mA"], ["Wh", "J", "kJ"], ["m2", "cm2", "mm2"], ["dB"], ["dBW", "dBm"], ["N", "mN"], ["N m", "mN m"],
    ["deg/s", "rad/s"], ["W/K"], ["J/K"], ["m/s", "km/s"]];
  function family(u) { u = (u || "").trim(); for (const f of FAMILIES) if (f.indexOf(u) >= 0) return f; return null; }
  /* metadata of a key path from the tool (registry describe: FIELDS and catalogue help) */
  function metaOf(meta, path) {
    if (!meta) return null;
    const k = path.filter((p) => typeof p !== "number").join(".");
    return meta[k] || meta[String(path[path.length - 1])] || null;
  }

  function h(tag, attrs, text) {
    const n = document.createElement(tag);
    for (const k in attrs || {}) {
      if (attrs[k] === false || attrs[k] === undefined) continue;
      n.setAttribute(k, attrs[k] === true ? "" : attrs[k]);
    }
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function isRef(v) { return v && typeof v === "object" && !Array.isArray(v) && Object.keys(v).length === 1 && "eosat1" in v; }
  function isScalar(v) { return v === null || ["string", "number", "boolean"].indexOf(typeof v) >= 0; }
  function clone(v) { return v === undefined ? "" : JSON.parse(JSON.stringify(v)); }
  function blankLike(v) {
    if (Array.isArray(v)) return v.map(blankLike);
    if (v && typeof v === "object") { const o = {}; for (const k in v) o[k] = blankLike(v[k]); return o; }
    if (typeof v === "string") { const m = QTY.exec(v); return m ? "0 " + m[2] : ""; }
    if (typeof v === "number") return 0;
    if (typeof v === "boolean") return false;
    return null;
  }

  function build(container, doc, opts) {
    const T = opts.T;
    const outside = (x, md) => (isFinite(md.min) && x < md.min) || (isFinite(md.max) && x > md.max);
    const rangeText = (md) => T("form.range", { lo: isFinite(md.min) ? md.min : "−∞", hi: isFinite(md.max) ? md.max : "∞", u: md.unit || "" });
    const form = { doc: doc };
    const pfx = "cf" + (++uid) + "-";
    let n = 0;
    const id = () => pfx + (++n);
    const pkey = (path) => JSON.stringify(path);

    function parentOf(path) { let o = form.doc; for (let i = 0; i < path.length - 1; i++) o = o[path[i]]; return o; }
    function set(path, v) { parentOf(path)[path[path.length - 1]] = v; changed(); }
    function changed() { if (opts.onChange) opts.onChange(form.doc); }
    function rerender(focusPath) {
      draw();
      if (focusPath) {
        const t = container.querySelector(`[data-path="${CSS.escape(pkey(focusPath))}"]`) ||
          container.querySelector(`[data-path="${CSS.escape(pkey(["__addkey"]))}"]`);
        if (t) t.focus();
      }
    }
    function labelOf(path) {
      return path.map((p) => (typeof p === "number" ? `[${p + 1}]` : p)).join(".").replace(/\.\[/g, " [");
    }

    function scalarField(v, path, label, parent, extra) {
      const wrap = h("div", { class: "field" });
      const fid = id();
      if (typeof v === "boolean") {
        const cb = h("input", { type: "checkbox", id: fid, "data-path": pkey(path) });
        cb.checked = v;
        cb.addEventListener("change", () => set(path, cb.checked));
        const lab = h("label", { for: fid });
        lab.appendChild(cb);
        lab.appendChild(document.createTextNode(" " + label));
        wrap.appendChild(lab);
      } else if (typeof v === "string" && QTY.test(v)) {
        const m = QTY.exec(v);
        wrap.appendChild(h("label", { for: fid, class: "mono" }, label));
        const q = h("div", { class: "qty" });
        const num = h("input", { id: fid, class: "num mono", inputmode: "decimal", value: m[1],
          "data-path": pkey(path), "aria-describedby": fid + "-e" });
        const uid2 = id();
        const ulab = h("label", { for: uid2, class: "visually-hidden" }, T("form.unit_of", { key: label }));
        const fam = family(m[2]);
        let unit;
        if (fam) {
          unit = h("select", { id: uid2, class: "unit mono", "aria-describedby": fid + "-uh" });
          fam.forEach((u) => { const o = h("option", { value: u }, u); if (u === m[2].trim()) o.selected = true; unit.appendChild(o); });
        } else unit = h("input", { id: uid2, class: "unit mono", value: m[2], "aria-describedby": fid + "-uh" });
        const err = h("span", { id: fid + "-e", class: "hint", "aria-live": "polite" });
        const md = metaOf(opts.meta, path);
        const upd = () => {
          const ok = NUM.test(num.value);
          const out = ok && md && unit.value.trim() === (md.unit || unit.value.trim()) && outside(Number(num.value), md);
          num.setAttribute("aria-invalid", ok && !out ? "false" : "true");
          err.textContent = !ok ? T("form.not_number") : out ? rangeText(md) : "";
          if (ok) set(path, num.value.trim() + " " + unit.value.trim());
        };
        num.addEventListener("input", upd);
        unit.addEventListener("input", upd);
        unit.addEventListener("change", upd);
        q.appendChild(num); q.appendChild(ulab); q.appendChild(unit);
        q.appendChild(h("span", { id: fid + "-uh", class: "hint" }, T("form.unit")));
        wrap.appendChild(q); wrap.appendChild(err);
      } else {
        wrap.appendChild(h("label", { for: fid, class: "mono" }, label));
        const long = typeof v === "string" && (v.length > 70 || v.indexOf("\n") >= 0);
        const inp = long ? h("textarea", { id: fid, rows: 3, cols: 70, "data-path": pkey(path) })
          : h("input", { id: fid, "data-path": pkey(path), size: Math.min(60, Math.max(12, String(v === null ? "" : v).length + 4)),
            inputmode: typeof v === "number" ? "decimal" : undefined, class: typeof v === "number" ? "mono" : undefined,
            "aria-describedby": fid + "-e" });
        inp.value = v === null ? "" : String(v);
        const err = h("span", { id: fid + "-e", class: "hint", "aria-live": "polite" });
        const md = metaOf(opts.meta, path);
        inp.addEventListener("input", () => {
          if (typeof v === "number") {
            const ok = NUM.test(inp.value);
            const out = ok && md && outside(Number(inp.value), md);
            inp.setAttribute("aria-invalid", ok && !out ? "false" : "true");
            err.textContent = !ok ? T("form.not_number") : out ? rangeText(md) : "";
            if (ok) set(path, Number(inp.value));
          } else if (v === null) {
            set(path, inp.value === "" ? null : inp.value);
          } else {
            set(path, inp.value);
          }
        });
        wrap.appendChild(inp);
        wrap.appendChild(err);
      }
      const mdh = metaOf(opts.meta, path);
      if (mdh) {                                   // help and allowed range from the tool
        const txt = [mdh.help, (isFinite(mdh.min) || isFinite(mdh.max)) ? rangeText(mdh) : ""].filter(Boolean).join(" ");
        if (txt) {
          const hid = fid + "-help";
          const ctl = wrap.querySelector("input,select,textarea");
          wrap.appendChild(h("p", { id: hid, class: "hint help" }, txt));
          if (ctl) ctl.setAttribute("aria-describedby", ((ctl.getAttribute("aria-describedby") || "") + " " + hid).trim());
        }
      }
      if (extra) wrap.appendChild(extra);
      parent.appendChild(wrap);
      return wrap;
    }

    function removeButton(path, label, onRemove) {
      const b = h("button", { type: "button", class: "danger", "data-path": pkey(path.concat(["__remove"])) });
      b.appendChild(document.createTextNode(T("form.remove")));
      b.appendChild(h("span", { class: "visually-hidden" }, " " + label));
      b.addEventListener("click", onRemove);
      return b;
    }

    function node(v, path, label, parent, onRemove) {
      if (isRef(v)) {
        const fs = h("fieldset", { class: "eosat1" });
        fs.appendChild(h("legend", { class: "mono" }, label));
        const fid = id();
        const f = h("div", { class: "field" });
        f.appendChild(h("label", { for: fid }, T("form.eosat1_ref")));
        const inp = h("input", { id: fid, class: "mono", value: String(v.eosat1), size: 50, "data-path": pkey(path),
          "aria-describedby": fid + "-h" });
        inp.addEventListener("input", () => set(path, { eosat1: inp.value }));
        f.appendChild(inp);
        f.appendChild(h("span", { id: fid + "-h", class: "hint" }, T("form.eosat1_hint")));
        fs.appendChild(f);
        const row = h("div", { class: "row-actions" });
        const own = h("button", { type: "button" }, T("form.use_own"));
        own.addEventListener("click", () => { set(path, ""); rerender(path); });
        row.appendChild(own);
        if (onRemove) row.appendChild(removeButton(path, label, onRemove));
        fs.appendChild(row);
        parent.appendChild(fs);
        return;
      }
      if (isScalar(v)) {
        const extra = onRemove ? removeButton(path, label, onRemove) : null;
        scalarField(v, path, label, parent, extra);
        return;
      }
      const fs = h("fieldset");
      fs.appendChild(h("legend", { class: "mono" }, label));
      if (Array.isArray(v)) {
        v.forEach((item, i) => {
          const ip = path.concat([i]);
          node(item, ip, labelOf(ip), fs, () => { v.splice(i, 1); changed(); rerender(path.concat(["__add"])); });
        });
        const row = h("div", { class: "row-actions" });
        const add = h("button", { type: "button", "data-path": pkey(path.concat(["__add"])) });
        add.appendChild(document.createTextNode(T("form.add_item")));
        add.appendChild(h("span", { class: "visually-hidden" }, " " + label));
        add.addEventListener("click", () => {
          v.push(v.length ? blankLike(v[v.length - 1]) : "");
          changed();
          rerender(path.concat([v.length - 1]));
        });
        row.appendChild(add);
        if (onRemove) row.appendChild(removeButton(path, label, onRemove));
        fs.appendChild(row);
      } else {
        Object.keys(v).forEach((k) => {
          const kp = path.concat([k]);
          node(v[k], kp, k, fs, () => { delete v[k]; changed(); rerender(path.concat(["__remove"])); });
        });
        if (onRemove) {
          const row = h("div", { class: "row-actions" });
          row.appendChild(removeButton(path, label, onRemove));
          fs.appendChild(row);
        }
      }
      parent.appendChild(fs);
    }

    function draw() {
      container.textContent = "";
      n = 0;
      const d = form.doc;
      Object.keys(d).forEach((k) => {
        const remove = k === "schema" ? null : () => { delete d[k]; changed(); rerender(["__addkey"]); };
        node(d[k], [k], k, container, remove);
      });
      const missing = (opts.keys || []).filter((k) => !(k in d));
      const row = h("div", { class: "field" });
      const sid = id();
      row.appendChild(h("label", { for: sid }, T("form.add_field")));
      const sel = h("select", { id: sid, "data-path": pkey(["__addkey"]), "aria-describedby": sid + "-h" });
      missing.forEach((k) => sel.appendChild(h("option", { value: k }, k)));
      const other = h("option", { value: "" }, T("form.other_key"));
      sel.appendChild(other);
      const keyId = id();
      const keyLab = h("label", { for: keyId, class: "visually-hidden" }, T("form.key_name"));
      const keyIn = h("input", { id: keyId, class: "mono", size: 16, placeholder: T("form.key_name") });
      const btn = h("button", { type: "button" }, T("form.add"));
      btn.addEventListener("click", () => {
        const k = (sel.value || keyIn.value || "").trim();
        if (!k || k in d || !/^[A-Za-z_][A-Za-z0-9_.-]{0,63}$/.test(k)) { keyIn.setAttribute("aria-invalid", "true"); keyIn.focus(); return; }
        d[k] = "";
        changed();
        rerender([k]);
      });
      const line = h("div", { class: "qty" });
      line.appendChild(sel); line.appendChild(keyLab); line.appendChild(keyIn); line.appendChild(btn);
      row.appendChild(line);
      row.appendChild(h("span", { id: sid + "-h", class: "hint" },
        missing.length ? T("form.add_field_hint") : T("form.add_field_none")));
      container.appendChild(row);
    }

    draw();
    return { getDoc: () => form.doc, redraw: () => draw() };
  }

  window.C2OForm = { build: build, isRef: isRef, clone: clone };
})();
