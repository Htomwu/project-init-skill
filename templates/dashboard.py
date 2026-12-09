#!/usr/bin/env python3
"""生成项目状态看板 Dashboard.html（写在本文件所在目录）。

用法：python3 docs/<称呼>/dashboard.py
只读取本文件所在目录（docs/<称呼>/）下的文档，不依赖第三方库。
"""

import json
from datetime import datetime
from pathlib import Path

DOCS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = DOCS_DIR.parent.parent
OUTPUT = DOCS_DIR / "Dashboard.html"
DESIGN_STATES = ["Pending", "Approved", "Done"]


def read_text(path):
    """读取一个文档的全文。

    Args:
        path (Path): 文档路径。

    Returns:
        str: 文档内容；文件不存在时返回空字符串。
    """
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8")


def read_designs(state):
    """读取某个状态文件夹下的全部设计文档。

    Args:
        state (str): 状态文件夹名，Pending、Approved 或 Done。

    Returns:
        list[dict]: 每份文档一项，含 name（不带扩展名的文件名）和 text（全文），按文件名排序。
    """
    folder = DOCS_DIR / "Design" / state
    return [
        {"name": path.stem, "text": read_text(path)}
        for path in sorted(folder.glob("*.md"))
    ]


def collect_data():
    """收集看板需要的全部数据。

    Args:
        无参数。

    Returns:
        dict: 项目名、生成时间、脚本相对路径、各文档全文，以及按状态分组的设计文档。
    """
    return {
        "project": PROJECT_DIR.name,
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "script": (DOCS_DIR / "dashboard.py").relative_to(PROJECT_DIR).as_posix(),
        "ideas": read_text(DOCS_DIR / "Ideas.md"),
        "plan": read_text(DOCS_DIR / "Plan.md"),
        "history": read_text(DOCS_DIR / "History.md"),
        "overview": read_text(DOCS_DIR / "Design" / "Overview.md"),
        "designs": {state: read_designs(state) for state in DESIGN_STATES},
    }


def build():
    """生成 Dashboard.html，把数据嵌进页面模板。

    Args:
        无参数。

    Returns:
        无返回值。写出本目录下的 Dashboard.html 并打印它的路径。
    """
    payload = json.dumps(collect_data(), ensure_ascii=False).replace("</", "<\\/")
    OUTPUT.write_text(
        TEMPLATE.replace("/*__DATA__*/null", payload),
        encoding="utf-8",
    )
    print(OUTPUT)


TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>项目看板</title>
<style>
:root {
  --bg: #f5f6f8;
  --card: #ffffff;
  --text: #1c2130;
  --muted: #6b7385;
  --line: #e3e6ec;
  --accent: #3b6cf6;
  --accent-soft: #e8eefe;
  --ok: #1f9d61;
  --ok-soft: #e2f5ea;
  --warn: #b76a00;
  --warn-soft: #fdf1dc;
  --code: #f0f2f6;
}

@media (prefers-color-scheme: dark) {
  :root {
    --bg: #14161c;
    --card: #1d2029;
    --text: #e6e8ee;
    --muted: #969db0;
    --line: #2d313d;
    --accent: #7c9cff;
    --accent-soft: #263257;
    --ok: #4cc38a;
    --ok-soft: #1c3a2c;
    --warn: #f0b354;
    --warn-soft: #40321a;
    --code: #272b36;
  }
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font: 15px/1.65 -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;
}

header {
  position: sticky;
  top: 0;
  z-index: 5;
  background: var(--card);
  border-bottom: 1px solid var(--line);
}

.bar {
  max-width: 1120px;
  margin: 0 auto;
  padding: 14px 24px 0;
}

.title-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

h1 {
  margin: 0;
  font-size: 20px;
}

.stamp {
  color: var(--muted);
  font-size: 13px;
}

.stamp.stale {
  color: var(--warn);
}

nav {
  display: flex;
  gap: 4px;
  margin-top: 10px;
  overflow-x: auto;
}

nav button {
  border: 0;
  background: none;
  color: var(--muted);
  font: inherit;
  padding: 8px 14px;
  border-bottom: 2px solid transparent;
  cursor: pointer;
  white-space: nowrap;
}

