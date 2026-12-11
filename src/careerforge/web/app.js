"use strict";

const ICONS = {
  chat: '<path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8v.5Z"/><path d="M8 10h8M8 14h5"/>',
  book: '<path d="M12 7v14m0-14C9 4 5 4 2 5v14c4-1 7-1 10 2 3-3 6-3 10-2V5c-3-1-7-1-10 2Z"/>',
  route: '<circle cx="6" cy="5" r="2"/><circle cx="18" cy="19" r="2"/><path d="M6 7v6a4 4 0 0 0 8 0V9a4 4 0 0 1 8 0v4M18 17v-4"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
  activity: '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
  refresh: '<path d="M20 7v5h-5M4 17v-5h5"/><path d="M6 7a7 7 0 0 1 11-2l3 3M4 16l3 3a7 7 0 0 0 11-2"/>',
  sidebar: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  spark: '<path d="m12 3 2.4 6.6L21 12l-6.6 2.4L12 21l-2.4-6.6L3 12l6.6-2.4L12 3Z"/>',
  code: '<path d="m8 6-5 6 5 6m8-12 5 6-5 6m-2.5-14-3 16"/>',
  arrow: '<path d="M5 12h14m-6-6 6 6-6 6"/>',
  send: '<path d="m5 12 14-7-4 14-3-5-7-2Zm7 2 7-9"/>',
  search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6Z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
  close: '<path d="m6 6 12 12M6 18 18 6"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
  alert: '<path d="M12 9v4m0 4h.01"/><path d="M10.3 3.9 1.8 18.2A2 2 0 0 0 3.5 21h17a2 2 0 0 0 1.7-2.8L13.7 3.9a2 2 0 0 0-3.4 0Z"/>',
  moon: '<path d="M20.35 15.35A8.5 8.5 0 0 1 8.65 3.65a8.5 8.5 0 1 0 11.7 11.7Z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M4.93 19.07l1.41-1.41m11.32-11.32 1.41-1.41"/>',
  copy: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
  expand: '<path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/>',
  collapse: '<path d="M4 14h6v6M20 10h-6V4M14 10l7-7M3 21l7-7"/>',
  download: '<path d="M12 3v12m0 0-4-4m4 4 4-4M4 19h16"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 10v6m0-9h.01"/>',
  repo: '<path d="M4 5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v14l-4-2.5L12 19l-4-2.5L4 19V5Z"/>',
};

const icon = name =>
  `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ICONS.file}</svg>`;

