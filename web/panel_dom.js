// 面板 DOM 构建（纯前端，不依赖 ComfyUI 的 app.js）
// 这样同一套结构既能挂在节点上，也能用 tools/preview.html 离线预览。

export const PANEL_MIN_HEIGHT = 660;

export function injectStylesheet(href, id = "bp-studio-styles") {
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

function buildCell(ctx, name, span) {
  const spec = ctx.spec.fields[name];
  if (!spec) return null;
  const current = ctx.getValue(name);

  const cell = document.createElement("div");
  cell.className = "bp-cell" + (span >= 2 ? " bp-wide" : "");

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
      opt.value = option;
      opt.textContent = option;
      input.appendChild(opt);
    }
    input.value = String(current ?? "");
    input.addEventListener("change", () => {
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

  if (section.collapsed !== undefined) {
    const caret = document.createElement("span");
    caret.className = "bp-caret";
    caret.textContent = "▾";
    head.appendChild(caret);
    head.classList.add("bp-clickable");
    head.addEventListener("click", () => box.classList.toggle("bp-collapsed"));
  }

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
      || "随机项由 seed 决定 · 相同参数 + 相同种子可复现 · 面部彩绘只在「逐部位手选」里出现";
    scroll.appendChild(foot);
  }

  return { root, scroll, controls: ctx.controls };
}

/** 把控件当前值同步回面板（载入工作流、执行后刷新 seed 等场景）。 */
export function syncControls(ui, spec, getValue) {
  if (!ui) return;
  for (const [name, element] of Object.entries(ui.controls)) {
    const field = spec.fields[name] || {};
    const value = getValue(name);
    if (field.type === "combo") {
      const text = String(value ?? "");
      const has = Array.from(element.options || []).some((opt) => opt.value === text);
      if (has) element.value = text;
    } else if (document.activeElement !== element) {
      element.value = value ?? "";
    }
  }
}