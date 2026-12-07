---
name: project-init
description: >-
  把 Tom 的项目工作流装进当前项目：建立 docs/Tom/（Ideas、Plan、History、Design），
  并把日常规则写入 AGENTS.md。新项目和接管已有项目都用它。
  用户说"初始化项目"、"接管这个项目"、"用我的流程管这个项目"、"project init"时使用。
---

# 项目初始化

这个 skill 只做一件事：把 Tom 的工作流装进当前项目。装好之后，日常怎么运转由项目里的 `AGENTS.md` 规定，每次对话都会读到，不再需要这个 skill。

统一称呼用户为 Tom。

模板都在本 skill 的 `templates/` 目录下。日常规则的正本是 `templates/AGENTS.md`，初始化前先把它读一遍，后面几步要用到里面的规则。

**全程遵守一条约束**：凡是涉及 `.env` 文件（含 `.env.local` 等所有变体，`.env.example` 这类示例文件除外）的操作，包括读取，都要先问 Tom。

## 第一步：判断项目类型

看当前目录，自己判断，不要问 Tom：

| 目录状态 | 判定 |
|---|---|
| 有源代码或构建清单（`package.json`、`pyproject.toml`、`go.mod` 等） | 接管项目 |
| 空目录，或只有 `.git`、`.gitignore`、LICENSE 之类 | 新项目 |
| 没有代码，但有文档（README、需求说明、设计稿） | 新项目；这些文档当作需求输入，第六步先读完再聊 |

判断完用一句话告诉 Tom 判定结果和依据，然后直接往下走，不等确认。Tom 说判错了就按 Tom 说的来。

如果 `docs/Tom/` 已经存在，说明这个项目初始化过：这次只补齐缺的部分、更新 `AGENTS.md` 里的规则，第六步跳过。

## 第二步：确认 git 仓库

工作流里每个改动都要开分支，所以项目必须是 git 仓库，并且至少有一个 commit。

- **已是 git 仓库**：不用做什么。
- **新项目没有 git**：`git init`。初始 commit 放到第五步之后做。
- **接管项目没有 git**：`git init`，把现有代码做一次初始提交。提交前检查有没有 `.env` 类文件或其他密钥文件会被纳入；有就先问 Tom，不要直接提交。

## 第三步：问 Tom 要不要 git 忽略

问一次：`docs/Tom/`、`AGENTS.md`、`CLAUDE.md` 这三样作为一个整体，要不要加入 git 忽略。说明两种选择的区别：

- **不忽略**：这些文档进仓库，别人能看到，有 git 保底。
- **忽略**：只留在本机，不进仓库；本机删了就没了。

选忽略时，写进 `.git/info/exclude`（只在本机生效），不要改项目的 `.gitignore`。写入三行：

```
docs/Tom/
AGENTS.md
CLAUDE.md
```

**例外**：`AGENTS.md` 或 `CLAUDE.md` 如果已经被 git 跟踪（`git ls-files --error-unmatch <文件>` 成功），忽略对它不起作用，往里追加内容后会显示为有改动。如实告诉 Tom 这个文件没法忽略，由 Tom 决定是提交这处改动，还是不往里追加。Tom 选"不追加"时，规则就没有每次对话都会被读到的落脚点，工作流无法运转：说明这一点并停止初始化，不要假装成功。

## 第四步：建立 docs/Tom/

目标结构：

```
docs/Tom/
├── Ideas.md
├── Plan.md
├── History.md
├── CodeStyle.md
├── DesignTemplate.md
├── dashboard.py
└── Design/
    ├── Overview.md
    ├── Pending/
    ├── Approved/
    └── Done/
```

从 `templates/` 复制同名文件，`Overview.md` 放进 `Design/`。规则：

- **缺什么补什么，已有的不覆盖**。
- 项目原本就有 `docs/` 时，不动里面原有的文件。
- 三个空子文件夹里各放一个 `.gitkeep`，否则 git 不会记录空目录。
- `CodeStyle.md`、`DesignTemplate.md` 已存在且和模板内容不同时，告诉 Tom 并问是否更新为模板的版本。
- `dashboard.py` 是生成看板的脚本，不是文档：已存在时直接用模板的版本覆盖。

`dashboard.py` 会生成 `docs/Tom/Dashboard.html`，这是给 Tom 看项目状态的页面。它是生成的文件，不该进仓库：不论 Tom 在第三步怎么选，都在 `.git/info/exclude` 里加一行 `docs/Tom/Dashboard.html`（已有就不重复加）。