nav button.on {
  color: var(--accent);
  border-bottom-color: var(--accent);
  font-weight: 600;
}

main {
  max-width: 1120px;
  margin: 0 auto;
  padding: 24px;
}

.card {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 18px 20px;
  margin-bottom: 18px;
}

.card h2 {
  margin: 0 0 12px;
  font-size: 15px;
  color: var(--muted);
  font-weight: 600;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 18px;
}

.grid .card {
  margin-bottom: 0;
}

.stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 12px;
  margin-bottom: 18px;
}

.stat {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 14px 16px;
}

.stat b {
  display: block;
  font-size: 26px;
  line-height: 1.2;
}

.stat span {
  color: var(--muted);
  font-size: 13px;
}

.todo {
  border-left: 4px solid var(--accent);
}

.todo ul {
  margin: 0;
  padding-left: 20px;
}

.empty {
  color: var(--muted);
}

.now-name {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 4px;
}

.steps {
  display: flex;
  gap: 8px;
  margin: 16px 0 10px;
  flex-wrap: wrap;
}

.step {
  flex: 1;
  min-width: 110px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--line);
  color: var(--muted);
  font-size: 14px;
}

.step small {
  display: block;
  font-size: 12px;
}

.step.done {
  background: var(--ok-soft);
  border-color: transparent;
  color: var(--ok);
}

.step.cur {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent);
  font-weight: 600;
}

.banner {
  background: var(--warn-soft);
  color: var(--warn);
  border-radius: 8px;
  padding: 8px 12px;
  margin-top: 10px;
}

.rows {
  list-style: none;
  margin: 0;
  padding: 0;
}

.rows li {
  display: flex;
  gap: 10px;
  align-items: baseline;
  padding: 7px 0;
  border-top: 1px solid var(--line);
}

.rows li:first-child {
  border-top: 0;
}

.seq {
  font-variant-numeric: tabular-nums;
  color: var(--muted);
  min-width: 34px;
}

.tag {
  display: inline-block;
  font-size: 12px;
  padding: 1px 8px;
  border-radius: 999px;
  background: var(--code);
  color: var(--muted);
  white-space: nowrap;
}

.tag.ok {
  background: var(--ok-soft);
  color: var(--ok);
}

.tag.link {
  cursor: pointer;
}

.replaced {
  color: var(--muted);
  text-decoration: line-through;
}

a,
.doclink {
  color: var(--accent);
  text-decoration: none;
  cursor: pointer;
}

a:hover,
.doclink:hover {
  text-decoration: underline;
}

.day {
  margin: 18px 0 6px;
  font-weight: 600;
}

.day:first-child {
  margin-top: 0;
}

.idea {
  display: flex;
  gap: 10px;
  padding: 6px 0;
}

.idea .no {
  color: var(--muted);
  min-width: 22px;
  text-align: right;
}

.sub {
  margin: 4px 0 0;
  padding-left: 18px;
}

.filter {
  display: flex;
  gap: 8px;
  margin-bottom: 14px;
}

.filter button {
  border: 1px solid var(--line);
  background: var(--card);
  color: var(--text);
  font: inherit;
  font-size: 13px;
  padding: 4px 12px;
  border-radius: 999px;
  cursor: pointer;
}

.filter button.on {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
}

.split {
  display: grid;
  grid-template-columns: 260px 1fr;
  gap: 18px;
  align-items: start;
}

@media (max-width: 760px) {
  .split {
    grid-template-columns: 1fr;
  }
}

.doclist h3 {
  margin: 14px 0 4px;
  font-size: 13px;
  color: var(--muted);
}

.doclist h3:first-child {
  margin-top: 0;
}

.doclist div.item {
  padding: 5px 8px;
  border-radius: 6px;
  cursor: pointer;
}

.doclist div.item.on {
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 600;
}

.md h1 {
  font-size: 20px;
  margin: 0 0 12px;
}

.md h2 {
  font-size: 16px;
  margin: 22px 0 8px;
  color: var(--text);
  font-weight: 600;
}

.md h3 {
  font-size: 14px;
  margin: 16px 0 6px;
}

.md p {
  margin: 8px 0;
}

