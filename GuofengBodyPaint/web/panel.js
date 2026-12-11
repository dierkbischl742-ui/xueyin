// 中国风人体彩绘 —— ComfyUI 前端面板
// 结构/样式：panel.css ｜ 数据：panel_spec.js（由 tools/gen_web_spec.py 从 Python 侧生成）
// 交互：面板只写回节点原生控件，工作流保存与后端执行完全不受影响

import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { SPEC } from "./panel_spec.js";

const NODE_TYPE = SPEC.node;
const CSS_URL = new URL("./panel.css", import.meta.url).href;
const NODE_MIN_WIDTH = 520;
const NODE_MIN_HEIGHT = 820;

const TAB_LABELS = {
  positive: "正向",
  fragment: "纹样片段",
  negative: "负向",
  info: "参数说明",
};

// ---------------------------------------------------------------- 工具函数
function el(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text != null) node.textContent = text;
  return node;
}

let cssInjected = false;
function injectStylesheet(url) {
  if (cssInjected) return;
  cssInjected = true;
  const link = document.createElement("link");
  link.rel = "stylesheet";
  link.href = url;
  document.head.appendChild(link);
}

function getWidget(node, name) {
  return node.widgets?.find((w) => w.name === name);
}

function markDirty(node) {
  try { node.graph?.setDirtyCanvas?.(true, true); } catch (e) { /* ignore */ }
  try { app.graph?.setDirtyCanvas?.(true, true); } catch (e) { /* ignore */ }
}

function setWidgetValue(node, name, value) {
  const widget = getWidget(node, name);
  if (!widget) return;
  let next = value;
  if (widget.type === "number" || typeof widget.value === "number") {
    next = Number(value);
    if (!Number.isFinite(next)) next = 0;
    next = Math.max(0, Math.floor(next));
  }
  if (widget.value === next) return;
  widget.value = next;
  try { widget.callback?.(next, app.canvas, node); } catch (e) { /* ignore */ }
  markDirty(node);
}

function readValues(node) {
  const out = {};
  for (const name of SPEC.fieldOrder) {
    const widget = getWidget(node, name);
    if (widget) out[name] = widget.value;
  }
  return out;
}

function optionLabel(value) {
  if (value === SPEC.randomValue) return "🎲 随机";
  if (value === SPEC.unsetValue) return "— 不指定 —";
  return value;
}

function isReal(value) {
  return value != null && value !== "" && value !== SPEC.unsetValue;
}