const $ = (selector, root = document) => root.querySelector(selector);
const esc = value =>
  String(value ?? "").replace(/[&<>"']/g, ch => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  }[ch]));

const TITLES = {
  chat: "学习对话",
  knowledge: "项目知识库",
  plans: "学习计划",
  goals: "岗位与目标",
  tasks: "任务台账",
};

const VIEW_ORDER = ["chat", "knowledge", "plans", "goals", "tasks"];

const STATUS_NAME = {
  succeeded: "已完成",
  completed: "已完成",
  failed: "失败",
  partially_succeeded: "部分完成",
  budget_stopped: "额度用尽",
  cancelled: "已取消",
  running: "运行中",
  queued: "排队中",
  pending: "待执行",
  interrupted: "已中断",
  blocked: "不可用",
  attempted: "调用中",
};

const WORKFLOW_NAME = {
  chat: "学习问答",
  jd_extract: "岗位要求提取",
  knowledge_build: "知识构建",
  project_discovery: "项目调研",
  learning_plan: "学习计划",
  project_analysis: "项目分析",
  desk_dialogue: "对话协调",
  desk_intent: "意图识别",
};

const INTENT_NAMES = {
  chat: "日常交流",
  progress: "查询进度",
  start: "开始学习",
  explain: "源码讲解",
  reexplain: "换个方式讲解",
  practice: "创建练习",
  assessment: "评估答案",
  plan: "生成计划",
  discover: "调研项目",
  change_goal: "调整目标",
  confirm_plan: "确认计划",
  submit_answer: "提交答案",
  advance: "推进模块",
  pause: "暂停",
  resume: "恢复",
  cancel: "取消",
  unknown: "需要澄清",
};

const STAGE_NAMES = {
  awaiting_repository: "等待指定学习仓库",
  awaiting_jd: "等待学习目标",
  awaiting_extraction: "等待提取岗位要求",
  extracting: "正在提取要求",
  awaiting_language_choice: "选择实现语言",
  awaiting_goal_confirmation: "确认目标与材料",
  awaiting_project_selection: "选择调研项目",
  building: "分析与独立审核",
  project_material_ready: "项目材料已审核",
  build_incomplete: "源码已固定，分析或审核未完成",
  planning: "生成计划",
  awaiting_plan_acceptance: "确认学习计划",
  tutoring: "模块学习",
  practicing: "等待提交答案",
  practice_submitted: "答案已提交",
  assessing: "正在评估答案",
  feedback: "反馈与复习",
  learning_completed: "本计划阅读流程已完成",
};

const AGENT_OPTIONS = [
  { value: "auto", label: "自动", title: "自动识别意图并分工" },
  { value: "dialogue", label: "协调", title: "与对话协调 Agent 交流" },
  { value: "tutor", label: "教学", title: "直接向源码教学 Agent 提问" },
];

const state = {
  view: "chat",
  data: null,
  cid: null,
  conversation: null,
  selected: new Set(),
  filter: "all",
  search: "",
  draft: "",
  studyPublication: null,
  useModel: true,
  agent: "auto",
  sending: false,
  polling: false,
  goals: null,
  historyLimit: 18,
  runs: [],
  dialogPub: null,
  source: null,
  sourceWide: false,
  theme: "light",
  paletteQuery: "",
  paletteIndex: 0,
  paletteItems: [],
};

let followTimer;
let sourceDismissed = false;
let toastTimer = null;
let conversationRevision = 0;
let detailRevision = 0;
let overviewRevision = 0;
let needsDetailRefresh = false;
let lastDetailRead = 0;
const requests = new Map();

function hydrate(root = document) {
  root.querySelectorAll("[data-icon]").forEach(node => {
    node.innerHTML = icon(node.dataset.icon);
  });
}

/* ==========================================================================
   Theme & Desktop Shell Controls
   ========================================================================== */
function applyTheme(theme, persist = false) {
  state.theme = theme === "dark" ? "dark" : "light";
  document.documentElement.setAttribute("data-theme", state.theme);
  const meta = $("#meta-theme-color");
  if (meta) meta.setAttribute("content", state.theme === "dark" ? "#121413" : "#f7f6f2");
  const toggle = $("#theme-toggle");
  if (toggle) {
    toggle.innerHTML = icon(state.theme === "dark" ? "sun" : "moon");
    toggle.title = state.theme === "dark" ? "切换到浅色纸面主题" : "切换到深色墨盘主题";
  }
  if (persist) {
    try { localStorage.setItem("devtutor.theme", state.theme); } catch { /* ignore */ }
  }
}

function initTheme() {
  let saved = null;
  try { saved = localStorage.getItem("devtutor.theme"); } catch { /* ignore */ }
  if (saved === "light" || saved === "dark") {
    applyTheme(saved, false);
  } else {
    const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    applyTheme(prefersDark ? "dark" : "light", false);
  }
}

function isMobileWidth() {
  return window.matchMedia("(max-width: 760px)").matches;
}

function closeMobileSidebar() {
  $("#sidebar").classList.remove("open");
  $("#sidebar-scrim").hidden = true;
  $("#sidebar-toggle").setAttribute("aria-expanded", "false");
}

function toggleSidebar() {
  if (isMobileWidth()) {
    const opening = !$("#sidebar").classList.contains("open");
    $("#sidebar").classList.toggle("open", opening);
    $("#sidebar-scrim").hidden = !opening;
    $("#sidebar-toggle").setAttribute("aria-expanded", String(opening));
  } else {
    const collapsed = $("#app-frame").classList.toggle("sidebar-collapsed");
    $("#sidebar-toggle").setAttribute("aria-expanded", String(!collapsed));
  }
}

/* ==========================================================================
   API & Feedback Helpers
   ========================================================================== */
class DeskConnectionError extends Error {}

async function api(path, options = {}) {
  let response, body;
  try {
    response = await fetch("/desk" + path, {
      ...options,
      headers: {
        "X-CareerForge-Desk": "1",
        "Content-Type": "application/json",
        ...options.headers,
      },
    });
    body = await response.json();
  } catch (err) {
    if (!(err instanceof TypeError)) throw err;
    throw new DeskConnectionError("无法连接本地工作台，请检查服务后刷新。");
  }
  if (!response.ok) {
    let detail = body.detail ?? body.error ?? "请求未完成";
    if (typeof detail === "object") detail = detail?.message ?? "请检查输入内容，再提交一次。";
    throw new Error(String(detail));
  }
  return body;
}

const post = (path, body, headers) => api(path, { method: "POST", body: JSON.stringify(body), headers });

function toast(text) {
  clearTimeout(toastTimer);
  const el = $("#toast");
  el.textContent = text;
  el.hidden = false;
  toastTimer = setTimeout(() => { el.hidden = true; }, 3800);
}

function showError(text, conversationRead = "") {
  const box = $("#global-error");
  box.dataset.conversationRead = conversationRead;
  box.textContent = text;
  box.hidden = false;
}

function clearError() {
  $("#global-error").hidden = true;
}

function badge(status) {
  const kind = ["completed", "succeeded"].includes(status)
    ? "ok"
    : ["failed", "cancelled", "interrupted", "blocked"].includes(status)
      ? "fail"
      : ["running", "queued"].includes(status)
        ? "running"
        : "";
  return `<span class="badge ${kind}">${esc(STATUS_NAME[status] || status)}</span>`;
}

function heading(title, description, action = "") {
  return `<div class="page-header"><div><h2>${title}</h2>${description ? `<p class="page-subtitle">${description}</p>` : ""}</div>${action}</div>`;
}

function emptyState(title, description, action = "", iconName = "book") {
  return `<div class="empty-state"><div class="empty-icon">${icon(iconName)}</div><h3>${title}</h3><p>${description}</p>${action}</div>`;
}

function pubById(id) {
  return state.data?.publications.find(p => p.publication_id === id);
}

function planById(id) {
  return state.data?.plans.find(p => p.plan_id === id);
}

function selectConversation(id) {
  state.studyPublication = null;
  state.cid = id;
  try {
    if (id) sessionStorage.setItem("devtutor.activeConversation", id);
    else sessionStorage.removeItem("devtutor.activeConversation");
  } catch {
    // A browser that disables storage can still use the desk in this page.
  }
}

function activeJobs() {
  return state.data?.jobs.filter(j => j.status === "running") || [];
}

function preserveDraft() {
  const input = $("#question");
  if (input) state.draft = input.value;
}

/* ==========================================================================
   Data Loading & Navigation
   ========================================================================== */
const projectionReads = new Map();

function readProjection(path, revision) {
  const key = JSON.stringify([path, revision]);
  if (!projectionReads.has(key)) {
    projectionReads.set(key, api(path).finally(() => projectionReads.delete(key)));
  }
  return projectionReads.get(key);
}

async function loadOverview() {
  const revision = overviewRevision;
  const data = await readProjection("/overview?compact=true", revision);
  if (revision !== overviewRevision) return;
  if (!state.data && !state.cid) {
    try {
      const saved = sessionStorage.getItem("devtutor.activeConversation");
      if (saved && data.conversations.some(c => c.id === saved)) state.cid = saved;
    } catch {
      // Session storage is optional in private or embedded browsers.
    }
  }
  if (!state.data) {
    try {
      const saved = localStorage.getItem("devtutor.useModel");
      if (saved !== null) state.useModel = saved === "true";
    } catch { /* Browser storage may be unavailable. */ }
  }
  state.data = data;
  if (!state.data.model_configured) state.useModel = false;

  $("#knowledge-count").hidden = !state.data.publications.length;
  $("#knowledge-count").textContent = state.data.publications.length;
  const plansBadge = $("#plans-count");
  if (state.data.plans.length) {
    plansBadge.textContent = state.data.plans.length;
    plansBadge.hidden = false;
  } else {
    plansBadge.hidden = true;
  }

  const running = activeJobs().length;
  $("#tasks-pulse").hidden = running === 0;
  const liveBtn = $("#status-live-jobs");
  liveBtn.hidden = running === 0;
  if (running > 0) {
    $("#status-jobs-text").textContent = `${running} 项任务运行中`;
  }

  $("#model-name").textContent = state.data.model_configured ? state.data.model : "模型未配置";
  $("#connection-label").textContent = "本地服务已连接";
  $("#connection-dot").classList.remove("offline");

  const accountName = state.data.name || "我的学习空间";
  $("#account-name").textContent = accountName;
  $("#account-initial").textContent = accountName.slice(0, 1).toUpperCase();

  renderHistory();
}

function renderHistory() {
  const history = state.data?.conversations || [];
  const items = history.slice(0, state.historyLimit);
  $("#history").innerHTML = items.length
    ? items
        .map(
          c =>
            `<button class="history-item ${c.id === state.cid ? "selected" : ""}" data-conversation="${esc(c.id)}" title="${esc(c.title)}">${esc(c.title)}</button>`
        )
        .join("")
    : '<p class="history-empty">尚未创建学习会话。</p>';
  if (items.length < history.length) {
    $("#history").insertAdjacentHTML("beforeend", '<button class="history-item" data-action="more-history">显示更早的会话</button>');
  }
}

async function loadConversation(cid) {
  const revision = detailRevision;
  const current = () => revision === detailRevision && state.cid === cid && state.view === "chat";
  let detail;
  try {
    detail = await readProjection("/conversations/" + cid + "?compact=true", revision);
  } catch (err) {
    if (current() && err instanceof DeskConnectionError) needsDetailRefresh = true;
    throw err;
  }
  if (!current()) return false;
  needsDetailRefresh = false;
  lastDetailRead = performance.now();
  if ($("#global-error").dataset.conversationRead === cid) clearError();
  if (state.conversation !== detail) {
    state.conversation = detail;
    reconcileSource();
    refreshTurns();
  }
  return true;
}

async function navigate(view, { keepDraft = true } = {}) {
  if (!Object.hasOwn(TITLES, view)) view = "chat";
  if (keepDraft) preserveDraft();
  clearError();
  state.view = view;
  history.replaceState(null, "", "#" + view);
  $("#page-name").textContent = TITLES[view];
  document.querySelectorAll(".nav-item").forEach(btn => {
    btn.classList.toggle("active", btn.dataset.view === view);
  });
  closeMobileSidebar();
  render();

  const cid = state.cid;
  try {
    if (view === "chat" && cid) {
      if (await loadConversation(state.cid)) {
        preserveDraft();
        render();
      }
    }
    if (view === "goals") {
      state.goals = await api("/goals");
      if (state.view === view) render();
    }
    if (view === "tasks") {
      state.runs = await api("/runs");
      if (state.view === view) render();
    }
  } catch (err) {
    if (state.view === view && state.cid === cid) {
      showError(err.message, view === "chat" && err instanceof DeskConnectionError ? cid : "");
    }
  }
}

function disclosureChoices(root) {
  const choices = new Map();
  for (const item of root.querySelectorAll("details[data-disclosure]")) {
    if (item.open !== item.hasAttribute("data-default-open")) choices.set(item.dataset.disclosure, item.open);
  }
  return choices;
}

function restoreDisclosures(root, choices) {
  for (const item of root.querySelectorAll("details[data-disclosure]")) {
    item.toggleAttribute("data-default-open", item.open);
    if (choices.has(item.dataset.disclosure)) item.open = choices.get(item.dataset.disclosure);
  }
}

function refreshTurns() {
  const turns = $("#turns");
  if (!turns) return;
  const choices = disclosureChoices(turns);
  turns.innerHTML = turnsHTML();
  restoreDisclosures(turns, choices);
}

function render() {
  if (!state.data) return;
  const views = {
    chat: renderChat,
    knowledge: renderKnowledge,
    plans: renderPlans,
    goals: renderGoals,
    tasks: renderTasks,
  };
  const main = $("#main-content");
  const scope = JSON.stringify([state.view, state.cid]);
  const sameScope = main.dataset.scope === scope;
  const disclosures = sameScope ? disclosureChoices(main) : new Map();
  const treeTop = sameScope && $(".snapshot-tree")?.scrollTop;
  const chatTop = sameScope && $("#conversation-scroll")?.scrollTop;
  const codeTop = sameScope && $(".source-code")?.scrollTop;
  main.innerHTML = views[state.view]();
  if (treeTop && $(".snapshot-tree")) $(".snapshot-tree").scrollTop = treeTop;
  if (chatTop && $("#conversation-scroll")) $("#conversation-scroll").scrollTop = chatTop;
  if (codeTop && $(".source-code")) $(".source-code").scrollTop = codeTop;
  const reader = $("#conversation-scroll");
  if (reader) {
    reader.addEventListener("scroll", scheduleSourceFollow, { passive: true });
    scheduleSourceFollow();
  }
  main.dataset.scope = scope;
  restoreDisclosures(main, disclosures);
  hydrate(main);
}

/* ==========================================================================
   Chat View & Synchronized Source Folio Split-Pane
   ========================================================================== */
function composerHTML() {
  const material = state.studyPublication && pubById(state.studyPublication);
  const busy = state.sending;
  return `
    <div class="composer-dock">
      <div class="composer-wrap">
        ${material ? `<p class="form-help">当前提问材料：${esc(material.repository)} · <code>${esc(material.commit.slice(0, 12))}</code> · ${esc(material.title)}</p>` : ""}
        <form id="chat-form" class="composer">
          <label for="question" class="sr-only">学习问题或仓库地址</label>
          <textarea id="question" maxlength="10000" rows="2" aria-label="输入学习问题或 GitHub 仓库地址" placeholder="粘贴 GitHub 仓库地址，或写下你的学习问题…">${esc(state.draft)}</textarea>
          <div class="composer-toolbar">
            <div class="composer-controls">
              <select class="agent-select" id="agent-mode" aria-label="对话分工模式">
                ${AGENT_OPTIONS.map(opt =>
                  `<option value="${opt.value}" ${state.agent === opt.value ? "selected" : ""}>${opt.label}模式</option>`
                ).join("")}
              </select>
              <label class="ai-toggle" title="${esc(state.data.model_setup_hint || "关闭 AI 时仍可提交无需模型的本地学习动作")}">
                <input id="use-model" type="checkbox" ${state.useModel ? "checked" : ""} ${state.data.model_configured ? "" : "disabled"}>
                ${icon("spark")}
                <span>AI 协作</span>
                <span class="ai-budget-note">· 最多 ${state.agent === "auto" ? 80 : 40} 次</span>
              </label>
            </div>
            <button class="send-btn" type="submit" aria-label="发送" title="Enter 发送 · Shift + Enter 换行" ${busy ? "disabled" : ""}>
              ${busy ? '<span class="spinner"></span>' : icon("send")}
            </button>
          </div>
        </form>
        <div class="composer-hint submit-status" role="status" ${busy ? "" : "hidden"}>正在提交，等待本轮回执…</div>
      </div>
    </div>`;
}

function workflowGuide() {
  return `<details class="workflow-guide" data-disclosure="workflow-guide">
    <summary>学习流程</summary>
    <p>确定学习目标 → 分析源码并审核材料 → 确认计划 → 按模块学习、练习与评估 → 确认阅读并查看进度</p>
  </details>`;
}

function freshDeskHTML() {
  const hasPlan = state.data.plans.some(plan => plan.active_version_id);
  return `
    <section class="fresh-desk">
      <div class="desk-center">
        <header class="desk-intro">
          <img src="/assets/mark.svg" alt="" width="36" height="36">
          <h1>你想研读什么？</h1>
        </header>
        ${composerHTML()}
        <div class="desk-starters">
          <button data-view="goals">${icon("target")} 从岗位要求开始</button>
          ${hasPlan ? `<button data-view="plans">${icon("route")} 继续学习计划</button>` : ""}
        </div>
        ${workflowGuide()}
      </div>
    </section>`;
}

function blockList(turn) {
  const blocks = new Map();
  for (const event of turn.events || []) {
    const p = event.payload || {};
    if (event.type === "answer.block.validated") {
      blocks.set(p.block_id, { ...p.content, block_id: p.block_id });
    }
    if (["answer.evidence_invalidated", "answer.block.retracted"].includes(event.type)) {
      blocks.delete(p.block_id);
    }
  }
  return [...blocks.values()];
}

function citationButton(c, turnIndex, blockIndex, index, blockId) {
  const active =
    state.source &&
    !state.source.noCitation &&
    state.source.blockId === blockId &&
    state.source.index === index;
  const path = c.path || "源码";
  return `<button class="citation-chip ${active ? "is-active" : ""}" data-action="citation" data-turn="${turnIndex}" data-block="${blockIndex}" data-index="${index}" title="${esc(path)} (L${esc(c.start_line)}–L${esc(c.end_line)})">${icon("code")}<span class="citation-chip-text">${esc(path)}:L${esc(c.start_line)}–L${esc(c.end_line)}</span></button>`;
}

function reviewedSupplementHTML(action) {
  const gap = action.gap_supplement;
  if (!gap || gap.resolved || action.status === "running") return "";
  return (gap.publication_ids || []).map(id => {
    const material = pubById(id);
    if (!material || material.source_id !== gap.source_id || material.commit !== gap.commit) return "";
    const facts = material.facts.map(fact => `<li>${esc(fact.text)}${(fact.conditions || []).map(c => `<div class="condition-box">${esc(c)}</div>`).join("")}</li>`).join("");
    const locations = material.citations.map(c => `${esc(c.path)}:L${esc(c.start_line)}–L${esc(c.end_line)}`).join(" · ");
    return `<div class="answer-block is-fact"><div class="block-kicker">${icon("check")}本轮补证已审核的部分</div>
      <ul>${facts}</ul>
      <button class="btn-ghost btn-sm" data-action="publication" data-id="${esc(id)}">对照源码阅读</button>
      <details><summary>源码位置与适用边界</summary><p>${locations}</p>${material.limitations.map(l => `<p>${esc(l)}</p>`).join("")}</details>
    </div>`;
  }).join("");
}

function freshnessHTML(review) {
  const labels = {
    stale: "源码已变更，待复核",
    remapped: "引用已定位到新版本",
    still_valid: "新版本复核通过",
    needs_revision: "复核后需要修订",
    invalid: "新版本缺少依据",
  };
  const locate = citation => citation
    ? `${esc(citation.path)}:${esc(citation.start_line)}–${esc(citation.end_line)}`
    : "无对应位置";
  return (review || []).map(unit => `<details class="answer-block">
    <summary>${esc(labels[unit.status])} · ${esc(unit.title)}</summary>
    <p><code>${esc(unit.old_commit.slice(0, 12))}</code> → <code>${esc(unit.new_commit.slice(0, 12))}</code></p>
    ${unit.citations.map(citation => `<p>${locate(citation.before)} → ${locate(citation.after)}</p>
      ${citation.hunks.length ? `<small>变更行 ${citation.hunks.map(hunk =>
        `−${esc(hunk.old_start)},${esc(hunk.old_count)} → +${esc(hunk.new_start)},${esc(hunk.new_count)}`
      ).join(" · ")}</small>` : ""}
      <pre>${esc(citation.before.quote)}</pre>
      ${citation.after ? `<pre>${esc(citation.after.quote)}</pre>` : ""}`).join("")}</details>`).join("");
}

function turnsHTML() {
  const turns = state.conversation?.turns || [];
  const actions = state.conversation?.actions || [];
  const teachingReceipts = new Map(actions.filter(a => !a.reply && a.turn_id).map(a => [a.turn_id, a]));
  const rendered = turns.map((turn, ti) => {
    const blocks = blockList(turn);
    const job = state.data.jobs.find(j => j.turn_id === turn.id);
    const receipt = teachingReceipts.get(turn.id);
    const interrupted = job?.status === "interrupted";
    const blockHTML = blocks
      .map((b, bi) => {
        const isFact = b.kind === "repository_fact";
        const isGap = b.kind === "evidence_gap";
        const cls = isFact ? "is-fact" : isGap ? "is-gap" : "";
        const kicker = isFact
          ? `<div class="block-kicker">${icon("check")}已审核事实</div>`
          : isGap
            ? `<div class="block-kicker">${icon("alert")}证据缺口</div>`
            : "";
        const cites = b.citations?.length
          ? `<div class="citations"><span class="citation-label">源码定位</span>${b.citations.map((c, ci) => {
              const button = citationButton(c, ti, bi, ci, b.block_id);
              const claim = b.citation_claims?.[c.citation_id];
              return claim && claim !== b.text
                ? `<div>${button}<small>${esc(claim)}</small></div>`
                : button;
            }).join("")}</div>`
          : "";
        return `<div class="answer-block ${cls}">${kicker}<div class="block-prose">${esc(b.text || b.question || b.message || "")}</div>${cites}</div>`;
      })
      .join("");

    const pendingHTML =
      ["queued", "running"].includes(turn.status) && !interrupted
        ? '<div class="pending-banner"><span class="spinner"></span>正在检索材料、生成讲解并核对源码依据…</div>'
        : "";

    const errHTML =
      ["failed", "blocked", "cancelled", "interrupted"].includes(turn.status) || interrupted
        ? `<div class="inline-error">${
            interrupted
              ? "上次执行已中断，未自动重复模型调用。"
              : "请先查看本轮已保存的内容，再指出需要继续讲解的部分。"
          }</div>`
        : "";

    const emptyReply =
      turn.status === "completed" && !blocks.length
        ? '<p class="muted">该轮暂无可展示的回答内容。</p>'
        : "";

    return {
      time: turn.events?.[0]?.occurred_at || "",
      html: `<article class="turn" id="lesson-${esc(turn.id)}" tabindex="-1"${receipt ? ` data-request-id="${esc(receipt.request_id)}" data-status="${esc(receipt.status)}"` : ""}>
        <div class="user-bubble-row"><div class="user-bubble">${esc(turn.status !== "blocked" && receipt ? receipt.question : turn.question)}</div></div>
        <div class="assistant-head"><img src="/assets/mark.svg" alt=""><span class="assistant-role">教学 Agent</span>${receipt && ["partially_succeeded", "cancelled"].includes(receipt.status) ? badge(receipt.status) : ""}</div>
        ${blockHTML}${freshnessHTML(turn.freshness)}${pendingHTML}${errHTML}${emptyReply}
      </article>`,
    };
  });

  for (const action of actions) {
    if (!action.reply && turns.some(turn => turn.id === action.turn_id)) continue;
    const roleLabel = ["dialogue", "intent"].includes(action.agent)
      ? "对话协调 Agent"
      : "学习流程回执";
    const intentsHTML = action.routing
      ? `<div class="receipt-meta">意图路由：${(action.routing.intents || []).map(i => esc(INTENT_NAMES[i] || i)).join(" → ")}</div>`
      : "";
    const recap = (state.conversation?.recent_lessons || [])
      .filter(lesson => action.lesson_ids?.includes(lesson.turn_id))
      .map(lesson => `<p>${esc(lesson.summary)} ${esc(lesson.location || "")}</p>`).join("");
    const failed = ["failed", "interrupted"].includes(action.status);
    const previous = turns.find(turn => turn.id === action.reused_turn_id && turn.status === "completed")
      || (failed && turns.findLast(turn => turn.status === "completed" && turn.question === action.question
        && state.conversation.recent_lessons?.some(lesson => lesson.turn_id === turn.id)));
    const recovery = previous
      ? `<button class="btn-ghost btn-sm" data-action="prior-lesson" data-id="${esc(previous.id)}">查看原讲解和引用</button>`
      : failed && action.question && ["workflow", "tutor", "intent", "dialogue"].includes(action.agent)
        ? `<button class="btn-ghost btn-sm" data-action="restore-question" data-id="${esc(action.request_id)}">取回原问题</button>` : "";
    const assessment = state.conversation?.flow?.assessment;
    const assessmentRecap = action.assessment_ref && assessment?.run_id === action.assessment_ref && assessment.result
      ? `<p>已提交的练习：${esc(assessment.prompt || "本模块理解练习")}</p><ul>${assessment.result.rubric_item_decisions.map(item =>
        `<li>${item.outcome === "demonstrated" ? "已体现" : "仍需复习"}：${esc(item.explanation)}</li>`
      ).join("")}</ul><p>这次评估仅依据这份作答，独立完成新任务的能力仍待验证。</p>` : "";
    const renewalHTML = action.renewal_notice
      ? `<div class="receipt-meta">${esc(action.renewal_notice)}</div>`
      : "";
    rendered.push({
      time: action.created_at || "",
      html: `<article class="turn" data-request-id="${esc(action.request_id || "")}" data-status="${esc(action.status)}">
        <div class="user-bubble-row"><div class="user-bubble">${esc(action.question)}</div></div>
        <div class="assistant-head"><img src="/assets/mark.svg" alt=""><span class="assistant-role">${roleLabel}</span>${action.status === "running" ? '<span class="tag verified">运行中</span>' : ["partially_succeeded", "cancelled"].includes(action.status) ? badge(action.status) : ""}</div>
        ${reviewedSupplementHTML(action)}<div class="receipt-body"><div class="receipt-text">${esc(action.reply)}</div>${recap}${assessmentRecap}${recovery}${renewalHTML}${intentsHTML ? `<details class="receipt-details" data-disclosure="route-${esc(action.request_id)}"><summary>路由详情</summary>${intentsHTML}</details>` : ""}</div>
      </article>`,
    });
  }

  return rendered.sort((a, b) => a.time.localeCompare(b.time)).map(x => x.html).join("") + flowHTML();
}

function requirementItems(value) {
  if (Array.isArray(value)) return value.flatMap(requirementItems);
  if (!value || typeof value !== "object") return [];
  if (value.technology) return [value];
  return Object.values(value).flatMap(requirementItems);
}

function learningStageLabel(conversation) {
  const stage = conversation?.flow?.status?.milestone;
  if (stage === "awaiting_jd" && conversation.recent_lessons?.length) return "项目自主学习";
  return STAGE_NAMES[stage] || "学习进度";
}

function flowHTML() {
  if (state.conversation?.flowPending) return '<section class="flow-card" role="status">正在同步本轮的学习状态…</section>';
  const f = state.conversation?.flow || {};
  const v = f.status || {};
  const plan = f.plan;
  const version = plan?.versions.at(-1);
  const actions = state.conversation?.actions || [];
  const liveJobs = actions.filter(a => a.status === "running");
  for (const job of activeJobs()) {
    if (job.conversation_id === state.cid && !actions.some(a => a.request_id === job.request_id)) liveJobs.push(job);
  }
  const busy = liveJobs.length > 0 || (v.active_stages || []).length > 0;
  const command = (label, text, versionId = "", primary = false) =>
    `<button class="${primary ? "btn-primary" : "btn-secondary"} btn-sm" data-action="flow-command" data-command="${esc(text)}" data-version="${esc(versionId)}" ${busy && text !== "查询学习进度" ? "disabled" : ""}>${esc(label)}</button>`;

  let html = `<section class="flow-card" id="learning-flow" tabindex="-1" aria-label="当前学习流程">
    <div class="flow-card-head">
      <div>
        <h3>${esc(learningStageLabel(state.conversation))}</h3>
      </div>
      ${command("查询进度", "查询学习进度")}
    </div>`;

  html += workflowGuide();
  const lessons = state.conversation?.recent_lessons || [];
  if (lessons.length) {
    html += `<details data-disclosure="lesson-recap"><summary>最近讲过（${lessons.length}）</summary>${lessons.map(lesson =>
      `<p><strong>${esc(lesson.question)}</strong><br>${esc(lesson.summary)} ${esc(lesson.location || "")}${lesson.partial ? " · 仍有待补内容" : ""}</p>`
    ).join("")}</details>`;
  }

  if (v.workflow_id) {
    html += `<div class="flow-meta">已发布 ${v.publication_count || 0} 份材料 · 已消耗 ${v.calls_consumed || 0} 次模型调用 · 状态 ${esc(v.control_state)}</div>`;
  }

  const project = v.project_context;
  if (project?.source_id && project.commit) {
    html += `<p class="form-help">当前学习仓库：${esc(project.repository_url)} · 固定版本 <code title="${esc(project.commit)}">${esc(project.commit.slice(0, 12))}</code></p>`;
  }

  if (liveJobs.length) {
    html += `<div class="pending-banner" role="status" aria-live="polite"><span class="spinner"></span><span>${liveJobs
      .map(j =>
        j.agent === "intent"
          ? "正在识别意图与上下文"
          : j.agent === "dialogue"
            ? "对话协调 Agent 正在回复"
            : "学习工作流正在后台运行"
      )
      .join("；")}，每 2.5 秒自动更新。</span></div>`;
  }
  if (f.error) html += `<div class="inline-error">${esc(f.error.message)}</div>`;
  const lastProjectRequest = actions.findLast(a => a.workflow_id === v.workflow_id && a.project_question);
  const attempt = lastProjectRequest?.project_question.status === "needs_evidence" ? lastProjectRequest : null;
  const stoppedProject = v.milestone === "building" && !busy && !v.publication_count && attempt
    && project?.last_build?.workflow_id === v.workflow_id
    && ["failed", "partially_succeeded", "budget_stopped"].includes(project.last_build.status);
  if (v.milestone === "build_incomplete" || stoppedProject) {
    if (attempt && project?.source_id) {
      if (attempt.project_question.repeated_question) {
        if (/^https:\/\/github\.com\/[\w.-]+\/[\w.-]+$/.test(project.repository_url) && /^[a-f0-9]{40}$/i.test(project.commit)) {
          html += `<a class="btn-secondary btn-sm" href="${esc(project.repository_url)}/tree/${esc(project.commit)}" target="_blank" rel="noopener noreferrer">打开此版本源码</a>`;
        }
      } else {
        html += `<div class="flow-actions">${command("重试原问题", attempt.question, "", true)}</div>`;
      }
    } else if (v.source_ids?.length === 1) {
      html += `<div class="flow-actions">${command("复用固定源码重试", "补证重试", "", true)}</div>`;
    } else {
      html += '<p class="form-help">请确认仓库地址可访问，再选择要学习的项目。</p>';
    }
  }
  if (v.active_stages?.length) {
    html += v.active_stages
      .map(x => `<div class="pending-banner"><span class="spinner"></span><span>${esc(x.label)} · ${esc(STATUS_NAME[x.status] || x.status)}</span></div>`)
      .join("");
  }

  if (v.source_jd_revision_id && !v.goal_version_id) {
    html += `<div class="flow-actions">${command("提取岗位要求", "确认提取", "", true)}</div>`;
  }

  if (f.goal) {
    html += `<details class="flow-details" data-disclosure="requirements" ${version ? "" : "open"}><summary>已提取的岗位要求</summary><div class="requirements">${requirementItems(f.goal.requirements)
      .map(r => `<span class="tag">${esc(r.technology)} · ${esc(r.depth || "深度未指定")}</span>`)
      .join("")}</div></details>`;
  }

  if (f.goal_addendum) {
    const a = f.goal_addendum;
    html += `<details class="flow-details" open><summary>岗位之外的新增学习目标</summary><div class="requirements">${a.topics
      .map(t => `<span class="tag">${esc(t)}${t === a.latest_topic && a.depth ? " · " + esc(a.depth) : ""}</span>`)
      .join("")}</div></details>`;
  }

  if (v.language_question) {
    html += `<div class="flow-section"><p>${esc(v.language_question)}</p><div class="flow-actions">${command("选择 Python", "实现语言选择 Python", "", true)}</div></div>`;
  }

  if (v.milestone === "awaiting_repository") {
    html += '<p class="form-help">把想学习的 GitHub 仓库地址发到当前对话即可。</p>';
  } else if (!v.goal_version_id && v.milestone === "awaiting_goal_confirmation" && v.target?.startsWith("https://github.com/")) {
    html += `<p class="form-help">当前学习仓库：${esc(v.target)}</p><div class="flow-actions">${command("确认目标并构建知识（最多 32 次）", "确认目标", "", true)}</div>`;
  } else if (v.waiting_user_action === "select_compatible_material") {
    html += '<p class="form-help">已审核的材料未满足所选实现语言要求。请在输入框发送匹配语言的仓库地址，再确认新的构建范围。</p>';
  } else if (v.goal_version_id && !version && !["awaiting_language_choice", "build_incomplete"].includes(v.milestone)) {
    html += `<div class="flow-actions">${command("调研候选项目（最多 32 次）", "搜项目并入库")}${command("确认目标并构建知识（最多 32 次）", "确认目标", "", true)}</div>`;
  }

  if (f.projects?.length) {
    html += `<details class="flow-details" data-disclosure="projects" ${version ? "" : "open"}><summary>候选项目 · 选择固定提交继续分析</summary>${f.projects
      .map(
        p =>
          `<div class="candidate-row"><span><strong>${esc(p.repository)}</strong><small>${esc(p.commit || p.commit_sha || "")}</small></span><button class="btn-secondary btn-sm" data-action="flow-build-source" data-source="${esc(p.source_id)}" ${busy ? "disabled" : ""} title="使用本次授权分析固定版本；有可补充的审核缺口时最多补证一次">分析并审核</button></div>`
      )
      .join("")}</details>`;
  }

  if (!version && state.data.publications.length) {
    html += `<details class="flow-details" data-disclosure="material-selection"><summary>从已有的 ${state.data.publications.length} 份审核材料生成计划</summary>
      <div class="flow-material-list">${state.data.publications
        .map(
          p =>
            `<label><input type="checkbox" data-select="${esc(p.publication_id)}" ${state.selected.has(p.publication_id) ? "checked" : ""}><span>${esc(p.title)}<small>${esc(p.repository)}</small></span></label>`
        )
        .join("")}</div>
      <button class="btn-primary btn-sm" data-action="flow-plan" ${busy ? "disabled" : ""}>按所选材料生成计划</button>
    </details>`;
  }

  if (version) {
    html += `<div class="flow-section">
      <h4>${esc(version.title)}</h4>
      <span class="tag ${version.accepted ? "verified" : "amber"}">${version.accepted ? "已启用" : "待确认"} · 第 ${version.version} 版</span>
      <details class="flow-details" data-disclosure="modules-${esc(version.version_id)}" ${version.accepted ? "" : "open"}>
        <summary>模块目录 · ${version.modules.length}</summary>
        <ol>${version.modules.map(m => {
          const source = pubById(m.content.publication_id);
          const repo = source?.repository || m.content.citations?.[0]?.repository;
          const fact = m.content.focused_facts?.[0];
          return `<li>${repo ? `<strong>${esc(repo)}</strong> · ` : ""}${esc(m.content.title || "材料暂不可用")}
            ${m.available && fact ? `<p>${esc(fact.text)}</p>` : ""}
            ${source ? `<button class="btn-ghost btn-sm" data-action="publication" data-id="${esc(source.publication_id)}">查看材料与源码</button>` : ""}</li>`;
        }).join("")}</ol>
        ${version.uncovered_goal_requirements?.length ? `<p>材料尚未完整覆盖的目标</p><ul>${version.uncovered_goal_requirements.map(gap => `<li>${esc(gap.requirement?.quote || gap.text)}</li>`).join("")}</ul>` : ""}
      </details>
      <div class="flow-actions">
        ${!version.accepted ? command("确认此版本并开始学习", "确认学习计划", version.version_id, true)
          : v.milestone !== "learning_completed" ? command("开始当前模块讲解", "开始讲解", "", true) : ""}
        ${version.accepted && v.milestone !== "learning_completed" ? command("开始练习", "开始练习") + command("换个方式再讲", "开始讲解，请用一个具体例子换个方式讲解当前模块") : ""}
      </div>
    </div>`;
  }

  const spec = f.activity?.specification;
  if (spec) {
    html += `<div class="flow-section">
      <h4>当前模块练习</h4>
      <p>${esc(spec.prompt || spec.question || "")}</p>
      <ul>${(spec.rubric || []).map(r => `<li>${esc(r.criterion)}</li>`).join("")}</ul>
      <p class="form-help">在输入框以「提交答案：你的解释」提交完整回答。</p>
      <div class="flow-actions">
        ${f.attempt?.state === "submitted" ? `<span class="tag verified">答案已保存</span>${command("评估我的答案", "评估我的答案", "", true)}` : '<button class="btn-secondary btn-sm" data-action="flow-answer">填写答案</button>'}
      </div>
    </div>`;
  }

  if (f.assessment) {
    const r = f.assessment.result;
    html += `<div class="flow-section">
      <h4>${f.assessment.historical ? "最近一次练习反馈（历史）" : "练习反馈"} · ${esc(STATUS_NAME[f.assessment.status] || f.assessment.status)}</h4>
      ${
        r
          ? (r.rubric_item_decisions || [])
              .map(x => {
                const sameAttempt = f.attempt?.attempt_id === r.attempt_id;
                const facts = sameAttempt ? (spec?.facts || []).filter(fact => x.fact_atom_ids?.includes(fact.fact_atom_id)) : [];
                return `<p><span class="tag ${x.outcome === "demonstrated" ? "verified" : "amber"}">${esc({ demonstrated: "已体现", not_yet: "待补充", unknown: "尚不确定" }[x.outcome] || x.outcome)}</span> ${esc(x.explanation)}</p>
                  ${x.submission_quote ? `<blockquote>你的作答：${esc(x.submission_quote)}</blockquote>` : ""}
                  ${facts.map(fact => `<p>对照材料：${esc(fact.text)}</p>`).join("")}`;
              })
              .join("")
          : "<p>等待评估结果；若失败可重新发起评估。</p>"
      }
      ${r?.rubric_item_decisions?.some(x => x.outcome !== "demonstrated") ? '<p>复习步骤：打开本次材料的源码定位，找出遗漏的条件，分别解释条件成立和不成立时的结果，再开始练习。</p>' : ""}
      <p class="form-help">模型评估仅作复核参考，不会自动判定能力掌握。</p>
    </div>`;
  }

  const teachingModule = f.teaching?.module;
  const sourceModule = plan?.versions.find(row => row.version_id === teachingModule?.version_id)
    ?.modules.find(row => row.module_id === teachingModule.module_id);
  if (sourceModule?.available && pubById(sourceModule.content.publication_id)) {
    html += `<div class="flow-actions"><button class="btn-secondary btn-sm" data-action="publication" data-id="${esc(sourceModule.content.publication_id)}">${icon("code")} 查看本次教学材料与源码定位</button></div>`;
  }

  const requiredKind = f.teaching?.ack_requirements?.required_submitted_attempt_kind;
  const hasRequiredAttempt = !requiredKind || (
    f.attempt?.state === "submitted" && f.attempt.evidence_available &&
    f.attempt.activity_id === f.activity?.activity_id &&
    spec?.kind === requiredKind && spec.module_id === teachingModule?.module_id
  );
  if (f.teaching?.can_acknowledge_module && !hasRequiredAttempt) {
    html += '<p class="form-help">完成当前模块的练习并提交答案后，即可确认阅读。</p>';
  }
  if (f.teaching?.can_acknowledge_module && hasRequiredAttempt) {
    const incomplete = f.teaching.delivery.requires_incomplete_acceptance;
    html += `<div class="flow-actions">${command(
      incomplete ? "接受材料缺口，确认阅读完成并进入下一模块" : "确认阅读完成，进入下一模块",
      incomplete ? "接受材料缺口并确认阅读完成，进入下一模块" : "确认阅读完成，进入下一模块",
      "",
      true
    )}</div>`;
  }

  if (f.module_ack) {
    const next = plan?.versions.find(row => row.version_id === f.module_ack.version_id)
      ?.modules.find(row => row.module_id === f.module_ack.next_active_module_id);
    if (next?.available) html += `<p>已切换至模块「${esc(next.content.title)}」。</p>`;
    html += `<div class="flow-actions"><span class="tag verified">已记录模块阅读完成 · ${f.module_ack.next_active_module_id ? "可继续下一模块" : "本计划阅读流程已完成"}</span></div>`;
  }

  html += "</section>";
  return html;
}

function sourceTreeHTML(file, expanded) {
  const root = new Map();
  for (const path of file.paths) {
    let children = root;
    const parts = path.split("/");
    parts.forEach((name, index) => {
      if (!children.has(name)) {
        children.set(name, { name, path: parts.slice(0, index + 1).join("/"), children: new Map() });
      }
      children = children.get(name).children;
    });
  }
  function branch(children) {
    const rows = [...children.values()].sort((a, b) =>
      Number(b.children.size > 0) - Number(a.children.size > 0) || a.name.localeCompare(b.name)
    );
    return rows.map(node => {
      const path = esc(node.path);
      if (node.children.size) {
        return `<details data-folder="${path}" ${expanded.has(node.path) ? "open" : ""}><summary>${esc(node.name)}</summary><div class="tree-children">${branch(node.children)}</div></details>`;
      }
      return `<button type="button" data-action="snapshot-file" data-path="${path}" title="${path}" ${node.path === file.path ? 'aria-current="true"' : ""}>${icon("file")}${esc(node.name)}</button>`;
    }).join("");
  }
  return `<nav class="snapshot-tree" aria-label="项目文件目录">${branch(root)}</nav>`;
}

function sourceFolioHTML() {
  const selected = state.source;
  const t = selected.target;
  const header = `
    <div class="folio-head">
      <div class="folio-head-title">
        ${icon("code")}
        <h3 id="source-title">项目源码 · 只读</h3>
      </div>
      <div class="folio-head-actions">
        <button class="icon-btn" data-action="toggle-source-width" title="${state.sourceWide ? "恢复标准宽度" : "加宽源码视图"}" aria-label="调整源码视图宽度">
          ${icon(state.sourceWide ? "collapse" : "expand")}
        </button>
        <button class="icon-btn" data-action="close-source" title="关闭源码面板 (⌘\\)" aria-label="关闭源码面板">
          ${icon("close")}
        </button>
      </div>
    </div>`;

  let body = '<div class="pending-banner"><span class="spinner"></span>正在校验并读取固定版本源码…</div>';
  if (selected.error) {
    body = `<div class="inline-error" role="alert">源码暂不可用：${esc(selected.error)}</div>`;
  }

  if (t) {
    const file = t.workspace;
    const cited = !selected.noCitation && file.path === t.path;
    const valid = /^[a-f0-9]{40}$/i.test(t.commit) && /^[\w.-]+\/[\w.-]+$/.test(t.repository);
    const url = valid
      ? `https://github.com/${t.repository}/blob/${t.commit}/${t.path.split("/").map(encodeURIComponent).join("/")}#L${t.start_line}-L${t.end_line}`
      : null;

    body = `
      <div class="folio-meta-card">
        <div class="folio-repo-row">
          <span class="folio-repo">${esc(t.repository)}</span>
          <span class="tag verified">快照已校验</span>
        </div>
        ${sourceTreeHTML(file, selected.expanded)}
        <div class="folio-commit-strip"><span>@${esc(t.commit.slice(0, 10))}</span><span>${file.paths.length} 个文件</span></div>
      </div>
      <div class="folio-code-frame">
        <div class="folio-code-bar">
          <span class="folio-path">${esc(file.path)}</span>
          ${cited ? `<button class="folio-copy-btn" data-action="copy-source" title="复制高亮源码片段">${icon("copy")}<span>复制片段</span></button>` : ""}
        </div>
        <div class="source-code" tabindex="0" aria-label="只读源码 ${esc(file.path)}">
          <pre>${file.lines.map((line, i) => {
            const n = i + 1;
            const highlight = cited && n >= t.start_line && n <= t.end_line;
            return `<span class="ide-line ${highlight ? "source-line" : ""}"><span class="line-number" aria-hidden="true">${n}</span><code>${esc(line) || " "}</code></span>`;
          }).join("")}</pre>
        </div>
      </div>

      <div class="folio-foot">
        <span class="muted">${cited ? `讲解引用 · L${t.start_line}–L${t.end_line}` : selected.noCitation ? "本段没有源码引用" : "正在浏览项目文件"}</span>
        ${!cited && !selected.noCitation ? '<button class="btn-ghost btn-sm" data-action="return-citation">返回讲解位置</button>' : ""}
        ${url && cited ? `<a class="btn-ghost btn-sm" href="${esc(url)}" target="_blank" rel="noopener noreferrer">在 GitHub 查看 ↗</a>` : ""}
      </div>

      <details class="source-hashes">
        <summary>来源与完整性校验 (SHA-256)</summary>
        <dl>
          <dt>Commit</dt><dd>${esc(t.commit)}</dd>
          <dt>Source ID</dt><dd>${esc(t.source_id)}</dd>
          <dt>引用文件 SHA-256</dt><dd>${esc(t.display.file_sha256)}</dd>
          <dt>引用片段 SHA-256</dt><dd>${esc(t.display.text_sha256)}</dd>
        </dl>
      </details>`;
  }

  return `<aside class="source-folio" aria-labelledby="source-title">${header}<div class="folio-body">${body}</div></aside>`;
}

function renderChat() {
  const splitClass = `chat-split ${state.source ? "with-source" : ""} ${state.source && state.sourceWide ? "source-wide" : ""}`;
  if (!state.cid) {
    return `<div class="${splitClass}"><section class="chat-pane">${freshDeskHTML()}</section>${state.source ? sourceFolioHTML() : ""}</div>`;
  }

  const title =
    state.conversation?.actions?.[0]?.question ||
    state.conversation?.turns?.[0]?.question ||
    "学习对话";

  return `
    <div class="${splitClass}">
      <section class="chat-pane">
        <div class="conversation-scroll" id="conversation-scroll">
          <div class="conversation-inner">
            <div class="conversation-header">
              <h2 title="${esc(title)}">${esc(title)}</h2>
              <button class="btn-ghost btn-sm" data-action="new-chat">${icon("plus")}<span>新对话</span></button>
            </div>
            <div id="turns">${state.conversation ? turnsHTML() : '<div class="loading-page"><span class="spinner"></span>正在读取会话记录…</div>'}</div>
          </div>
        </div>
        ${state.conversation && !state.conversation.flowPending ? `<div class="flow-jump"><button class="btn-ghost btn-sm" data-action="show-flow">${icon("route")} 查看当前学习流程</button></div>` : ""}
        ${composerHTML()}
      </section>
      ${state.source ? sourceFolioHTML() : ""}
    </div>`;
}

/* ==========================================================================
   Knowledge, Plans, Goals, Tasks Views
   ========================================================================== */
function renderKnowledge() {
  const all = state.data.publications;
  const query = state.search.trim().toLowerCase();
  const filtered = all.filter(p => {
    const matchType =
      state.filter === "all" ||
      (state.filter === "architecture" ? p.unit_type === "architecture" : p.unit_type !== "architecture");
    const haystack = `${p.title} ${p.repository} ${(p.topic_links || []).map(t => t.topic_key).join(" ")}`.toLowerCase();
    return matchType && haystack.includes(query);
  });

  const repoCount = new Set(all.map(p => p.repository)).size;

  return `
    <div class="page">
      ${heading(
        "项目知识库",
        "已审核的源码材料",
        all.length ? `<span class="count-note">${all.length} 份材料 · ${repoCount} 个仓库</span>` : ""
      )}
      ${all.length ? `<div class="toolbar">
        <div class="search-well">
          ${icon("search")}
          <input id="knowledge-search" aria-label="搜索知识或项目" placeholder="按标题、仓库名或技术主题筛选…" value="${esc(state.search)}">
        </div>
        <div class="filter-tabs" role="tablist" aria-label="材料类型筛选">
          <button data-filter="all" class="${state.filter === "all" ? "active" : ""}">全部材料</button>
          <button data-filter="architecture" class="${state.filter === "architecture" ? "active" : ""}">架构理解</button>
          <button data-filter="implementation" class="${state.filter === "implementation" ? "active" : ""}">实现细节</button>
        </div>
      </div>` : ""}
      ${
        filtered.length
          ? `<div class="knowledge-grid">${filtered
              .map(
                p => `
                <article class="knowledge-card">
                  <div class="knowledge-card-top">
                    <span class="repo-mono" title="${esc(p.repository)}">${esc(p.repository)}</span>
                    <label class="select-check"><input type="checkbox" data-select="${esc(p.publication_id)}" ${state.selected.has(p.publication_id) ? "checked" : ""}>加入计划</label>
                  </div>
                  <h3>${esc(p.title)}</h3>
                  <p class="knowledge-excerpt">${esc(p.facts[0]?.text || "打开查看已审核的核心事实与源码依据")}</p>
                  <div class="card-tags">
                    <span class="tag">${p.unit_type === "architecture" ? "架构理解" : "实现细节"}</span>
                    <span class="tag tabular">${p.citations.length} 处源码引用</span>
                  </div>
                  <div class="card-actions">
                    <button class="btn-ghost btn-sm" data-action="publication" data-id="${esc(p.publication_id)}">阅读材料 ${icon("arrow")}</button>
                    <button class="btn-secondary btn-sm" data-action="ask-publication" data-id="${esc(p.publication_id)}">围绕提问</button>
                  </div>
                </article>`
              )
              .join("")}</div>`
          : emptyState(
              all.length ? "没有找到匹配材料" : "知识库还没有发布材料",
              all.length ? "尝试更换仓库名或更简短的技术关键词。" : "在学习对话中输入 GitHub 项目地址，系统分析审核后会自动沉淀到这里。",
              all.length ? "" : '<button class="btn-primary" data-view="chat">去对话导入项目</button>',
              "book"
            )
      }
      ${
        state.selected.size
          ? `<div class="selection-bar"><span>已选择 <strong class="tabular">${state.selected.size}</strong> 份知识材料</span><button class="btn-primary btn-sm" data-action="propose-plan">生成学习计划 ${icon("arrow")}</button></div>`
          : ""
      }
    </div>`;
}

function renderPlans() {
  return `
    <div class="page">
      ${heading(
        "学习计划",
        "",
        state.data.plans.length ? '<button class="btn-primary btn-sm" data-view="knowledge">' + icon("plus") + "<span>选择材料创建计划</span></button>" : ""
      )}
      ${
        state.data.plans.length
          ? state.data.plans
              .map(p => {
                const v = p.versions.at(-1);
                return `
                  <article class="plan-card">
                    <div class="plan-head">
                      <div class="plan-head-meta">
                        <div><span class="tag ${v.accepted ? "verified" : "amber"}">${v.accepted ? "学习中" : "草稿 · 待确认"}</span></div>
                        <h3>${esc(v.title)}</h3>
                        <small>${v.modules.length} 个模块 · 第 ${v.version} 版</small>
                      </div>
                      ${
                        v.accepted
                          ? ""
                          : `<button class="btn-primary btn-sm" data-action="accept-plan" data-id="${esc(p.plan_id)}">确认并启用</button>`
                      }
                    </div>
                    <div class="plan-modules">
                      ${v.modules
                        .map(
                          (m, i) => `
                          <section class="module-row">
                            <span class="module-index">${String(i + 1).padStart(2, "0")}</span>
                            <div class="module-body">
                              <h4>${esc(m.content.title || "材料当前不可用")}</h4>
                              ${(m.content.steps || []).map(s => `<p class="module-step">· ${esc(typeof s === "string" ? s : s.title || s.description || "学习步骤")}</p>`).join("")}
                              <div class="module-actions">
                                ${
                                  m.available
                                    ? `<button class="btn-ghost btn-sm" data-action="publication" data-id="${esc(m.content.publication_id)}">阅读源码材料</button>
                                       <button class="btn-ghost btn-sm" data-action="ask-module" data-plan="${esc(p.plan_id)}" data-id="${esc(m.module_id)}">向助手提问</button>
                                       ${v.accepted ? `<button class="btn-secondary btn-sm" data-action="practice" data-plan="${esc(p.plan_id)}" data-id="${esc(m.module_id)}">记录练习与反思</button>` : ""}`
                                    : '<span class="tag amber">依赖证据不可用</span>'
                                }
                                ${state.data.observations.some(o => o.module_id === m.module_id) ? '<span class="tag verified">已有练习记录</span>' : ""}
                              </div>
                            </div>
                          </section>`
                        )
                        .join("")}
                    </div>
                    <div class="plan-note">计划完全依据已审核材料生成；尚未验证的能力保持未知状态，提问不会自动标记模块完成。</div>
                  </article>`;
              })
              .join("")
          : emptyState(
              "尚未创建学习计划",
              "前往项目知识库勾选想深入的架构或实现单元，即可编排为有序学习模块。",
              '<button class="btn-primary" data-view="knowledge">前往选择材料 ' + icon("arrow") + "</button>",
              "route"
            )
      }
    </div>`;
}

function renderGoals() {
  return `
    <div class="page">
      ${heading(
        "岗位与目标",
        ""
      )}
      <div class="goal-grid">
        <section class="panel">
          <h3>导入目标岗位</h3>
          <form id="goal-form">
            <label class="form-label" for="job-title">岗位名称</label>
            <input class="input" id="job-title" required maxlength="200" placeholder="例如：AI Agent 系统工程师">
            <label class="form-label" for="job-text">岗位描述 / JD 原文</label>
            <textarea class="textarea" id="job-text" required maxlength="50000" placeholder="粘贴岗位职责、技术栈要求与任职条件…"></textarea>
            <p class="form-help">保存原文不消耗模型额度。保存后可按需触发「提取岗位要求」（单次最多 3 次调用）。</p>
            <button class="btn-primary" type="submit">保存岗位目标 ${icon("arrow")}</button>
          </form>
        </section>

        <section class="panel">
          <h3>已保存的岗位原文</h3>
          ${
            state.goals
              ? state.goals.documents
                  .map(
                    d => `
                    <div class="goal-document">
                      <h4>${esc(d.job_title || "岗位描述")}</h4>
                      <details class="flow-details" data-disclosure="jd-${esc(d.jd_revision_id)}"><summary>查看岗位原文</summary><div class="jd-original">${esc(d.raw_text)}</div></details>
                      <button class="btn-secondary btn-sm" data-action="extract" data-id="${esc(d.jd_revision_id)}">提取岗位要求</button>
                    </div>`
                  )
                  .join("") || '<p class="form-help">暂无已保存的岗位。</p>'
              : '<div class="loading-page"><span class="spinner"></span>正在读取岗位记录…</div>'
          }
        </section>
      </div>
      ${
        state.goals?.goals.length
          ? `<section class="panel panel-gap">
              <h3>已提取的技术要求</h3>
              <p class="form-help">下列要求来自岗位原文提取，用于规划学习重点，不代表已掌握。</p>
              ${state.goals.goals
                .map(
                  g =>
                    `<h4>${esc(g.title)}</h4><div class="requirements">${requirementItems(g.requirements)
                      .map(r => `<span class="tag" title="${esc(r.quote || "")}">${esc(r.technology)}${r.depth ? " · " + esc(r.depth) : ""}</span>`)
                      .join("")}</div>${g.can_resume ? `<button class="btn-primary btn-sm" data-action="resume-goal" data-id="${esc(g.version_id)}">用这份岗位要求继续学习</button>` : ""}`
                )
                .join("")}
            </section>`
          : ""
      }
    </div>`;
}

function renderTasks() {
  const sorted = [...state.runs].sort((a, b) => Number(b.from_desk) - Number(a.from_desk));
  return `
    <div class="page">
      ${heading(
        "任务台账",
        "",
        '<button class="btn-secondary btn-sm" data-action="refresh-tasks">' + icon("refresh") + "<span>刷新台账</span></button>"
      )}
      ${
        sorted.length
          ? `<div class="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>任务与编号</th>
                    <th>来源</th>
                    <th>状态</th>
                    <th>模型调用</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  ${sorted
                    .map(
                      r => `
                      <tr>
                        <td>
                          <div class="task-title">${esc(WORKFLOW_NAME[r.workflow] || r.workflow)}</div>
                          <div class="table-id">${esc(r.id.slice(0, 16))}</div>
                        </td>
                        <td>${r.from_desk ? "本工作台" : "历史记录"}</td>
                        <td>${badge(r.desk_status === "interrupted" ? "interrupted" : r.status)}</td>
                        <td class="tabular">
                          ${r.calls} 次
                          <span class="role-list">${esc([...new Set((r.roles || []).map(x => x.role))].join(" · ") || "无模型调用")}</span>
                        </td>
                        <td><button class="btn-ghost btn-sm" data-action="task-detail" data-id="${esc(r.id)}">查看详情</button></td>
                      </tr>`
                    )
                    .join("")}
                </tbody>
              </table>
            </div>`
          : emptyState(
              "还没有执行记录",
              "发起学习问答或提取岗位要求后，每次 Agent 运行与额度消耗都会记录在这里。",
              "",
              "activity"
            )
      }
    </div>`;
}

/* ==========================================================================
   Dialogs, Source Inspection & Command Palette (⌘K)
   ========================================================================== */
function openDialog(title, body, subtitle = "") {
  $("#dialog-content").innerHTML = `
    <div class="dialog-head">
      <div>
        <h2>${title}</h2>
        ${subtitle ? `<p class="source-meta">${subtitle}</p>` : ""}
      </div>
      <button class="icon-btn" data-action="close-dialog" aria-label="关闭窗口">${icon("close")}</button>
    </div>
    <div class="dialog-body">${body}</div>`;
  const dlg = $("#detail-dialog");
  if (!dlg.open) dlg.showModal();
}

function sourceSnippetHTML(c) {
  const valid = /^[a-f0-9]{40}$/i.test(c.commit || "") && /^[\w.-]+\/[\w.-]+$/.test(c.repository || "");
  const url = valid
    ? `https://github.com/${c.repository}/blob/${c.commit}/${String(c.path).split("/").map(encodeURIComponent).join("/")}#L${Number(c.start_line)}-L${Number(c.end_line)}`
    : null;
  return `
    <div class="source-meta">${esc(c.repository)} @ ${esc(c.commit?.slice(0, 10))} · ${esc(c.path)} : L${esc(c.start_line)}–L${esc(c.end_line)}</div>
    <pre class="code-block"><code>${esc(c.quote)}</code></pre>
    ${url ? `<a class="btn-ghost btn-sm" href="${esc(url)}" target="_blank" rel="noopener noreferrer">在 GitHub 查看固定版本 ↗</a>` : ""}`;
}

function openPublication(id) {
  const p = pubById(id);
  if (!p) {
    toast("该材料当前不可用，请刷新知识库。");
    return;
  }
  state.dialogPub = id;
  openDialog(
    esc(p.title),
    `<div class="card-tags">
      <span class="tag verified">已审核发布</span>
      <span class="tag">${esc(p.unit_type === "architecture" ? "架构理解" : "实现细节")}</span>
      <span class="tag tabular">${p.citations.length} 处源码依据</span>
    </div>
    <h3>核心事实</h3>
    ${p.facts.map(f => `<div class="fact-item"><p>${esc(f.text)}</p>${f.conditions?.length ? `<div class="condition-box">${f.conditions.map(esc).join("<br>")}</div>` : ""}</div>`).join("")}
    <h3>源码依据</h3>
    ${p.citations.map(sourceSnippetHTML).join("")}
    <h3>证据边界</h3>
    ${p.limitations.map(l => `<p>· ${esc(l)}</p>`).join("")}
    <div class="dialog-actions">
      <button class="btn-secondary" data-action="select-dialog" data-id="${esc(id)}">${state.selected.has(id) ? "已加入计划选择" : "加入计划选择"}</button>
      <button class="btn-primary" data-action="ask-publication" data-id="${esc(id)}">围绕材料提问</button>
    </div>`,
    `${esc(p.repository)} · @${esc(p.commit.slice(0, 10))}`
  );
}

function scheduleSourceFollow() {
  clearTimeout(followTimer);
  if (sourceDismissed || !matchMedia("(min-width: 1101px)").matches) return;
  followTimer = setTimeout(() => {
    const reader = $("#conversation-scroll");
    if (!reader || sourceDismissed) return;
    const bounds = reader.getBoundingClientRect();
    const anchor = bounds.top + Math.min(110, bounds.height / 3);
    const blocks = [...reader.querySelectorAll(".answer-block")];
    const block = blocks.reverse().find(node => {
      const box = node.getBoundingClientRect();
      return box.top <= anchor && box.bottom > bounds.top + 1;
    });
    const button = block?.querySelector(".citation-chip");
    if (block && !button && state.source && !state.source.noCitation) {
      const codeTop = $(".source-code")?.scrollTop || 0;
      state.source.noCitation = true;
      paintSource();
      if ($(".source-code")) $(".source-code").scrollTop = codeTop;
    }
    if (button && !block.querySelector(".citation-chip.is-active")) openSource(button);
  }, 160);
}

function paintSource() {
  const split = $(".chat-split");
  if (!split || !state.source) return;
  split.classList.add("with-source");
  split.classList.toggle("source-wide", state.sourceWide);
  $(".source-folio")?.remove();
  split.insertAdjacentHTML("beforeend", sourceFolioHTML());
  for (const chip of split.querySelectorAll(".citation-chip")) {
    const turn = state.conversation?.turns[Number(chip.dataset.turn)];
    const block = turn && blockList(turn)[Number(chip.dataset.block)];
    chip.classList.toggle("is-active", !state.source.noCitation && block?.block_id === state.source.blockId && Number(chip.dataset.index) === state.source.index);
  }
  const tree = $(".snapshot-tree");
  const current = tree?.querySelector('[aria-current="true"]');
  if (current) tree.scrollTop = current.getBoundingClientRect().top - tree.getBoundingClientRect().top - tree.clientHeight / 2;
  const code = $(".source-code");
  const highlight = code?.querySelector(".source-line");
  if (highlight) code.scrollTop = highlight.getBoundingClientRect().top - code.getBoundingClientRect().top - code.clientHeight / 3;
}

function openSource(button) {
  const turn = state.conversation?.turns[Number(button.dataset.turn)];
  const block = turn && blockList(turn)[Number(button.dataset.block)];
  if (!block) return;
  clearTimeout(followTimer);
  sourceDismissed = false;
  return loadSourceFile(block.block_id, Number(button.dataset.index));
}

async function loadSourceFile(blockId, index, file) {
  const previous = state.source;
  const restoreFileFocus = file !== undefined && document.activeElement?.dataset.action === "snapshot-file";
  const noCitation = file !== undefined && previous?.noCitation;
  const selected = { blockId, index, noCitation, target: null, error: null, expanded: new Set() };
  state.source = selected;
  paintSource();
  try {
    const query = new URLSearchParams({ citation_index: index, workspace: "true" });
    if (file !== undefined) query.set("file", file);
    const target = await api(`/navigation/${encodeURIComponent(blockId)}?${query}`);
    if (!target.server_location_valid || !target.display?.content_complete || !target.workspace) {
      throw new Error("源码定位未通过校验");
    }
    if (previous?.target?.source_id === target.source_id) selected.expanded = new Set(previous.expanded);
    const parts = target.workspace.path.split("/");
    for (let i = 1; i < parts.length; i++) selected.expanded.add(parts.slice(0, i).join("/"));
    selected.target = target;
  } catch (err) {
    selected.error = err.message;
  }
  if (state.source === selected && state.view === "chat") {
    paintSource();
    if (restoreFileFocus && document.activeElement === document.body) {
      $(".snapshot-tree [aria-current]")?.focus({ preventScroll: true });
    }
  }
}

function reconcileSource() {
  if (
    state.source &&
    !state.conversation?.turns.some(t => blockList(t).some(b => b.block_id === state.source.blockId))
  ) {
    state.source = null;
    preserveDraft();
    render();
  }
}

/* Command Palette */
function buildPaletteItems(query) {
  const q = query.trim().toLowerCase();
  const items = [];

  const pushIfMatch = item => {
    const hay = `${item.label} ${item.sub || ""} ${item.keywords || ""}`.toLowerCase();
    if (!q || hay.includes(q)) items.push(item);
  };

  pushIfMatch({ group: "快捷操作", icon: "plus", label: "新建学习对话", sub: "N", keywords: "new chat session", run: () => newChat() });
  pushIfMatch({
    group: "快捷操作",
    icon: state.theme === "dark" ? "sun" : "moon",
    label: state.theme === "dark" ? "切换为浅色纸面主题" : "切换为深色墨盘主题",
    sub: "Theme",
    keywords: "dark light theme 主题",
    run: () => applyTheme(state.theme === "dark" ? "light" : "dark", true),
  });
  pushIfMatch({ group: "快捷操作", icon: "sidebar", label: "折叠或展开侧栏", sub: "⌘B", keywords: "sidebar nav", run: () => toggleSidebar() });
  pushIfMatch({
    group: "快捷操作",
    icon: "refresh",
    label: "刷新本地工作台数据",
    sub: "Sync",
    keywords: "refresh reload sync",
    run: async () => {
      preserveDraft();
      await loadOverview();
      await navigate(state.view);
      toast("数据已更新。");
    },
  });

  const viewDefs = [
    { id: "chat", label: "学习对话", icon: "chat", key: "1" },
    { id: "knowledge", label: "项目知识库", icon: "book", key: "2" },
    { id: "plans", label: "学习计划", icon: "route", key: "3" },
    { id: "goals", label: "岗位与目标", icon: "target", key: "4" },
    { id: "tasks", label: "任务台账", icon: "activity", key: "5" },
  ];
  for (const v of viewDefs) {
    pushIfMatch({ group: "工作区视图", icon: v.icon, label: `前往 ${v.label}`, sub: v.key, keywords: v.id, run: () => navigate(v.id) });
  }

  for (const c of (state.data?.conversations || []).slice(0, 8)) {
    pushIfMatch({
      group: "最近学习对话",
      icon: "chat",
      label: c.title,
      sub: "会话",
      keywords: "conversation history",
      run: () => openConversation(c.id),
    });
  }

  for (const p of (state.data?.publications || []).slice(0, 12)) {
    pushIfMatch({
      group: "项目知识材料",
      icon: "repo",
      label: p.title,
      sub: p.repository,
      keywords: p.unit_type,
      run: () => openPublication(p.publication_id),
    });
  }

  return items;
}

function renderPalette() {
  const items = buildPaletteItems(state.paletteQuery);
  state.paletteItems = items;
  if (state.paletteIndex >= items.length) state.paletteIndex = 0;

  if (!items.length) {
    $("#palette-list").innerHTML = '<div class="palette-empty">未找到匹配的命令或材料。</div>';
    return;
  }

  let currentGroup = null;
  let html = "";
  items.forEach((item, idx) => {
    if (item.group !== currentGroup) {
      currentGroup = item.group;
      html += `<div class="palette-group">${esc(currentGroup)}</div>`;
    }
    html += `<button type="button" role="option" aria-selected="${idx === state.paletteIndex}" class="palette-item ${idx === state.paletteIndex ? "is-selected" : ""}" data-palette-idx="${idx}">${icon(item.icon)}<span>${esc(item.label)}</span>${item.sub ? `<span class="palette-item-sub">${esc(item.sub)}</span>` : ""}</button>`;
  });
  $("#palette-list").innerHTML = html;
}

function openPalette() {
  const dlg = $("#command-dialog");
  if (dlg.open) {
    dlg.close();
    return;
  }
  state.paletteQuery = "";
  state.paletteIndex = 0;
  $("#palette-input").value = "";
  renderPalette();
  dlg.showModal();
  $("#palette-input").focus();
}

function runPaletteIndex(idx) {
  const item = state.paletteItems[idx];
  $("#command-dialog").close();
  if (item) item.run();
}

/* ==========================================================================
   Core Actions & Polling
   ========================================================================== */
function moduleFor(planId, moduleId) {
  return planById(planId)?.versions.at(-1)?.modules.find(m => m.module_id === moduleId);
}

async function suggest(question) {
  $("#detail-dialog").close();
  state.draft = question;
  await navigate("chat", { keepDraft: false });
  $("#question")?.focus();
}

async function askAboutPublication(id) {
  const p = pubById(id);
  if (!p) return toast("这份材料当前不可用，请刷新知识库。");
  if (state.draft.trim()) return toast("请先发送或清空学习对话中的草稿，再打开材料提问。");
  $("#detail-dialog").close();
  await newChat();
  state.studyPublication = id;
  const path = p.citations?.[0]?.path;
  await suggest(`请根据 ${p.repository}@${p.commit.slice(0, 12)} 的已审核材料「${p.title}」讲解${path ? " " + path + " 的" : ""}实现条件与边界。`);
}

async function newChat() {
  conversationRevision++;
  detailRevision++;
  sourceDismissed = false;
  state.source = null;
  state.selected.clear();
  selectConversation(null);
  state.conversation = null;
  state.draft = "";
  await navigate("chat", { keepDraft: false });
  renderHistory();
  $("#question")?.focus();
}

async function openConversation(id) {
  conversationRevision++;
  detailRevision++;
  sourceDismissed = false;
  state.source = null;
  selectConversation(id);
  state.conversation = null;
  state.draft = "";
  await navigate("chat", { keepDraft: false });
  if (state.cid === id) renderHistory();
}

async function flowCommand(text, extra = {}) {
  if (state.sending) return;
  if (state.draft.trim() && state.draft.trim() !== text) {
    toast("输入框里还有未发送的内容，请先发送或清空。");
    return;
  }
  state.draft = text;
  render();
  await sendQuestion({ preventDefault() {} }, extra);
}

async function sendQuestion(event, extra = {}) {
  event.preventDefault();
  if (state.sending) return;
  const textarea = $("#question");
  const text = textarea ? textarea.value.trim() : state.draft.trim();
  if (!text) return;

  state.draft = text;
  const checkbox = $("#use-model");
  if (checkbox) state.useModel = checkbox.checked;

  state.sending = true;
  clearError();
  const sendBtn = $(".send-btn");
  if (sendBtn) sendBtn.disabled = true;
  const pending = $(".submit-status");
  if (pending) pending.hidden = false;

  if (state.studyPublication && !state.cid) extra = {...extra, study_publication_id: state.studyPublication};
  const revision = conversationRevision;
  const signature = JSON.stringify([state.cid ?? revision, text, state.useModel, state.agent, extra]);
  if (!requests.has(signature)) requests.set(signature, crypto.randomUUID());

  const request = {
    question: text, conversation_id: state.cid, request_id: requests.get(signature),
    use_model: state.useModel, agent: state.agent, ...extra,
  };
  const instance = state.data.instance_id;
  let job;
  try {
    try {
      job = await post("/messages?include_flow=true", request);
    } catch (err) {
      if (!(err instanceof DeskConnectionError)) throw err;
      const receipt = await api("/messages/" + encodeURIComponent(request.request_id) + "?include_flow=true");
      if (receipt.job) job = receipt.job;
      else if (instance && receipt.can_retry && receipt.instance_id === instance && revision === conversationRevision) {
        job = await post("/messages?include_flow=true", request, { "X-Desk-Retry-Instance": instance });
      } else throw err;
    }
    requests.delete(signature);
    if (revision !== conversationRevision) return;
    // Publish this request's acknowledgement before waiting for any slower projections.
    detailRevision++;
    overviewRevision++;
    if (state.cid !== job.conversation_id) state.conversation = null;
    selectConversation(job.conversation_id);
    const detail = state.conversation || {turns: [], actions: []};
    state.conversation = {
      ...detail,
      flow: job.flow || detail.flow,
      flowPending: !job.flow,
      actions: [...detail.actions.filter(a => a.request_id !== job.request_id), job],
    };
    if (state.draft.trim() === text) state.draft = "";
    needsDetailRefresh = true;
  } catch (err) {
    if (revision === conversationRevision) {
      showError(err instanceof DeskConnectionError
        ? err.message + "尚未确认本轮是否受理，请用原来的发送方式重试。"
        : err.message);
    }
    return;
  } finally {
    state.sending = false;
    render();
  }
  const generation = detailRevision;
  try {
    await Promise.all([loadOverview(), loadConversation(job.conversation_id)]);
    if (revision !== conversationRevision || state.view !== "chat") return;
    render();
    const scroller = $("#conversation-scroll");
    if (scroller) scroller.scrollTop = scroller.scrollHeight;
  } catch (err) {
    if (revision === conversationRevision && generation === detailRevision && needsDetailRefresh) {
      toast("本轮已受理，正在重新同步会话。");
    }
  }
}

async function syncPendingReceipts() {
  const detail = state.conversation;
  const pending = detail?.actions.filter(a => a.request_id && a.status === "running") || [];
  if (!pending.length) return false;
  const receipts = await Promise.all(pending.map(action =>
    api("/messages/" + encodeURIComponent(action.request_id) + "?compact=true&include_flow=true")
  ));
  if (detail !== state.conversation || state.view !== "chat") return true;
  const updates = new Map(receipts.filter(r => r.job).map(r => [r.job.request_id, r.job]));
  detail.actions = detail.actions.map(action => updates.get(action.request_id) || action);
  // Terminal transitions also change the plan, teaching or assessment controls.
  const stillRunning = pending.every(action => updates.get(action.request_id)?.status === "running");
  if (!stillRunning) {
    detailRevision++;
    needsDetailRefresh = true;
    const fresh = receipts.findLast(r => r.job?.flow)?.job.flow;
    if (fresh) detail.flow = fresh;
    detail.flowPending = !fresh;
  }
  refreshTurns();
  return stillRunning;
}

async function poll() {
  if (state.polling || document.hidden || !state.data) return;
  state.polling = true;
  try {
    if (state.view === "chat" && await syncPendingReceipts()) {
      // Reviewed blocks can arrive before evidence collection or a follow-up job finishes.
      if (state.cid && performance.now() - lastDetailRead >= 15000) await loadConversation(state.cid);
      return;
    }
    if (
      (needsDetailRefresh && state.cid && state.view === "chat") ||
      activeJobs().length ||
      state.conversation?.actions.some(a => a.status === "running") ||
      state.conversation?.turns.some(t => ["queued", "running"].includes(t.status))
    ) {
      if (state.cid && state.view === "chat") {
        const [, current] = await Promise.all([loadOverview(), loadConversation(state.cid)]);
        if (!current) return;
        const sendBtn = $(".send-btn");
        if (sendBtn) {
          sendBtn.disabled = state.sending;
          sendBtn.innerHTML = state.sending ? '<span class="spinner"></span>' : icon("send");
        }
      } else {
        await loadOverview();
      }
      if (state.view === "tasks") {
        state.runs = await api("/runs");
        render();
      }
      if (state.view === "goals" && !activeJobs().length) {
        state.goals = await api("/goals");
        render();
      }
    }
  } catch (err) {
    $("#connection-label").textContent = "任务进度同步失败，将自动重试";
    $("#connection-dot").classList.add("offline");
  } finally {
    state.polling = false;
  }
}

async function busy(button, fn) {
  if (button.disabled) return;
  button.disabled = true;
  try {
    await fn();
  } catch (err) {
    toast(err.message);
    showError(err.message);
  } finally {
    button.disabled = false;
  }
}

async function handleAction(button) {
  const a = button.dataset.action;
  const id = button.dataset.id;

  if (a === "close-dialog") return $("#detail-dialog").close();
  if (a === "restore-question") {
    const action = state.conversation?.actions.find(item => item.request_id === id);
    if (!action?.question) return;
    preserveDraft();
    if (state.draft.trim() && state.draft !== action.question) return toast("请先发送或清空当前草稿。");
    return suggest(action.question);
  }
  if (a === "prior-lesson") {
    const lesson = document.getElementById("lesson-" + id);
    lesson?.focus({preventScroll: true});
    lesson?.scrollIntoView({block: "start"});
    return;
  }
  if (a === "more-history") {
    state.historyLimit += 18;
    renderHistory();
    return;
  }
  if (a === "show-flow") {
    const flow = $("#learning-flow");
    flow?.focus({ preventScroll: true });
    flow?.scrollIntoView({ block: "start" });
    return;
  }
  if (a === "flow-command") return flowCommand(button.dataset.command, { confirm_version: button.dataset.version || null });
  if (a === "flow-build-source") return flowCommand("确认目标", { source_ids: [button.dataset.source] });
  if (a === "flow-plan") {
    if (!state.selected.size) return toast("请先勾选要纳入计划的材料。");
    return flowCommand("使用所选已审核材料创建学习计划", { publication_ids: [...state.selected] });
  }
  if (a === "flow-answer") return suggest("提交答案：");
  if (a === "new-chat") return newChat();
  if (a === "publication") return openPublication(id);
  if (a === "ask-publication") {
    const p = pubById(id);
    if (!p) return;
    return askAboutPublication(p.publication_id);
  }
  if (a === "ask-module") {
    const m = moduleFor(button.dataset.plan, id);
    if (!m) return;
    return askAboutPublication(m.content.publication_id);
  }
  if (a === "select-dialog") {
    state.selected.add(id);
    button.textContent = "已加入计划选择";
    toast("材料已加入选择，可在知识库生成计划。");
    return;
  }
  if (a === "resume-goal") {
    return busy(button, async () => {
      const label = button.textContent;
      button.textContent = "正在打开学习会话…";
      try {
        const result = await post(`/goal-versions/${encodeURIComponent(id)}/conversation`, {});
        if (state.view !== "goals") return;
        // The conversation is already admitted. Open it even if the sidebar refresh is slow.
        overviewRevision++;
        await openConversation(result.conversation_id);
        await loadOverview();
      } finally {
        button.textContent = label;
      }
    });
  }
  if (a === "citation") return openSource(button);
  if (a === "snapshot-file" && state.source) return loadSourceFile(state.source.blockId, state.source.index, button.dataset.path);
  if (a === "return-citation" && state.source) return loadSourceFile(state.source.blockId, state.source.index);
  if (a === "close-source") {
    sourceDismissed = true;
    preserveDraft();
    state.source = null;
    render();
    return;
  }
  if (a === "toggle-source-width") {
    preserveDraft();
    state.sourceWide = !state.sourceWide;
    render();
    return;
  }
  if (a === "copy-source") {
    const text = state.source?.target?.display?.text;
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      toast("已复制引用源码片段。");
    } catch {
      toast("当前环境不支持自动复制，请手动选择复制。");
    }
    return;
  }
  if (a === "propose-plan") {
    return openDialog(
      "创建学习计划",
      `<p>将所选的 ${state.selected.size} 份已审核材料编排为顺序学习模块，先生成草稿，确认后才会启用。</p>
       <form id="plan-form">
         <label class="form-label" for="plan-title">计划名称</label>
         <input class="input" id="plan-title" required maxlength="200" value="我的源码研读计划">
         <label class="form-label" for="plan-intent">学习方向</label>
         <select class="select" id="plan-intent">
           <option value="learn_project">理解项目与源码</option>
           <option value="technical_design">学习技术设计</option>
           <option value="function">掌握具体功能</option>
           <option value="build_project">为构建项目做准备</option>
         </select>
         <p class="form-help">完全基于已审核材料编排，不消耗模型额度。</p>
         <div class="dialog-actions">
           <button type="button" class="btn-secondary" data-action="close-dialog">取消</button>
           <button type="submit" class="btn-primary">生成计划草稿</button>
         </div>
       </form>`
    );
  }
  if (a === "accept-plan") {
    const p = planById(id);
    const v = p.versions.at(-1);
    return openDialog(
      "确认启用此学习计划",
      `<p>启用「${esc(v.title)}」第 ${v.version} 版，共 ${v.modules.length} 个模块。</p>
       <div class="dialog-actions">
         <button class="btn-secondary" data-action="close-dialog">再看看</button>
         <button class="btn-primary" data-action="confirm-plan" data-id="${esc(id)}" data-version="${esc(v.version_id)}" data-revision="${p.revision}">确认启用</button>
       </div>`
    );
  }
  if (a === "confirm-plan") {
    return busy(button, async () => {
      await post(`/plans/${id}/accept`, {
        version_id: button.dataset.version,
        expected_revision: Number(button.dataset.revision),
      });
      $("#detail-dialog").close();
      await loadOverview();
      render();
      toast("学习计划已启用。");
    });
  }
  if (a === "practice") {
    const m = moduleFor(button.dataset.plan, id);
    return openDialog(
      "记录练习与反思",
      `<p><strong>${esc(m.content.title)}</strong></p>
       ${m.content.rubric?.length ? `<div class="condition-box">${m.content.rubric.map(esc).join("<br>")}</div>` : ""}
       <form id="practice-form" data-module="${esc(id)}">
         <label class="form-label" for="practice-response">用自己的话总结关键机制、边界或实现尝试</label>
         <textarea id="practice-response" class="textarea" required maxlength="10000" placeholder="我的理解是… 我验证了… 目前还不确定的是…"></textarea>
         <label class="form-label" for="help-mode">本次练习的完成方式</label>
         <select id="help-mode" class="select">
           <option value="assisted">参考了讲解或使用了 AI 协助</option>
           <option value="self_declared_independent">独立完成</option>
           <option value="unknown">暂不确定</option>
         </select>
         <p class="form-help">保存为个人学习记录，不会自动判定能力掌握，也不会执行代码。</p>
         <div class="dialog-actions">
           <button type="button" class="btn-secondary" data-action="close-dialog">取消</button>
           <button type="submit" class="btn-primary">保存练习记录</button>
         </div>
       </form>`
    );
  }
  if (a === "extract") {
    if (!state.data.model_configured) {
      return openDialog("配置模型后即可提取岗位要求", `<p>${esc(state.data.model_setup_hint || "请检查工作台的模型配置。")}</p>`);
    }
    return openDialog(
      "提取岗位要求",
      `<p>将通过当前模型 <code>${esc(state.data.model || "未配置")}</code> 解析岗位原文，保留来源与能力边界。</p>
       <p>单次最多消耗 3 次模型调用，完成后自动撤销当次授权。</p>
       <div class="dialog-actions">
         <button class="btn-secondary" data-action="close-dialog">取消</button>
         <button class="btn-primary" data-action="confirm-extract" data-id="${esc(id)}">确认提取</button>
       </div>`
    );
  }
  if (a === "confirm-extract") {
    return busy(button, async () => {
      await post(`/goals/${id}/extract`, { confirm: "AUTHORIZE", request_id: crypto.randomUUID() });
      $("#detail-dialog").close();
      await loadOverview();
      await navigate("goals");
      toast("已提交提取任务，完成后可在本页继续学习。");
    });
  }
  if (a === "refresh-tasks") {
    state.runs = await api("/runs");
    return render();
  }
  if (a === "reconnect") {
    await loadOverview();
    clearError();
    return navigate(location.hash.slice(1) || "chat");
  }
  if (a === "task-detail") {
    return busy(button, async () => {
      const r = await api("/runs/" + id);
      const summary = state.runs.find(x => x.id === id);
      const roleMap = {
        tutor: "生成讲解",
        answer_checker: "核对回答依据",
        coordinator: "识别学习意图",
        extract: "提取岗位要求",
        query_rewriter: "整理检索问题",
        analysis: "源码分析",
        reviewer: "独立审核",
      };
      openDialog(
        "任务执行详情",
        `<p>${badge(r.status)}</p>
         <h3>${esc(WORKFLOW_NAME[r.workflow] || r.workflow)}</h3>
         <p class="tabular">已消耗 ${r.calls_consumed} / ${r.call_cap} 次模型调用。</p>
         <p>任务执行完成不代表问题已完全解答，请以对话中的已审事实与证据缺口为准。</p>
         ${
           summary?.roles?.length
             ? `<h3>模型处理步骤</h3>${summary.roles.map(x => `<div class="role-row"><span>${esc(roleMap[x.role] || x.role)}</span>${badge(x.status)}</div>`).join("")}`
             : ""
         }
         <div class="dialog-actions"><button class="btn-primary" data-action="close-dialog">关闭</button></div>`,
        esc(id)
      );
    });
  }
}

/* ==========================================================================
   Event Wiring & Keyboard Shortcuts
   ========================================================================== */
document.addEventListener("click", async event => {
  const paletteBtn = event.target.closest("[data-palette-idx]");
  if (paletteBtn) {
    runPaletteIndex(Number(paletteBtn.dataset.paletteIdx));
    return;
  }

  const button = event.target.closest("button");
  if (!button) return;

  try {
    if (button.dataset.view) return await navigate(button.dataset.view);
    if (button.dataset.action) return await handleAction(button);
    if (button.dataset.conversation) return await openConversation(button.dataset.conversation);
    if (button.dataset.filter) {
      state.filter = button.dataset.filter;
      render();
    }
  } catch (err) {
    showError(err.message);
  }
});

document.addEventListener("toggle", event => {
  const folder = event.target;
  if (!folder.matches?.(".snapshot-tree details[data-folder]") || !folder.isConnected || !state.source) return;
  if (folder.open) state.source.expanded.add(folder.dataset.folder);
  else state.source.expanded.delete(folder.dataset.folder);
}, true);

document.addEventListener("change", event => {
  if (event.target.dataset.select) {
    preserveDraft();
    const id = event.target.dataset.select;
    if (event.target.checked) state.selected.add(id);
    else state.selected.delete(id);
    render();
  }
  if (event.target.id === "agent-mode") {
    state.agent = event.target.value;
    $(".ai-budget-note").textContent = `· 最多 ${state.agent === "auto" ? 80 : 40} 次`;
  }
  if (event.target.id === "use-model") {
    state.useModel = event.target.checked;
    try { localStorage.setItem("devtutor.useModel", String(state.useModel)); }
    catch { /* This page still remembers the current selection. */ }
  }
});

document.addEventListener("input", event => {
  if (event.target.id === "question") {
    state.draft = event.target.value;
  }
  if (event.target.id === "knowledge-search") {
    const pos = event.target.selectionStart;
    state.search = event.target.value;
    render();
    const input = $("#knowledge-search");
    if (input) {
      input.focus();
      input.setSelectionRange(pos, pos);
    }
  }
  if (event.target.id === "palette-input") {
    state.paletteQuery = event.target.value;
    state.paletteIndex = 0;
    renderPalette();
  }
});

document.addEventListener("keydown", event => {
  const mod = event.metaKey || event.ctrlKey;
  const paletteDlg = $("#command-dialog");
  const detailDlg = $("#detail-dialog");

  if (mod && event.key.toLowerCase() === "k") {
    event.preventDefault();
    openPalette();
    return;
  }

  if (paletteDlg.open) {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      if (state.paletteItems.length) {
        state.paletteIndex = (state.paletteIndex + 1) % state.paletteItems.length;
        renderPalette();
      }
      return;
    }
    if (event.key === "ArrowUp") {
      event.preventDefault();
      if (state.paletteItems.length) {
        state.paletteIndex = (state.paletteIndex - 1 + state.paletteItems.length) % state.paletteItems.length;
        renderPalette();
      }
      return;
    }
    if (event.key === "Enter") {
      event.preventDefault();
      runPaletteIndex(state.paletteIndex);
      return;
    }
    return;
  }

  if (mod && event.key.toLowerCase() === "b") {
    event.preventDefault();
    toggleSidebar();
    return;
  }

  if (mod && event.key === "\\") {
    if (state.source) {
      event.preventDefault();
      preserveDraft();
      sourceDismissed = true;
      state.source = null;
      render();
    }
    return;
  }

  if (event.target.id === "question" && event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    $("#chat-form").requestSubmit();
    return;
  }

  const typing = ["INPUT", "TEXTAREA", "SELECT"].includes(event.target.tagName);
  if (typing || detailDlg.open || mod || event.altKey) return;

  if (event.key.toLowerCase() === "n") {
    event.preventDefault();
    newChat();
    return;
  }

  const numIdx = Number(event.key) - 1;
  if (numIdx >= 0 && numIdx < VIEW_ORDER.length) {
    event.preventDefault();
    navigate(VIEW_ORDER[numIdx]);
  }
});

