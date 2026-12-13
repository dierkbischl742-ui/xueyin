# -*- coding: utf-8 -*-
"""生成离线 UI 预览（tools/preview.html），用于不开 ComfyUI 也能看面板长什么样。

用法：py -3.12 tools/make_preview_html.py
产物：tools/preview.html（直接双击浏览器打开；样式复用 web/panel.css）
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>中国风人体彩绘 · 面板预览</title>
<link rel="stylesheet" href="../web/panel.css">
<style>
  body { margin: 0; padding: 18px; background: #0b0908; }
  .wrap { width: 520px; }
  .hint { color: #8b7c66; font: 12px/1.6 system-ui; margin: 10px 2px; }
</style>
</head>
<body>
<div class="wrap">
  <div class="gf-root" id="root"></div>
  <div class="hint">离线预览：交互不会写回节点；ComfyUI 里同样的结构由 web/panel.js 驱动。</div>
</div>
<script>
const SPEC = __SPEC__;
const TAB_LABELS = { positive: "正向", fragment: "纹样片段", negative: "负向", info: "参数说明" };
const el = (t, c, x) => { const n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; };
const state = Object.assign({}, SPEC.defaults);
if (location.search.includes("random")) {
  for (const n of ["主色", "技法", "光线", "留白", "金饰", "文字", "瑞兽灵禽"]) state[n] = SPEC.randomValue;
}
let tab = "positive";

function optionLabel(v) {
  if (v === SPEC.randomValue) return "🎲 随机";
  if (v === SPEC.unsetValue) return "— 不指定 —";
  return v;
}
const isReal = (v) => v != null && v !== "" && v !== SPEC.unsetValue;
const preset = () => SPEC.presets.find((p) => p.name === state["模板"]) || null;

function render() {
  const root = document.getElementById("root");
  root.innerHTML = "";

  const head = el("div", "gf-head");
  const titles = el("div", "gf-titles");
  titles.appendChild(el("div", "gf-title", SPEC.title));
  titles.appendChild(el("div", "gf-sub", "先定部位，再选图案；留白即皮肤"));
  head.appendChild(titles);
  const actions = el("div", "gf-actions");
  actions.appendChild(el("button", "gf-btn gf-btn-random", "🎲 全部随机"));
  actions.appendChild(el("button", "gf-btn", "↺ 重置"));
  head.appendChild(actions);
  root.appendChild(head);

  const bar = el("div", "gf-presets");
  for (const p of SPEC.presets) {
    const chip = el("button", "gf-chip" + (p.name === state["模板"] ? " active" : ""), p.name);
    if (p.note) chip.title = p.note;
    chip.onclick = () => { state["模板"] = p.name; render(); };
    bar.appendChild(chip);
  }
  root.appendChild(bar);
  const pr = preset();
  if (pr && pr.note) root.appendChild(el("div", "gf-preset-note", "预设要点：" + pr.note));

  const body = el("div", "gf-body");
  for (const g of SPEC.groups) {
    const sec = el("section", "gf-group" + (g.open ? " open" : ""));
    const h = el("button", "gf-group-head");
    h.appendChild(el("span", "gf-caret", g.open ? "▾" : "▸"));
    h.appendChild(el("span", "gf-group-name", g.name));
    const real = g.fields.filter((f) => isReal(state[f.name])).length;
    if (real) h.appendChild(el("span", "gf-group-count", String(real)));
    h.onclick = () => { sec.classList.toggle("open"); };
    sec.appendChild(h);
    const fields = el("div", "gf-fields");
    for (const f of g.fields) {
      const row = el("div", "gf-field");
      const lab = el("label", "gf-label", f.label || f.name);
      if (f.tooltip) lab.title = f.tooltip;
      row.appendChild(lab);
      let ctrl;
      if (f.type === "grid") {
        row.classList.add("is-grid");
        ctrl = el("div", "gf-grid");
        ctrl.style.gridTemplateColumns = "repeat(" + (f.columns || 4) + ", minmax(0, 1fr))";
        for (const o of f.options) {
          let cls = "gf-tile";
          if (o === state[f.name]) cls += " active";
          if (o === SPEC.randomValue) cls += " gf-tile-random";
          if (o === SPEC.unsetValue) cls += " gf-tile-unset";
          const tile = el("button", cls, optionLabel(o));
          if (f.notes && f.notes[o]) tile.title = f.notes[o];
          tile.onclick = () => { state[f.name] = o; render(); };
          ctrl.appendChild(tile);
        }
      } else if (f.type === "combo") {
        ctrl = el("select", "gf-select");
        for (const o of f.options) {
          const opt = el("option", null, optionLabel(o));
          opt.value = o;
          if (o === state[f.name]) opt.selected = true;
          ctrl.appendChild(opt);
        }
        ctrl.onchange = () => { state[f.name] = ctrl.value; render(); };
      } else if (f.type === "text") {
        ctrl = el("textarea", "gf-textarea");
        ctrl.rows = 2;
        ctrl.value = state[f.name] || "";
      } else {
        ctrl = el("input", "gf-number");
        ctrl.type = "number";
        ctrl.value = state[f.name] || 0;
      }
      row.appendChild(ctrl);
      const notes = [];
      const v = state[f.name];
      if (f.type !== "text" && f.type !== "number" && f.notes && f.notes[v]) notes.push(f.notes[v]);
      if (pr && pr.fields && pr.fields[f.name] && !isReal(v)) notes.push("预设：" + pr.fields[f.name]);
      if (v === SPEC.randomValue) notes.push("按种子抽取");
      const note = el("div", "gf-note", notes.join(" ｜ "));
      if (!notes.length) note.style.display = "none";
      row.appendChild(note);
      row.classList.toggle("is-random", v === SPEC.randomValue);
      row.classList.toggle("is-unset", !isReal(v));
      fields.appendChild(row);
    }
    sec.appendChild(fields);
    body.appendChild(sec);
  }
  root.appendChild(body);

  const foot = el("div", "gf-foot");
  const tabs = el("div", "gf-tabs");
  for (const [k, label] of Object.entries(TAB_LABELS)) {
    const t = el("button", "gf-tab" + (k === tab ? " active" : ""), label);
    t.onclick = () => { tab = k; render(); };
    tabs.appendChild(t);
  }
  tabs.appendChild(el("button", "gf-btn gf-btn-copy", "复制"));
  foot.appendChild(tabs);
  const preview = el("pre", "gf-preview", "离线预览不连后端；ComfyUI 里这里显示实时组装结果。");
  foot.appendChild(preview);
  foot.appendChild(el("div", "gf-meta", "预览占位 · 26 个控件"));
  root.appendChild(foot);
}
render();
</script>
</body>
</html>
"""


def main():
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import importlib.util
    spec_path = os.path.join(ROOT, "tools", "gen_web_spec.py")
    spec = importlib.util.spec_from_file_location("gen_web_spec", spec_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    data = mod.build()
    out = os.path.join(ROOT, "tools", "preview.html")
    html = TEMPLATE.replace("__SPEC__", json.dumps(data, ensure_ascii=False))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("wrote", out)


if __name__ == "__main__":
    main()