## 第五步：写入 AGENTS.md 和 CLAUDE.md

规则内容是 `templates/AGENTS.md`。其中 `<!-- TOM-WORKFLOW:START -->` 到 `<!-- TOM-WORKFLOW:END -->` 之间是工作流规则，标记之后的"项目专属约束"一节留给 Tom 填写。

**项目里没有 `AGENTS.md`**：把模板整份复制到项目根目录。

**项目里已有 `AGENTS.md`**：

1. 已经包含起止标记：只替换两个标记之间的内容，标记外的一个字都不动（包括"项目专属约束"里 Tom 写的内容）。
2. 不包含标记：
   - 先读原有内容，找出和工作流相抵触的规则（例如原文要求直接提交到主分支，而工作流要求每个改动开分支）。有冲突就逐条列给 Tom，由 Tom 决定以哪边为准，不要自己裁决。
   - 告诉 Tom 要加什么、加在哪，Tom 同意后再写。
   - 把模板整份追加到文件末尾，原有内容不动。

**`CLAUDE.md`**（Claude Code 读的是它，内容只需要引用 `AGENTS.md`）：

| 现状 | 处理 |
|---|---|
| 没有 `CLAUDE.md` | 新建，内容只有一行 `@AGENTS.md` |
| 有，且已经引用了 `AGENTS.md` | 不动 |
| 有，但没有引用 | 在末尾追加一行 `@AGENTS.md`，原内容不动 |

**然后做一次提交**（Tom 在第三步选了不忽略时）：只提交这次新建或修改的 `docs/Tom/`、`AGENTS.md`、`CLAUDE.md`，不要带上工作区里别的改动。新项目选了忽略、仓库还没有任何 commit 时，做一个空的初始提交（`git commit --allow-empty`），保证之后能开分支。

## 第六步：按项目类型起步

### 接管项目：读代码，写 Overview.md

读目录结构、依赖清单、入口文件、主要模块和已有的 README，把 `docs/Tom/Design/Overview.md` 的前三节写出来：

- **整体架构**：模块划分和调用关系，用 Mermaid 画架构图，配几句文字说明。
- **目录结构**：按实际目录写，说明每个目录是干什么的。
- **运行与测试**：怎么安装依赖、启动、跑测试，给出具体命令。没有实际运行验证过的命令标注"未验证"。

"设计文档索引"保持为空：已有的代码不补写设计文档，从接管后的第一个改动开始才有。

两条要求：

- **读不懂的地方如实标出**。看不出用途的模块，在 `Overview.md` 里写"用途不明"，汇报时问 Tom，不要靠猜把它填满。
- **写完交给 Tom 过目，停下**。之后每个改动开工都要先读这份文件，理解有偏差会让后面的设计都跟着错。Tom 指出不对的地方就改。

接管的项目以它已有的代码约定为准（见 `CodeStyle.md`），不要因为初始化而去改它的代码、依赖或目录结构。

### 新项目：聊清楚要做什么，记进 Ideas.md

和 Tom 聊清楚这个项目要做什么。目录里有需求类文档时先读完，里面已经写明的不要重复问。

聊的过程中，按 `AGENTS.md` 里 Ideas 的规则，决策一出现就记进 `docs/Tom/Ideas.md`。Tom 提到的技术栈偏好也算决策，一样记进去。

不要在这一步选技术栈、搭项目骨架或写任何代码。那是第一个改动要做的事，和别的改动一样走"设计文档 → Tom 审核 → 排期 → Tom 说开始做"的流程。`Overview.md` 这时保持模板的初始状态，第一个改动验收通过后才有内容。

## 第七步：生成看板并汇报

运行 `python3 docs/Tom/dashboard.py` 生成看板。

告诉 Tom：

- 判定的项目类型。
- 建了哪些文件、改了哪些已有文件、有没有做 git 提交。
- git 忽略的选择和落实情况。
- 没做成或跳过的步骤及原因。
- 看板在 `docs/Tom/Dashboard.html`，双击就能在浏览器里打开，随时查看项目状态。
- 下一步怎么用：想法聊出来会自动记进 `Ideas.md`；想开始做的时候说"读 Ideas 做设计"。

从这里开始，按项目里的 `AGENTS.md` 运转。