.md ul,
.md ol {
  margin: 6px 0;
  padding-left: 22px;
}

.md code {
  background: var(--code);
  padding: 1px 5px;
  border-radius: 4px;
  font: 13px/1.5 ui-monospace, Menlo, monospace;
}

.md pre {
  background: var(--code);
  padding: 12px 14px;
  border-radius: 8px;
  overflow-x: auto;
}

.md pre code {
  background: none;
  padding: 0;
}

.md pre.mermaid {
  background: none;
  text-align: center;
}

.md table {
  border-collapse: collapse;
  margin: 10px 0;
  display: block;
  overflow-x: auto;
}

.md th,
.md td {
  border: 1px solid var(--line);
  padding: 6px 10px;
  text-align: left;
}

.md th {
  background: var(--code);
}
</style>
</head>
<body>
<header>
  <div class="bar">
    <div class="title-row">
      <h1 id="title"></h1>
      <div class="stamp" id="stamp"></div>
    </div>
    <nav id="nav"></nav>
  </div>
</header>
<main id="main"></main>

<script>
const DATA = /*__DATA__*/null;

const TABS = [
  ["status", "当前状态"],
  ["ideas", "Ideas"],
  ["designs", "设计文档"],
  ["history", "History"],
  ["overview", "项目架构"],
];

const STATE_NAMES = { Pending: "待审核", Approved: "已通过", Done: "已完成" };

const view = { tab: "status", doc: null, ideaFilter: "all" };

/**
 * 转义 HTML 特殊字符。
 * @param {string} text 原始文本
 * @returns {string} 可以安全放进 HTML 的文本
 */
function esc(text) {
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/**
 * 从链接地址里取出设计文档名。
 * @param {string} href 链接地址，如 Design/Approved/001-登录功能.md
 * @returns {string} 不带目录和扩展名的文档名
 */
function docNameFromHref(href) {
  const file = href.split("/").pop();
  return decodeURIComponent(file).replace(/\.md$/, "");
}

/**
 * 按文档名查找设计文档。
 * @param {string} name 文档名，如 001-登录功能；也接受只有编号的前缀
 * @returns {{name: string, text: string, state: string} | null} 找到的文档及其状态，找不到返回 null
 */
function findDoc(name) {
  for (const state of Object.keys(STATE_NAMES)) {
    for (const doc of DATA.designs[state]) {
      if (doc.name === name) {
        return { ...doc, state };
      }
    }
  }
  return null;
}

/**
 * 生成一个点击后打开设计文档的链接。
 * @param {string} name 设计文档名
 * @param {string} label 显示的文字
 * @returns {string} 链接的 HTML；文档不存在时只返回文字
 */
function docLink(name, label) {
  if (!findDoc(name)) {
    return esc(label);
  }
  return `<span class="doclink" data-doc="${esc(name)}">${esc(label)}</span>`;
}

/**
 * 拆分"名称 → [设计文档](路径)"这种写法。
 * @param {string} text Plan 里一个改动的文字
 * @returns {{name: string, doc: string}} 改动名称和设计文档名（没有链接时 doc 为空字符串）
 */
function splitLink(text) {
  const match = text.match(/^(.*?)\s*(?:→\s*)?\[[^\]]*\]\(([^)]+)\)\s*$/);
  if (!match) {
    return { name: text.trim(), doc: "" };
  }
  return { name: match[1].trim(), doc: docNameFromHref(match[2]) };
}

/**
 * 解析 Plan.md。
 * @param {string} text Plan.md 全文
 * @returns {{current: object | null, queue: object[]}} 正在执行的改动和排期中的改动
 */