document.addEventListener("submit", event => {
  const form = event.target;
  if (form.id === "chat-form") return void sendQuestion(event);
  event.preventDefault();
  const button = $("button[type=submit]", form);

  if (form.id === "plan-form") {
    return void busy(button, async () => {
      await post("/plans", {
        publication_ids: [...state.selected],
        learning_intent: $("#plan-intent").value,
        title: $("#plan-title").value,
      });
      state.selected.clear();
      $("#detail-dialog").close();
      await loadOverview();
      await navigate("plans");
      toast("学习计划草稿已生成。");
    });
  }

  if (form.id === "goal-form") {
    return void busy(button, async () => {
      await post("/goals", {
        title: $("#job-title").value,
        text: $("#job-text").value,
        request_id: crypto.randomUUID(),
      });
      state.goals = await api("/goals");
      render();
      toast("岗位原文已归档保存。");
    });
  }

  if (form.id === "practice-form") {
    return void busy(button, async () => {
      await post("/observations", {
        module_id: form.dataset.module,
        response: $("#practice-response").value,
        rubric: {},
        help_mode: $("#help-mode").value,
      });
      $("#detail-dialog").close();
      await loadOverview();
      render();
      toast("练习反思记录已保存。");
    });
  }
});

// Close dialogs on backdrop click
$("#detail-dialog").addEventListener("click", event => {
  if (event.target === $("#detail-dialog")) $("#detail-dialog").close();
});
$("#command-dialog").addEventListener("click", event => {
  if (event.target === $("#command-dialog")) $("#command-dialog").close();
});

