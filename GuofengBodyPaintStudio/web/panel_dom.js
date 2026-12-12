// 国风人体彩绘 · Studio 面板 DOM 构建（纯前端，不依赖 ComfyUI 的 app.js）
// 这样同一套结构既能挂在节点上，也能用 tools/preview.html 离线预览。

export const PANEL_MIN_HEIGHT = 640;

export function injectStylesheet(href, id = "gfbp-studio-styles") {
  if (document.getElementById(id)) return;
  const link = document.createElement("link");
  link.id = id;
  link.rel = "stylesheet";
  link.href = href;
  document.head.appendChild(link);
}

function clampNumber(value, min, max, integer) {
  let next = Number(value);
  if (!Number.isFinite(next)) next = min ?? 0;
  if (integer) next = Math.round(next);
  if (typeof min === "number") next = Math.max(min, next);
  if (typeof max === "number") next = Math.min(max, next);
  return next;
}

/** 字段定义：后端输入（fields）或纯前端字段（frontendFields，如种子模式）。 */
export function fieldSpec(spec, name) {
  return (spec.fields && spec.fields[name]) || (spec.frontendFields && spec.frontendFields[name]) || null;
}

/** 面板字段对应的 ComfyUI 控件名（默认同名，种子模式映射到 control_after_generate）。 */
export function widgetName(spec, name) {
  const field = fieldSpec(spec, name);
  return (field && field.widget) || name;
}

/** 下拉的「显示标签 → 控件真值」映射，例如 随机 → randomize。 */
function labelToValue(spec, label) {
  if (spec.values && Object.prototype.hasOwnProperty.call(spec.values, label)) return spec.values[label];
  return label;
}

function buildCell(ctx, name, span) {
  const spec = fieldSpec(ctx.spec, name);
  if (!spec) return null;
  const raw = ctx.getValue(name);
  // 带 values 映射的下拉：控件里存的是真值（如 randomize），面板显示中文标签
  const current = spec.values ? labelToValue(spec, String(raw ?? "")) : raw;

  const cell = document.createElement("div");
  // 4 列布局：每排 4 个，行数随字段数增长（文本框也只占 1 列）；
  // 占 2 列以上的格子靠 grid-column 跨列（彩绘种类末行补位时用到）。
  cell.className = "bp-cell";
  if (span > 1) cell.style.gridColumn = "span " + span;

  const label = document.createElement("span");
  label.className = "bp-label";
  label.textContent = spec.label;
  label.title = spec.label;

  const control = document.createElement("span");
  control.className = "bp-control";

  let input;
  if (spec.type === "combo") {
    input = document.createElement("select");
    input.className = "bp-select";
    for (const option of spec.options || []) {
      const opt = document.createElement("option");
      opt.value = String(labelToValue(spec, option));
      opt.textContent = option;
      input.appendChild(opt);
    }
    input.value = String(current ?? "");
    input.title = String(current ?? "");
    input.addEventListener("change", () => {
      input.title = input.value;
      ctx.onValue(name, input.value);
    });
    control.appendChild(input);
  } else if (spec.type === "int" || spec.type === "seed") {
    input = document.createElement("input");
    input.className = "bp-input";
    input.type = "number";
    input.step = "1";
    if (spec.type === "int") {
      input.min = String(spec.min ?? 0);
      input.max = String(spec.max ?? 9999);
    } else {
      input.min = "0";
    }
    input.value = String(current ?? spec.default ?? 0);
    const commit = () => {
      const value = clampNumber(input.value, spec.type === "int" ? spec.min : 0,
        spec.type === "int" ? spec.max : undefined, true);
      input.value = String(value);
      ctx.onValue(name, value);
    };
    input.addEventListener("change", commit);
    input.addEventListener("blur", commit);
    control.classList.add("bp-flat");
    control.appendChild(input);
    if (spec.type === "seed") {
      const roll = document.createElement("button");
      roll.type = "button";
      roll.className = "bp-btn";
      roll.textContent = "🎲";
      roll.title = "随机种子";
      roll.addEventListener("click", (event) => {
        event.preventDefault();
        const value = Math.floor(Math.random() * 1e15);
        input.value = String(value);
        ctx.onValue(name, value);
      });
      control.appendChild(roll);
    }
  } else {
    input = document.createElement("textarea");
    input.className = "bp-text";
    input.rows = 2;
    input.value = String(current ?? "");
    const commit = () => ctx.onValue(name, input.value);
    input.addEventListener("change", commit);
    input.addEventListener("blur", commit);
    cell.classList.add("bp-cell-stack");
    control.classList.add("bp-flat");
    control.appendChild(input);
  }

  input.dataset.field = name;
  ctx.controls[name] = input;

  cell.appendChild(label);
  cell.appendChild(control);
  return cell;
}

function buildSection(ctx, section) {
  const box = document.createElement("section");
  box.className = "bp-section" + (section.collapsed ? " bp-collapsed" : "");

  const head = document.createElement("header");
  head.className = "bp-head";
  const bar = document.createElement("span");
  bar.className = "bp-bar";
  const title = document.createElement("span");
  title.className = "bp-title";
  title.textContent = section.title;
  head.appendChild(bar);
  head.appendChild(title);

  const caret = document.createElement("span");
  caret.className = "bp-caret";
  caret.textContent = "▾";
  head.appendChild(caret);
  head.classList.add("bp-clickable");
  head.title = section.collapsed ? "点击展开" : "点击折叠";
  head.addEventListener("click", () => {
    box.classList.toggle("bp-collapsed");
    head.title = box.classList.contains("bp-collapsed") ? "点击展开" : "点击折叠";
  });

  const grid = document.createElement("div");
  grid.className = "bp-grid";
  for (const row of section.rows) {
    for (const cellSpec of row) {
      const cell = buildCell(ctx, cellSpec[0], cellSpec[1] ?? 1);
      if (cell) grid.appendChild(cell);
    }
  }

  box.appendChild(head);
  box.appendChild(grid);
  return box;
}

/**
 * 生成整块面板。
 * @param {object} options
 * @param {object} options.spec   studio_spec.js 的 SPEC
 * @param {(name: string) => any} options.getValue  读取当前值
 * @param {(name: string, value: any) => void} options.onValue  写回控件
 */
export function buildPanel({ spec, getValue, onValue, footer }) {
  const root = document.createElement("div");
  root.className = "bp-root";
  const scroll = document.createElement("div");
  scroll.className = "bp-scroll";
  root.appendChild(scroll);

  const ctx = { spec, getValue, onValue, controls: {} };
  for (const section of spec.sections) {
    scroll.appendChild(buildSection(ctx, section));
  }
  if (footer !== false) {
    const foot = document.createElement("div");
    foot.className = "bp-foot";
    foot.textContent = footer
      || "随机项由 seed 决定 · 相同参数 + 相同种子可复现 · 面部彩绘不参与自动随机，只在「逐部位手选」里出现";
    scroll.appendChild(foot);
  }

  return { root, scroll, controls: ctx.controls };
}

/** 把控件当前值同步回面板（载入工作流、执行后刷新 seed 等场景）。 */
export function syncControls(ui, spec, getValue) {
  if (!ui) return;
  for (const [name, element] of Object.entries(ui.controls)) {
    const field = fieldSpec(spec, name) || {};
    const value = getValue(name);
    if (field.type === "combo") {
      const text = String(value ?? "");
      const has = Array.from(element.options || []).some((opt) => opt.value === text);
      if (has) element.value = text;
      element.title = text;
    } else if (document.activeElement !== element) {
      element.value = value ?? "";
    }
  }
}