// ---------------------------------------------------------------- 面板构建
function buildPanel(node) {
  const root = el("div", "gf-root");
  const ui = { root, rows: new Map(), presetChips: new Map(), tab: "positive", data: null, timer: null };

  // ---- 头部
  const head = el("div", "gf-head");
  const titles = el("div", "gf-titles");
  titles.appendChild(el("div", "gf-title", SPEC.title));
  titles.appendChild(el("div", "gf-sub", "先定部位，再选图案；留白即皮肤"));
  head.appendChild(titles);

  const actions = el("div", "gf-actions");
  const btnRandom = el("button", "gf-btn gf-btn-random", "🎲 全部随机");
  btnRandom.title = "把所有标签切到「随机」，由种子决定组合";
  const btnReset = el("button", "gf-btn", "↺ 重置");
  btnReset.title = "恢复默认组合";
  actions.appendChild(btnRandom);
  actions.appendChild(btnReset);
  head.appendChild(actions);
  root.appendChild(head);

  // ---- 预设条
  const presetBar = el("div", "gf-presets");
  for (const preset of SPEC.presets) {
    const chip = el("button", "gf-chip", preset.name);
    if (preset.note) chip.title = preset.note;
    chip.addEventListener("click", () => {
      setWidgetValue(node, "模板", preset.name);
      syncAll();
      schedulePreview(node);
    });
    ui.presetChips.set(preset.name, chip);
    presetBar.appendChild(chip);
  }
  root.appendChild(presetBar);

  const presetNote = el("div", "gf-preset-note", "");
  root.appendChild(presetNote);
  ui.presetNote = presetNote;

  // ---- 分组字段
  const body = el("div", "gf-body");
  for (const group of SPEC.groups) {
    const section = el("section", "gf-group" + (group.open ? " open" : ""));
    const header = el("button", "gf-group-head");
    header.appendChild(el("span", "gf-caret", group.open ? "▾" : "▸"));
    header.appendChild(el("span", "gf-group-name", group.name));
    const count = el("span", "gf-group-count", "");
    header.appendChild(count);
    header.addEventListener("click", () => {
      section.classList.toggle("open");
      const open = section.classList.contains("open");
      header.querySelector(".gf-caret").textContent = open ? "▾" : "▸";
    });
    section.appendChild(header);

    const fields = el("div", "gf-fields");
    for (const field of group.fields) {
      fields.appendChild(buildField(node, ui, field));
    }
    section.appendChild(fields);
    body.appendChild(section);
  }
  root.appendChild(body);

  // ---- 预览
  const foot = el("div", "gf-foot");
  const tabs = el("div", "gf-tabs");
  for (const [key, label] of Object.entries(TAB_LABELS)) {
    const tab = el("button", "gf-tab" + (key === ui.tab ? " active" : ""), label);
    tab.dataset.tab = key;
    tab.addEventListener("click", () => {
      ui.tab = key;
      tabs.querySelectorAll(".gf-tab").forEach((t) => t.classList.toggle("active", t.dataset.tab === key));
      renderPreview(ui);
    });
    tabs.appendChild(tab);
  }
  const btnCopy = el("button", "gf-btn gf-btn-copy", "复制");
  btnCopy.addEventListener("click", () => {
    const text = ui.data?.[ui.tab] || "";
    if (!text) return;
    navigator.clipboard?.writeText(text).then(() => {
      btnCopy.textContent = "已复制";
      setTimeout(() => { btnCopy.textContent = "复制"; }, 1200);
    });
  });
  tabs.appendChild(btnCopy);
  foot.appendChild(tabs);

  const preview = el("pre", "gf-preview", "调整上面的标签，这里实时显示组装结果…");
  foot.appendChild(preview);
  ui.preview = preview;

  const meta = el("div", "gf-meta", "");
  foot.appendChild(meta);
  ui.meta = meta;

  root.appendChild(foot);

  // ---- 按钮行为
  btnRandom.addEventListener("click", () => {
    for (const name of SPEC.fieldOrder) {
      const field = findField(name);
      if (!field || (field.type !== "combo" && field.type !== "grid")) continue;
      if (name === "合规确认") continue; // 安全项永不随机
      setWidgetValue(node, name, SPEC.randomValue);
    }
    syncAll();
    schedulePreview(node);
  });
  btnReset.addEventListener("click", () => {
    for (const [name, value] of Object.entries(SPEC.defaults)) {
      setWidgetValue(node, name, value);
    }
    syncAll();
    schedulePreview(node);
  });

  function findField(name) {
    for (const group of SPEC.groups) {
      for (const field of group.fields) {
        if (field.name === name) return field;
      }
    }
    return null;
  }

  // ---- 单个字段
  function buildField(nodeRef, uiRef, field) {
    const row = el("div", "gf-field");
    if (field.type === "grid") row.classList.add("is-grid");
    const label = el("label", "gf-label", field.label || field.name);
    if (field.tooltip) label.title = field.tooltip;
    row.appendChild(label);

    let control;
    if (field.type === "grid") {
      // 4 列 × 多排磁贴：12 个部位 3 排点完，随机/不指定也在格子里
      control = el("div", "gf-grid");
      control.style.gridTemplateColumns = `repeat(${field.columns || 4}, minmax(0, 1fr))`;
      for (const opt of field.options) {
        const tile = el("button", "gf-tile", optionLabel(opt));
        tile.dataset.value = opt;
        if (opt === SPEC.randomValue) tile.classList.add("gf-tile-random");
        if (opt === SPEC.unsetValue) tile.classList.add("gf-tile-unset");
        if (field.notes && field.notes[opt]) tile.title = field.notes[opt];
        tile.addEventListener("click", () => {
          setWidgetValue(nodeRef, field.name, opt);
          syncAll();
          schedulePreview(nodeRef);
        });
        control.appendChild(tile);
      }
    } else if (field.type === "combo") {
      control = el("select", "gf-select");
      for (const opt of field.options) {
        const o = el("option", null, optionLabel(opt));
        o.value = opt;
        control.appendChild(o);
      }
      control.addEventListener("change", () => {
        setWidgetValue(nodeRef, field.name, control.value);
        refreshField(field, row, control);
        syncPresetChips();
        schedulePreview(nodeRef);
      });
    } else if (field.type === "text") {
      control = el("textarea", "gf-textarea");
      control.rows = 2;
      control.placeholder = "补充描述，可留空";
      control.addEventListener("input", () => {
        setWidgetValue(nodeRef, field.name, control.value);
        schedulePreview(nodeRef);
      });
    } else {
      control = el("input", "gf-number");
      control.type = "number";
      control.min = String(field.min ?? 0);
      control.max = String(field.max ?? 4294967295);
      control.addEventListener("input", () => {
        setWidgetValue(nodeRef, field.name, control.value);
        schedulePreview(nodeRef);
      });
    }
    row.appendChild(control);

    const note = el("div", "gf-note", "");
    row.appendChild(note);

    uiRef.rows.set(field.name, { field, row, control, note });
    refreshField(field, row, control);
    return row;
  }

  function refreshField(field, row, control) {
    const note = row.querySelector(".gf-note");
    if (!note) return;
    const value = getWidget(node, field.name)?.value ?? field.default;
    const rendered = field.type === "combo" ? control.value : value;
    if (field.type === "grid") {
      control.querySelectorAll(".gf-tile").forEach((tile) => {
        tile.classList.toggle("active", tile.dataset.value === rendered);
      });
    }
    const preset = currentPreset();
    const hintParts = [];
    if (field.type === "combo" && field.notes && field.notes[rendered]) {
      hintParts.push(field.notes[rendered]);
    }
    if (preset && preset.fields && preset.fields[field.name] && !isReal(rendered)) {
      hintParts.push("预设：" + preset.fields[field.name]);
    }
    if (rendered === SPEC.randomValue) hintParts.push("按种子抽取");
    note.textContent = hintParts.join(" ｜ ");
    note.style.display = hintParts.length ? "block" : "none";
    row.classList.toggle("is-random", rendered === SPEC.randomValue);
    row.classList.toggle("is-unset", !isReal(rendered));
  }

  function currentPreset() {
    const name = getWidget(node, "模板")?.value;
    return SPEC.presets.find((p) => p.name === name) || null;
  }

  function syncPresetChips() {
    const name = getWidget(node, "模板")?.value;
    for (const [pname, chip] of ui.presetChips) {
      chip.classList.toggle("active", pname === name);
    }
    const preset = currentPreset();
    presetNote.textContent = preset && preset.note ? "预设要点：" + preset.note : "";
  }

  function syncAll() {
    for (const [name, entry] of ui.rows) {
      const value = getWidget(node, name)?.value;
      if (entry.field.type === "combo") {
        if (value != null && entry.control.value !== value) entry.control.value = value;
      } else if (entry.field.type === "grid") {
        // 磁贴由 refreshField 统一上高亮
      } else if (entry.field.type === "text") {
        if (document.activeElement !== entry.control) entry.control.value = value ?? "";
      } else if (document.activeElement !== entry.control) {
        entry.control.value = value ?? 0;
      }
      refreshField(entry.field, entry.row, entry.control);
    }
    syncPresetChips();
    // 分组计数：本组有几个字段是「实选」的
    for (const group of SPEC.groups) {
      const real = group.fields.filter((f) => isReal(getWidget(node, f.name)?.value)).length;
      const section = [...ui.root.querySelectorAll(".gf-group")].find(
        (s) => s.querySelector(".gf-group-name")?.textContent === group.name);
      const badge = section?.querySelector(".gf-group-count");
      if (badge) badge.textContent = real ? String(real) : "";
    }
  }

  ui.syncAll = syncAll;
  ui.currentPreset = currentPreset;

  // ---- 预览
  function renderPreview(uiRef) {
    if (!uiRef.data) return;
    const text = uiRef.data[uiRef.tab] || "";
    uiRef.preview.textContent = text || "（空）";
    const words = uiRef.data.positive ? uiRef.data.positive.split(",").length : 0;
    uiRef.meta.textContent = uiRef.data.ok === false
      ? "预览失败：" + (uiRef.data.error || "未知错误")
      : `${words} 个片段 · ${uiRef.data.positive?.length || 0} 字符`;
  }

  function schedulePreview(nodeRef) {
    clearTimeout(ui.timer);
    ui.timer = setTimeout(async () => {
      try {
        const res = await api.fetchApi("/guofeng_bodypaint/compose", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ values: readValues(nodeRef) }),
        });
        ui.data = await res.json();
      } catch (err) {
        ui.data = { ok: false, error: String(err) };
      }
      renderPreview(ui);
    }, 260);
  }

  ui.schedulePreview = schedulePreview;
  ui.syncAll();
  schedulePreview(node);
  return ui;
}