$("#new-chat").addEventListener("click", newChat);
$("#sidebar-toggle").addEventListener("click", toggleSidebar);
$("#sidebar-scrim").addEventListener("click", closeMobileSidebar);
$("#open-palette").addEventListener("click", openPalette);
$("#theme-toggle").addEventListener("click", () => applyTheme(state.theme === "dark" ? "light" : "dark", true));
$("#refresh-history").addEventListener("click", () => loadOverview().catch(err => showError(err.message)));
$("#refresh-page").addEventListener("click", async () => {
  try {
    preserveDraft();
    if (state.view === "chat" && state.cid) {
      const [, current] = await Promise.all([loadOverview(), loadConversation(state.cid)]);
      if (!current) return;
      preserveDraft();
      render();
    } else {
      await loadOverview();
      await navigate(state.view);
    }
    clearError();
    toast("工作台数据已刷新。");
  } catch (err) {
    showError(err.message);
  }
});

$("#profile").addEventListener("click", () => {
  if (!state.data) return;
  openDialog(
    "本地学习空间",
    `<p><strong>本机账户：</strong>${esc(state.data.name)}</p>
     <p><strong>当前模型：</strong><code>${esc(state.data.model || "未配置")}</code></p>
     <p><strong>安全边界：</strong>工作台仅监听本机回环地址，API 密钥与登录令牌均保留在服务端本地目录，不传至前端。</p>
     <p><strong>额度控制：</strong>自动模式下需要识别意图并执行后续步骤时最多 80 次调用；直接学习问答及按需补充最多 40 次，项目调研与知识构建最多 32 次，任务结束后自动撤销授权。</p>
     <p><strong>桌面应用启动：</strong>运行 <code>careerforge app</code> 或 <code>careerforge desk --app</code> 可直接以独立桌面窗口打开，也可通过浏览器安装为桌面 PWA。</p>
     <div class="dialog-actions"><button class="btn-primary" data-action="close-dialog">关闭</button></div>`
  );
});