function parsePlan(text) {
  const plan = { current: null, queue: [] };
  let section = "";
  for (const line of text.split("\n")) {
    if (/^##\s+正在执行/.test(line)) {
      section = "current";
    } else if (/^##\s+排期中/.test(line)) {
      section = "queue";
    } else if (section === "current") {
      const head = line.match(/^###\s+(.*)$/);
      const redesign = line.match(/^\*\*重新设计中\*\*[：:]\s*(.*)$/);
      const stage = line.match(/^- \[( |x|X)\]\s*(.*)$/);
      if (head) {
        plan.current = { ...splitLink(head[1]), stages: [], redesign: "" };
      } else if (redesign && plan.current) {
        plan.current.redesign = redesign[1];
      } else if (stage && plan.current) {
        plan.current.stages.push({ name: stage[2].trim(), done: stage[1] !== " " });
      }
    } else if (section === "queue") {
      const item = line.match(/^- (\d+-\d+)\s+(.*)$/);
      if (item) {
        plan.queue.push({ seq: item[1], ...splitLink(item[2]) });
      }
    }
  }
  return plan;
}

/**
 * 把一条想法的文字和它的"已设计""已直接修改""已取代"标注分开。
 * @param {string} text 条目文字，可能带【已设计：…】【已直接修改】【已取代：…】
 * @returns {{text: string, docs: string[], direct: boolean, replacedBy: string}} 去掉标注的文字、已设计标注里的设计文档名、是否已走快速通道直接修改、取代它的条目（没有时为空字符串）
 */
function splitTag(text) {
  const designed = text.match(/【已设计[：:]([^】]+)】/);
  const replaced = text.match(/【已取代[：:]([^】]+)】/);
  return {
    text: text.replace(/【已(设计|取代)[：:][^】]+】|【已直接修改】/g, "").trim(),
    docs: designed ? designed[1].split("、").map((name) => name.trim()) : [],
    direct: text.includes("【已直接修改】"),
    replacedBy: replaced ? replaced[1].trim() : "",
  };
}

/**
 * 解析 Ideas.md。
 * @param {string} text Ideas.md 全文
 * @returns {object[]} 按日期分组的想法，每组含 date 和 items；每条含 no、text、docs、subs
 */
function parseIdeas(text) {
  const days = [];
  let item = null;
  for (const line of text.split("\n")) {
    const day = line.match(/^##\s+(.+)$/);
    const top = line.match(/^(\d+)\.\s+(.*)$/);
    const sub = line.match(/^\s+[-*]\s+(.*)$/);
    if (day) {
      days.push({ date: day[1].trim(), items: [] });
      item = null;
    } else if (top && days.length) {
      item = { no: top[1], ...splitTag(top[2]), subs: [] };
      days[days.length - 1].items.push(item);
    } else if (sub && item) {
      item.subs.push(splitTag(sub[1]));
    }
  }
  return days;
}

/**
 * 判断一条想法是否已经全部进入设计或直接修改。
 * @param {object} item parseIdeas 返回的一条想法
 * @returns {boolean} 有子项时看每个子项是否都已标注，否则看条目本身是否已标注
 */
function isDesigned(item) {
  if (item.subs.length) {
    return item.subs.every((sub) => sub.docs.length > 0 || sub.direct || sub.replacedBy);
  }
  return item.docs.length > 0 || item.direct;
}

/**
 * 判断一条想法是否还等着进入设计。
 * @param {object} item parseIdeas 返回的一条想法
 * @returns {boolean} 没被取代、也没全部进入设计时为 true
 */
function isOpen(item) {
  return !item.replacedBy && !isDesigned(item);
}

/**
 * 解析 History.md。
 * @param {string} text History.md 全文
 * @returns {object[]} 已完成的改动，每条含 time、name、commit、message、doc、note，按文件里的顺序；
 *   doc 是设计文档名，快速通道的改动没有设计文档，doc 为空字符串，note 是"设计文档"一行写的修改内容
 */
function parseHistory(text) {
  const entries = [];
  for (const line of text.split("\n")) {
    const head = line.match(/^##\s+(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})\s+(.*)$/);
    const field = line.match(/^- (commit|message|设计文档)[：:]\s*(.*)$/);
    if (head) {
      entries.push({ time: head[1], name: head[2].trim(), commit: "", message: "", doc: "", note: "" });
    } else if (field && entries.length) {
      const entry = entries[entries.length - 1];
      if (field[1] === "commit") {
        entry.commit = field[2].replace(/`/g, "").trim();
      } else if (field[1] === "message") {
        entry.message = field[2].trim();
      } else {
        entry.doc = splitLink(field[2]).doc;
        entry.note = entry.doc ? "" : field[2].trim();
      }
    }
  }
  return entries;
}

/**
 * 渲染 Markdown 的行内语法：行内代码、加粗、链接。
 * @param {string} text 一行 Markdown 文本
 * @returns {string} HTML
 */
function inline(text) {
  return esc(text)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, (whole, label, href) => {
      if (/^https?:/.test(href)) {
        return `<a href="${href}" target="_blank" rel="noopener">${label}</a>`;
      }
      const name = docNameFromHref(href);
      if (findDoc(name)) {
        return `<span class="doclink" data-doc="${esc(name)}">${label}</span>`;
      }
      return label;
    });
}

/**
 * 把连续的列表行渲染成嵌套列表。
 * @param {object[]} items 列表行，每项含 indent（缩进宽度）、ordered（是否有序）、text
 * @returns {string} HTML
 */
function renderList(items) {
  let html = "";
  const stack = [];
  for (const item of items) {
    while (stack.length && stack[stack.length - 1].indent > item.indent) {
      html += `</li></${stack.pop().tag}>`;
    }
    if (!stack.length || stack[stack.length - 1].indent < item.indent) {
      const tag = item.ordered ? "ol" : "ul";
      html += `<${tag}>`;
      stack.push({ indent: item.indent, tag });
    } else {
      html += "</li>";
    }
    const box = item.text.match(/^\[( |x|X)\]\s+(.*)$/);
    html += "<li>" + (box ? (box[1] === " " ? "☐ " : "☑ ") + inline(box[2]) : inline(item.text));
  }
  while (stack.length) {
    html += `</li></${stack.pop().tag}>`;
  }
  return html;
}

/**
 * 把表格的一行拆成单元格。
 * @param {string} line 以 | 分隔的一行
 * @returns {string[]} 各单元格的文字
 */
function tableCells(line) {
  return line
    .trim()
    .replace(/^\|/, "")
    .replace(/\|$/, "")
    .split("|")
    .map((cell) => cell.trim());
}

/**
 * 把 Markdown 渲染成 HTML。支持标题、段落、列表、表格、代码块和 Mermaid 图。
 * @param {string} source Markdown 全文
 * @returns {string} HTML
 */
function renderMarkdown(source) {
  const lines = source.replace(/<!--[\s\S]*?-->/g, "").split("\n");
  const listPattern = /^(\s*)([-*]|\d+\.)\s+(.*)$/;
  let html = "";
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    const fence = line.match(/^\s*```(\w*)/);
    const heading = line.match(/^(#{1,6})\s+(.*)$/);
    if (fence) {
      const code = [];
      i += 1;
      while (i < lines.length && !/^\s*```/.test(lines[i])) {
        code.push(lines[i]);
        i += 1;
      }
      i += 1;
      html += fence[1] === "mermaid"
        ? `<pre class="mermaid">${esc(code.join("\n"))}</pre>`
        : `<pre><code>${esc(code.join("\n"))}</code></pre>`;
    } else if (heading) {
      const level = Math.min(heading[1].length, 3);
      html += `<h${level}>${inline(heading[2])}</h${level}>`;
      i += 1;
    } else if (/^\s*\|/.test(line) && /^\s*\|?[\s:|-]*-[\s:|-]*$/.test(lines[i + 1] || "")) {
      const head = tableCells(line);
      const rows = [];
      i += 2;
      while (i < lines.length && /^\s*\|/.test(lines[i])) {
        rows.push(tableCells(lines[i]));
        i += 1;
      }
      html += "<table><thead><tr>"
        + head.map((cell) => `<th>${inline(cell)}</th>`).join("")
        + "</tr></thead><tbody>"
        + rows.map((row) => "<tr>" + row.map((cell) => `<td>${inline(cell)}</td>`).join("") + "</tr>").join("")
        + "</tbody></table>";
    } else if (listPattern.test(line)) {
      const items = [];
      while (i < lines.length && listPattern.test(lines[i])) {
        const match = lines[i].match(listPattern);
        items.push({ indent: match[1].length, ordered: /\d/.test(match[2]), text: match[3] });
        i += 1;
      }
      html += renderList(items);
    } else if (!line.trim() || /^\s*---+\s*$/.test(line)) {
      i += 1;
    } else {
      const paragraph = [];
      while (
        i < lines.length
        && lines[i].trim()
        && !/^(#{1,6}\s|\s*```|\s*\|)/.test(lines[i])
        && !listPattern.test(lines[i])
      ) {
        paragraph.push(inline(lines[i].trim()));
        i += 1;
      }
      html += `<p>${paragraph.join("<br>")}</p>`;
    }
  }
  return html;
}

/**
 * 根据改动的阶段完成情况，说明现在轮到谁、要做什么。
 * @param {object} current parsePlan 返回的正在执行的改动
 * @returns {{text: string, waitingUser: boolean}} 说明文字，以及是否在等用户
 */
function stageHint(current) {
  if (current.redesign) {
    return { text: "重新设计中：新设计写好后等你审核，通过后直接重新开工", waitingUser: true };
  }
  const next = current.stages.find((stage) => !stage.done);
  if (!next) {
    return { text: "四个阶段都已完成，等待收尾", waitingUser: false };
  }
  if (next.name === "回归测试") {
    return { text: "回归测试：AI 跑完后交给你审核", waitingUser: true };
  }
  if (next.name === "验收测试") {
    return { text: "验收测试：等你按验收标准亲自验收", waitingUser: true };
  }
  return { text: `${next.name}：AI 进行中`, waitingUser: false };
}

/**
 * 渲染"当前状态"页。
 * @param {object} model 解析后的 plan、ideas、history
 * @returns {string} HTML
 */
function renderStatus(model) {
  const { plan, ideas, history } = model;
  const pending = DATA.designs.Pending;
  const openIdeas = ideas.flatMap((day) => day.items).filter(isOpen);

  const todo = [];
  if (pending.length) {
    todo.push(`有 <strong>${pending.length}</strong> 份设计等你审核：`
      + pending.map((doc) => docLink(doc.name, doc.name)).join("、"));
  }
  if (plan.current) {
    const hint = stageHint(plan.current);
    if (hint.waitingUser) {
      todo.push(`<strong>${esc(plan.current.name)}</strong>　${esc(hint.text)}`);
    }
  } else if (plan.queue.length) {
    const first = plan.queue[0];
    todo.push(`现在没有正在执行的改动。排在最前的是 <strong>${esc(first.name)}</strong>，可以说"开始做 ${esc(first.name)}"`);
  }
  if (openIdeas.length) {
    todo.push(`有 <strong>${openIdeas.length}</strong> 条想法还没进入设计，需要时可以说"读 Ideas 做设计"`);
  }

  let now = '<div class="empty">无</div>';
  if (plan.current) {
    const current = plan.current;
    const firstOpen = current.stages.findIndex((stage) => !stage.done);
    now = `<div class="now-name">${docLink(current.doc, current.name)}</div>`
      + `<div class="empty">${esc(stageHint(current).text)}</div>`
      + '<div class="steps">'
      + current.stages.map((stage, index) => {
        const state = stage.done ? "done" : index === firstOpen && !current.redesign ? "cur" : "";
        const label = stage.done ? "已完成" : state === "cur" ? "进行中" : "未开始";
        return `<div class="step ${state}">${esc(stage.name)}<small>${label}</small></div>`;
      }).join("")
      + "</div>"
      + (current.redesign ? `<div class="banner">重新设计中：${esc(current.redesign)}</div>` : "");
  }

  const queue = plan.queue.length
    ? '<ul class="rows">' + plan.queue.map((item) =>
      `<li><span class="seq">${esc(item.seq)}</span><span>${docLink(item.doc, item.name)}</span></li>`).join("") + "</ul>"
    : '<div class="empty">无</div>';

  const recent = history.slice(-5).reverse();
  const done = recent.length
    ? '<ul class="rows">' + recent.map((entry) =>
      `<li><span class="seq" style="min-width:120px">${esc(entry.time)}</span>`
      + `<span>${docLink(entry.doc, entry.name)}</span></li>`).join("") + "</ul>"
    : '<div class="empty">还没有完成的改动</div>';

  return '<div class="stats">'
    + `<div class="stat"><b>${openIdeas.length}</b><span>想法未进入设计</span></div>`
    + `<div class="stat"><b>${pending.length}</b><span>设计待审核</span></div>`
    + `<div class="stat"><b>${plan.queue.length}</b><span>排期中</span></div>`
    + `<div class="stat"><b>${plan.current ? 1 : 0}</b><span>正在执行</span></div>`
    + `<div class="stat"><b>${history.length}</b><span>已完成</span></div>`
    + "</div>"
    + '<div class="card todo"><h2>轮到你处理的事</h2>'
    + (todo.length ? "<ul>" + todo.map((text) => `<li>${text}</li>`).join("") + "</ul>" : '<div class="empty">现在没有需要你处理的事</div>')
    + "</div>"
    + `<div class="card"><h2>正在执行</h2>${now}</div>`
    + '<div class="grid">'
    + `<div class="card"><h2>排期中（越靠上越先做）</h2>${queue}</div>`
    + `<div class="card"><h2>最近完成</h2>${done}</div>`
    + "</div>";
}

/**
 * 渲染一条想法或子项：文字加后面的"已设计""已直接修改""已取代"标注。
 * @param {object} entry splitTag 返回的文字和标注
 * @returns {string} HTML；被取代的文字加删除线
 */
function renderIdeaText(entry) {
  const text = entry.replacedBy ? `<span class="replaced">${inline(entry.text)}</span>` : inline(entry.text);
  const docs = entry.docs.map((name) => {
    const doc = findDoc(name);
    const state = doc ? `（${STATE_NAMES[doc.state]}）` : "";
    const attrs = doc ? ` link" data-doc="${esc(name)}` : "";
    return ` <span class="tag ok${attrs}">已设计：${esc(name)}${state}</span>`;
  }).join("");
  const direct = entry.direct ? ' <span class="tag ok">已直接修改</span>' : "";
  const replaced = entry.replacedBy ? ` <span class="tag">已取代：${esc(entry.replacedBy)}</span>` : "";
  return text + docs + direct + replaced;
}

/**
 * 渲染 Ideas 页。
 * @param {object} model 解析后的 plan、ideas、history
 * @returns {string} HTML
 */
function renderIdeas(model) {
  const filters = [["all", "全部"], ["open", "未进入设计"], ["designed", "已设计或修改"], ["replaced", "已取代"]];
  const tests = {
    all: () => true,
    open: isOpen,
    designed: (item) => !item.replacedBy && isDesigned(item),
    replaced: (item) => Boolean(item.replacedBy),
  };
  const keep = tests[view.ideaFilter];

  const days = model.ideas
    .map((day) => ({ date: day.date, items: day.items.filter(keep) }))
    .filter((day) => day.items.length)
    .reverse();

  const body = days.map((day) =>
    `<div class="day">${esc(day.date)}</div>`
    + day.items.map((item) =>
      `<div class="idea"><span class="no">${esc(item.no)}.</span><div>${renderIdeaText(item)}`
      + (item.subs.length
        ? '<ul class="sub">' + item.subs.map((sub) => `<li>${renderIdeaText(sub)}</li>`).join("") + "</ul>"
        : "")
      + "</div></div>").join("")).join("");

  return '<div class="filter">'
    + filters.map(([key, label]) =>
      `<button data-filter="${key}" class="${view.ideaFilter === key ? "on" : ""}">${label}</button>`).join("")
    + "</div>"
    + `<div class="card">${body || '<div class="empty">没有符合条件的想法</div>'}</div>`;
}

/**
 * 渲染设计文档页：左边按状态列出文档，右边显示选中的文档。
 * @returns {string} HTML
 */
function renderDesigns() {
  const all = Object.keys(STATE_NAMES).flatMap((state) => DATA.designs[state]);
  if (!all.length) {
    return '<div class="card empty">还没有设计文档</div>';
  }
  const selected = findDoc(view.doc) || findDoc(all[0].name);

  const list = Object.keys(STATE_NAMES).map((state) =>
    `<h3>${STATE_NAMES[state]}（${DATA.designs[state].length}）</h3>`
    + (DATA.designs[state].map((doc) =>
      `<div class="item ${doc.name === selected.name ? "on" : ""}" data-doc="${esc(doc.name)}">${esc(doc.name)}</div>`).join("")
      || '<div class="empty">无</div>')).join("");

  return '<div class="split">'
    + `<div class="card doclist">${list}</div>`
    + `<div class="card md"><span class="tag">${STATE_NAMES[selected.state]}</span>${renderMarkdown(selected.text)}</div>`
    + "</div>";
}

/**
 * 渲染 History 页，最新的在最上面。
 * @param {object} model 解析后的 plan、ideas、history
 * @returns {string} HTML
 */
function renderHistory(model) {
  if (!model.history.length) {
    return '<div class="card empty">还没有完成的改动</div>';
  }
  return model.history.slice().reverse().map((entry) =>
    '<div class="card">'
    + `<div class="now-name">${docLink(entry.doc, entry.name)}</div>`
    + `<div class="empty">${esc(entry.time)}　<span class="md"><code>${esc(entry.commit)}</code></span></div>`
    + `<div>${esc(entry.message)}</div>`
    + (entry.note ? `<div class="empty">${esc(entry.note)}</div>` : "")
    + "</div>").join("");
}

/**
 * 渲染项目架构页，内容是 Overview.md。
 * @returns {string} HTML
 */
function renderOverview() {
  return `<div class="card md">${renderMarkdown(DATA.overview) || '<span class="empty">Overview.md 还没有内容</span>'}</div>`;
}

/**
 * 加载 Mermaid 并把页面上的架构图画出来。无法联网时保留图的源码文字。
 * @returns {void} 无返回值
 */
function drawMermaid() {
  if (!document.querySelector("pre.mermaid")) {
    return;
  }
  const run = () => {
    const dark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    window.mermaid.initialize({ startOnLoad: false, theme: dark ? "dark" : "default" });
    window.mermaid.run({ querySelector: "pre.mermaid" });
  };
  if (window.mermaid) {
    run();
    return;
  }
  const script = document.createElement("script");
  script.src = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js";
  script.onload = run;
  document.head.appendChild(script);
}

/**
 * 按当前选中的标签页重画整个页面。
 * @returns {void} 无返回值
 */
function render() {
  const model = {
    plan: parsePlan(DATA.plan),
    ideas: parseIdeas(DATA.ideas),
    history: parseHistory(DATA.history),
  };
  const pages = {
    status: () => renderStatus(model),
    ideas: () => renderIdeas(model),
    designs: renderDesigns,
    history: () => renderHistory(model),
    overview: renderOverview,
  };
  document.getElementById("nav").innerHTML = TABS.map(([key, label]) =>
    `<button data-tab="${key}" class="${view.tab === key ? "on" : ""}">${label}</button>`).join("");
  document.getElementById("main").innerHTML = pages[view.tab]();
  drawMermaid();
}

/**
 * 在页头显示项目名和看板的生成时间；超过一天没更新时提示可能过期。
 * @returns {void} 无返回值
 */
function renderHeader() {
  document.title = `${DATA.project} · 项目看板`;
  document.getElementById("title").textContent = DATA.project;
  const stamp = document.getElementById("stamp");
  const hours = (Date.now() - new Date(DATA.generated.replace(" ", "T")).getTime()) / 3600000;
  stamp.textContent = `生成于 ${DATA.generated}` + (hours > 24 ? "　可能已过期，运行 python3 ${DATA.script} 刷新" : "");
  stamp.classList.toggle("stale", hours > 24);
}

document.addEventListener("click", (event) => {
  const target = event.target.closest("[data-tab], [data-doc], [data-filter]");
  if (!target) {
    return;
  }
  if (target.dataset.tab) {
    view.tab = target.dataset.tab;
  } else if (target.dataset.doc) {
    view.tab = "designs";
    view.doc = target.dataset.doc;
  } else {
    view.ideaFilter = target.dataset.filter;
  }
  history.replaceState(null, "", "#" + view.tab);
  render();
  window.scrollTo(0, 0);
});

if (TABS.some(([key]) => "#" + key === location.hash)) {
  view.tab = location.hash.slice(1);
}
renderHeader();
render();
</script>
</body>
</html>
'''


if __name__ == "__main__":
    build()
