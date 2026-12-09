# project-init

一个给 AI 编程 agent 用的 skill：把一套"想法 → 设计 → 排期 → 执行 → 记录"的项目工作流装进任意项目。新项目和接管已有项目都能用。

## 它做什么

在项目里运行一次，它会：

- 建立 `docs/<称呼>/`：`Ideas.md`（决策记录）、`Plan.md`（排期）、`History.md`（完成记录）、`Design/`（设计文档）。
- 把日常规则写进项目根目录的 `AGENTS.md`，并让 `CLAUDE.md` 引用它，之后每次对话都按这套规则走。
- 放入 `docs/<称呼>/dashboard.py`，生成可以直接在浏览器里打开的项目状态看板 `Dashboard.html`。

工作流的核心约定：

- 讨论中定下的结论随时记进 `Ideas.md`；新结论和之前的想法有冲突或出入时，写入前先指出来，由你选择最终决定。
- 每个改动先有设计文档，审核通过才能排期；说"开始做 X"才动代码。
- 一个改动 = 一份设计文档 = 一个 commit = 一条 History。
- commit message 默认遵循 [Conventional Commits](https://www.conventionalcommits.org/zh-hans/v1.0.0/)（如 `feat(登录): 新增密码登录`），且不把 agent 列为共同作者，可在项目的"项目专属约束"里另行规定。
- 执行分四个阶段：读取文档、更新代码、回归测试、验收测试。执行中不得偏离设计，走不通就退回重新设计。
- 小改动（不增删文件、不改函数参数和返回值）可以走快速通道：不写设计、不排期，改完停一次由你确认。
- 新修改和原有测试冲突时，在设计阶段解决：设计文档的"受影响的测试"写明测试怎么改，执行时先改测试、再改代码，然后走测试流程。agent 不能为了让测试通过自行改、删、跳过测试。

## 安装

把本仓库克隆下来，链接到 agent 的 skill 目录：

```bash
git clone https://github.com/Htomwu/project-init-skill.git
ln -s "$(pwd)/project-init-skill" ~/.claude/skills/project-init
ln -s "$(pwd)/project-init-skill" ~/.agents/skills/project-init
```

## 使用

在要管理的项目目录下开一个会话，输入 `/project-init`，或者说"初始化项目"。

初始化开始时会让你选择 agent 对你的称呼：可以选 agent 平时对你的称呼（来自记忆或 `git config user.name`）、中性的"你"，也可以自己填写。选定的称呼写进项目的 `AGENTS.md`，之后每次对话都按它称呼你；工作流文档目录也按称呼命名，例如选"Tom"就是 `docs/Tom/`。重新初始化时换了称呼，会征得你同意后把旧目录改名。

初始化之后不再需要这个 skill，直接对话即可：

| 想做的事 | 说 |
|---|---|
| 把想法变成设计 | 读 Ideas 做设计 |
| 审核设计 | 通过 / 提修改意见 |
| 开工 | 开始做 X |
| 小改动走快速通道 | 直接改 X |
| 审核回归测试 | 审核通过 |
| 验收 | 验收通过 / 说明哪条没达到 |

查看项目状态：打开 `docs/<称呼>/Dashboard.html`。

## 文件

| 文件 | 作用 |
|---|---|
| `SKILL.md` | 初始化步骤 |
| `templates/AGENTS.md` | 日常规则的正本 |
| `templates/DesignTemplate.md` | 设计文档模板 |
| `templates/CodeStyle.md` | 代码风格要求 |
| `templates/dashboard.py` | 看板生成脚本 |
| `templates/Overview.md`、`Ideas.md`、`Plan.md`、`History.md` | 各文档的初始模板 |