window.addEventListener("hashchange", () => navigate(location.hash.slice(1)));

/* PWA Install Prompt & Service Worker */
const installButton = $("#install-desk");
let installPrompt = null;
window.addEventListener("beforeinstallprompt", event => {
  event.preventDefault();
  installPrompt = event;
  installButton.hidden = false;
});
installButton.addEventListener("click", async () => {
  const prompt = installPrompt;
  if (!prompt) return;
  installPrompt = null;
  installButton.hidden = true;
  try {
    await prompt.prompt();
  } catch {
    toast("请通过浏览器菜单安装 DevTutor 桌面应用。");
  }
});
window.addEventListener("appinstalled", () => {
  installButton.hidden = true;
  installPrompt = null;
});
if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/desk-worker.js").catch(() => {});
}

/* Boot */
initTheme();
hydrate();
$("#main-content").innerHTML = '<div class="loading-page"><span class="spinner"></span>正在连接本地学习工作台…</div>';
setInterval(poll, 2500);

(async () => {
  try {
    await loadOverview();
    await navigate(location.hash.slice(1) || "chat");
  } catch (err) {
    $("#connection-label").textContent = "本地服务未连接";
    $("#connection-dot").classList.add("offline");
    showError("连接本地工作台失败：" + err.message);
    $("#main-content").innerHTML = emptyState(
      "尚未连接到本地学习服务",
      "请确认已运行 careerforge app 或 careerforge desk，然后点击重试连接。",
      '<button class="btn-primary" data-action="reconnect">重试连接</button>',
      "activity"
    );
  }
})();
