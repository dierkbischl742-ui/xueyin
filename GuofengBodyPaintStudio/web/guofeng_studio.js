// 国风人体彩绘 · Studio —— ComfyUI 前端面板
// 结构/样式：panel_dom.js + panel.css，数据：guofeng_spec.js（由 guofeng_studio_spec.py 生成）
// 交互：面板控件直接写回节点原生控件，工作流保存与后端执行都不受影响。

import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { SPEC } from "./guofeng_spec.js";
import { buildPanel, injectStylesheet, syncControls, PANEL_MIN_HEIGHT } from "./panel_dom.js";

const NODE_TYPE = "GuofengBodyPaintStudio";
const CSS_URL = new URL("./panel.css", import.meta.url).href;
const NODE_MIN_WIDTH = 1040;
const NODE_MIN_HEIGHT = 900;
const PRESET_FIELD = "模板";

function getWidget(node, name) {
  return node.widgets?.find((w) => w.name === name);
}

function markDirty(node) {
  try { node.graph?.setDirtyCanvas?.(true, true); } catch (error) { /* ignore */ }
  try { app.graph?.setDirtyCanvas?.(true, true); } catch (error) { /* ignore */ }
  try { app.canvas?.setDirty?.(true, true); } catch (error) { /* ignore */ }
}

// 面板 -> 原生控件：值随工作流保存，后端也能收到
function setWidgetValue(node, name, value) {
  const widget = getWidget(node, name);
  if (!widget) return;
  const spec = SPEC.fields[name] || {};
  let next = value;
  if (spec.type === "int" || spec.type === "seed") {
    next = Number(value);
    if (!Number.isFinite(next)) next = spec.default ?? 0;
    if (spec.type === "int") {
      next = Math.max(spec.min ?? 0, Math.min(spec.max ?? 9999, Math.round(next)));
    } else {
      next = Math.max(0, Math.floor(next));
    }
  }
  if (widget.value === next) return;
  widget.value = next;
  try {
    widget.callback?.(next, app.canvas, node, app.canvas?.graph_mouse);
  } catch (error) {
    console.warn("[GuofengBodyPaintStudio] widget callback 失败", error);
  }
  markDirty(node);
}

/**
 * 选中「模板 · 一键方案」时，把方案里的字段同步到面板，
 * 让面板显示和后端实际拼出来的提示词一致（后端还会保留用户显式改过的字段）。
 */
function applyPreset(node, presetName) {
  const preset = SPEC.presets?.[presetName];
  if (!preset) return;
  for (const [name, value] of Object.entries(preset)) {
    if (name.startsWith("_")) continue;
    if (!SPEC.fields[name]) continue;
    setWidgetValue(node, name, value);
  }
}

function syncFromWidgets(node) {
  const ui = node.__gfbpUI;
  if (!ui) return;
  syncControls(ui, SPEC, (name) => getWidget(node, name)?.value);
}

function setupNode(node, attempt) {
  if (node.__gfbpUI) return;
  const tries = attempt ?? 0;
  // 少数前端会先触发 onNodeCreated、后挂控件，这里等一下
  if (!getWidget(node, "生成模式") && tries < 20) {
    setTimeout(() => setupNode(node, tries + 1), 50);
    return;
  }

  injectStylesheet(CSS_URL);

  const ui = buildPanel({
    spec: SPEC,
    getValue: (name) => {
      const widget = getWidget(node, name);
      if (widget) return widget.value;
      return SPEC.initial?.[name] ?? SPEC.fields[name]?.default ?? "";
    },
    onValue: (name, value) => {
      setWidgetValue(node, name, value);
      if (name === PRESET_FIELD) applyPreset(node, value);
    },
  });
  node.__gfbpUI = ui;

  let panelWidget = null;
  if (typeof node.addDOMWidget === "function") {
    panelWidget = node.addDOMWidget("gfbp_panel", "gfbp_panel", ui.root, {
      serialize: false,
      hideOnZoom: false,
      getMinHeight: () => PANEL_MIN_HEIGHT,
    });
  } else {
    console.error("[GuofengBodyPaintStudio] 当前前端缺少 addDOMWidget，无法挂载面板。");
  }

  // 隐藏原生控件（值照常保存、照常执行）
  for (const widget of node.widgets || []) {
    if (widget === panelWidget) continue;
    widget.hidden = true;
    try {
      widget.computeSize = () => [0, -4];
    } catch (error) {
      // 个别前端会冻结该属性，忽略
    }
  }

  // 新节点套用更好用的初始值；载入工作流时 onConfigure 会覆盖
  if (!node.__gfbpSeeded) {
    node.__gfbpSeeded = true;
    for (const [name, value] of Object.entries(SPEC.initial || {})) {
      setWidgetValue(node, name, value);
    }
  }

  node.color = "#3b2a52";
  node.bgcolor = "#1a1327";
  const width = Math.max(node.size?.[0] ?? 0, NODE_MIN_WIDTH);
  const height = Math.max(node.size?.[1] ?? 0, NODE_MIN_HEIGHT);
  node.setSize?.([width, height]);

  syncFromWidgets(node);
  setTimeout(() => syncFromWidgets(node), 0);
  setTimeout(() => syncFromWidgets(node), 120);
}

function chain(nodeType, method, hook) {
  const original = nodeType.prototype[method];
  nodeType.prototype[method] = function (...args) {
    const result = original?.apply(this, args);
    try {
      hook.apply(this, args);
    } catch (error) {
      console.error("[GuofengBodyPaintStudio] " + method + " hook 失败", error);
    }
    return result;
  };
}

app.registerExtension({
  name: "GuofengBodyPaintStudio.Panel",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData?.name !== NODE_TYPE) return;

    chain(nodeType, "onNodeCreated", function () {
      setupNode(this);
    });

    chain(nodeType, "onConfigure", function () {
      const node = this;
      requestAnimationFrame(() => syncFromWidgets(node));
      setTimeout(() => syncFromWidgets(node), 60);
    });

    chain(nodeType, "onExecuted", function () {
      const node = this;
      setTimeout(() => syncFromWidgets(node), 0);
    });
  },
});

// 执行后 seed 可能被前端刷新（control_after_generate），面板跟着同步
api.addEventListener("executed", (event) => {
  const detail = event?.detail || {};
  const nodeId = detail.node ?? detail.display_node;
  if (nodeId == null) return;
  const node = app.graph?.getNodeById?.(nodeId);
  if (node && node.type === NODE_TYPE) setTimeout(() => syncFromWidgets(node), 0);
});

console.log("[GuofengBodyPaintStudio] 面板脚本已加载");