// ---------------------------------------------------------------- 节点挂载
function setupNode(node, attempt) {
  if (node.__gfUI) return;
  const tries = attempt ?? 0;
  if (!getWidget(node, "载体") && tries < 20) {
    setTimeout(() => setupNode(node, tries + 1), 50);
    return;
  }

  injectStylesheet(CSS_URL);
  const ui = buildPanel(node);
  node.__gfUI = ui;

  if (typeof node.addDOMWidget === "function") {
    const widget = node.addDOMWidget("gf_panel", "gf_panel", ui.root, {
      serialize: false,
      hideOnZoom: false,
      getMinHeight: () => NODE_MIN_HEIGHT - 120,
    });
    node.__gfPanelWidget = widget;
  } else {
    console.error("[中国风人体彩绘] 当前前端缺少 addDOMWidget，无法挂载面板");
  }

  // 原生控件隐藏但保留值：保存工作流、后端执行都走它们
  for (const widget of node.widgets || []) {
    if (widget === node.__gfPanelWidget) continue;
    widget.hidden = true;
    try { widget.computeSize = () => [0, -4]; } catch (e) { /* ignore */ }
  }

  node.color = "#3f2d1e";
  node.bgcolor = "#1b1410";
  const width = Math.max(node.size?.[0] ?? 0, NODE_MIN_WIDTH);
  const height = Math.max(node.size?.[1] ?? 0, NODE_MIN_HEIGHT);
  node.setSize?.([width, height]);

  ui.syncAll();
  setTimeout(() => ui.syncAll(), 60);
  setTimeout(() => ui.syncAll(), 200);
}

function chain(nodeType, method, hook) {
  const original = nodeType.prototype[method];
  nodeType.prototype[method] = function (...args) {
    const result = original?.apply(this, args);
    try { hook.apply(this, args); } catch (err) { console.error("[中国风人体彩绘] " + method, err); }
    return result;
  };
}

app.registerExtension({
  name: "GuofengBodyPaint.Panel",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData?.name !== NODE_TYPE) return;

    chain(nodeType, "onNodeCreated", function () { setupNode(this); });
    chain(nodeType, "onConfigure", function () {
      const node = this;
      requestAnimationFrame(() => node.__gfUI?.syncAll());
      setTimeout(() => node.__gfUI?.syncAll(), 80);
    });
    chain(nodeType, "onExecuted", function () {
      const node = this;
      setTimeout(() => node.__gfUI?.syncAll(), 0);
    });
  },
});

api.addEventListener("executed", (event) => {
  const detail = event?.detail || {};
  const nodeId = detail.node ?? detail.display_node;
  if (nodeId == null) return;
  const node = app.graph?.getNodeById?.(nodeId);
  if (node && node.type === NODE_TYPE) setTimeout(() => node.__gfUI?.syncAll(), 0);
});

console.log("[中国风人体彩绘] 面板脚本已加载");
