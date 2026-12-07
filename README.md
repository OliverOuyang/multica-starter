# Multica 起步包（multica-starter）

**Multica 即用起步包：一条命令配齐 5 个分工智能体、两层审阅和验收，附 5 步中文上手教程；配好后日常只在聊天里说话。** 给刚装好 [Multica](https://github.com/multica-ai/multica)、还不知道智能体怎么分工的个人和小团队。

> Ready-to-use starter kit for Multica (multica-ai/multica): one command sets up 5 role-based agents with two-layer review and acceptance gates, plus a 5-step tutorial. Chinese-first. [English below](#english).

![一条命令配好：先演练、再真跑、再跑一遍零改动，网页里出现 5 个智能体和项目「Multica 上手」](assets/setup.gif)

## 适合谁

- **适合**：想让几个 AI 智能体分工干活（多智能体协作）、互相审、最后交给你验收，又不想从零写指令和流程、想要一套现成 Multica 模板的人。不只写代码，调研、写文档、定方案都能用。
- **不适合**：要成套的软件开发流水线（从需求到上线），去看 [multica-best-practices](https://github.com/it235/multica-best-practices)。

装之前要有：

1. 一台能一直开着、跑 `multica daemon` 的电脑（智能体在它上面干活）。
2. 一个配好的编程智能体账号，如 Claude Code、Codex。
3. Python 3.9 以上和 git；你是目标工作区的所有者或管理员。
4. 会在终端跑一条命令。不会也行：把本仓库链接交给你自己的智能体，让它照着 README 跑。

## 3 步快速开始

装了 Multica 桌面版的，先看下面「配置脚本说明」里 `--profile` 一条，每条命令都要加上。

```bash
# 1. 登录并启动守护进程（装好 Multica 后）
multica login && multica daemon start

# 2. 拿到本仓库，挑一个运行时
git clone <本仓库地址> multica-starter && cd multica-starter    # 地址在页面右上角 Code 按钮里
multica runtime list

# 3. 先演练再真跑
python3 tools/setup.py --runtime <运行时 ID> --dry-run
python3 tools/setup.py --runtime <运行时 ID>
```

然后打开项目「Multica 上手」，跟着父单「上手：我」走 5 步。参数、桌面版登录配置等细节见下面「配置脚本说明」。

## 配好后得到什么

| 智能体 | 管什么 |
|---|---|
| 主力搭档 | 日常对话主入口：拆目标、建单、派活，大部分事自己做并自验，重要改动打包成验收包交给你 |
| 执行员 | 接主力派来的执行单（带仓库和验收命令），送审、合并、交付一路做完 |
| 反方审阅 | 首审：和顾问同时审第 1 轮，只找最强反例、边界和漏掉的场景 |
| 顾问 | 终审：审方案、指令、skill，只给意见不动手 |
| 设计 | 界面、视觉风格和版式，自己截图评分 |

重要的单在交给你之前，要先过两层审阅：

```mermaid
flowchart LR
  A[你在聊天里说一句话] --> B[主力搭档建单、派活或自己做]
  B --> C[第 1 轮：反方审阅和顾问同时审，顾问合并结论]
  C -->|改完再用| G[改完再送，只给顾问确认]
  G -->|改完再用| B
  C -->|可以用| E[验收包交给你]
  G -->|可以用| E
  E -->|你提意见| G
  E --> F[你回一句（如「好」）或改成「已完成」]
```

![聊天里对主力搭档说一句话，它回计划、建单、派给执行员](assets/chat.gif)

![送审时 @ 反方审阅，反方审阅和顾问同时审、顾问合并结论；按意见改完再送只给顾问；验收包交给你，你回一句就验收完成](assets/review.gif)

另外还有：2 个 skill（`deep-research` 调研、`tracker-orchestration` 拆单和跟进）、送审交接用的状态、11 个标签、8 个视图、2 篇方法模板（方案、验收评论）。

## 上手教程

[一页看完的上手教程](tutorial/上手教程.md)。配置脚本会把它和 5 张教程单建进项目「Multica 上手」：认识工作区 → 派一件小事 → 派一件要建单的事 → 拍板和验收 → 反馈。教程单不指派任何智能体，不会自己开跑。

## 常见问题

### 要不要会写代码？

安装要会在终端跑一条命令，或者让你自己的智能体代跑；电脑上还要有 Python、git 和一直开着的 `multica daemon`。配好后日常只在右下角聊天里对主力搭档说话，建单、派活、送审都是智能体的事。

### 和 multica-best-practices 有什么区别？

multica-best-practices 是软件交付小队模板，覆盖从需求到上线的开发流水线。本仓库是通用分工：一个主力加审阅闸门和验收，配一套中文上手教程，调研、文档、方案这类非开发的事也能用。

### 用什么模型？

脚本不指定模型，所有智能体先挂在你指定的运行时上。配完在 Multica 里给每个智能体选模型；反方审阅建议和顾问用不同家的模型，审得更独立。

### 会不会动我已有的工作区？

按名字判断，已存在的就跳过，不覆盖你改过的内容（唯一例外：指令里没填上的 `{{agent:名字}}` 占位符会补成真实 ID）。先加 `--dry-run` 看会做什么；脚本开头打印目标工作区，不对就 Ctrl+C。最稳的做法是先在新工作区试。

### 配完第一步做什么？

先给每个智能体选模型和运行时，再打开项目「Multica 上手」，从父单「上手：我」的第 1 步开始。

### 怎么在 Multica 里给智能体分工？

一个主力负责对话和统筹，执行员只接带验收命令的单，两个审阅只审不改，设计管界面。分工和交接都写在 `agents/` 的指令和 `workspace/statuses.yaml` 的交接里，可以照着改。

## 配置脚本说明

```bash
multica runtime list                      # 挑一个运行时
python3 tools/setup.py --runtime <运行时 ID> --workspace-id <工作区 ID>
```

- `--workspace-id` 省略时用命令行当前工作区（`multica workspace list` 里带 `*` 的）。
- 先看会做什么：加 `--dry-run`，只打印改动命令。
- 可重复跑：按名字（状态按 key）判断已存在就跳过，不覆盖你改过的内容。唯一例外：指令里没填上的 `{{agent:名字}}` 占位符会补成真实 ID。
- 命令行报「No server configured」：装了桌面版时，登录存在单独的配置里。`ls "$HOME/.multica/profiles"` 列出配置名（桌面版常见的是 `personal`），用 `multica --profile <配置名> workspace list` 能列出你的工作区的那个就是。之后每条 `multica` 命令和脚本都加上 `--profile <配置名>`。
- 脚本开头会打印「目标工作区：名字（ID）」，不是你想要的就马上 Ctrl+C。

### 从旧版升级

2026-12-06 之前装过的：重跑脚本不会删东西，也不改已有智能体的指令（只补缺），旧版的审阅交接改完第 2 轮会卡住。手动做两步：

1. 去掉旧的「首审」状态：`multica workflow get default --output json` 存成文件，删掉 `first_review` 那一步，再 `multica workflow update default --steps-file <文件> --map first_review=advisor_review`（把正停在「首审」的单迁到「顾问审」），最后 `multica issue-status archive first_review`。
2. 同步指令：照本仓库提交「审阅交接不再卡住」（`git log --grep 审阅交接`）的改动，把主力搭档、执行员、反方审阅指令里改了的句子改到你工作区里对应的智能体上。

## 配完要你自己做

- **做教程前先**给每个智能体选模型和运行时（脚本统一先挂在你指定的那个运行时上，不指定模型）。反方审阅建议和顾问用不同家的模型。
- 侧边栏里把常用视图置顶。
- 执行员合并 PR 用 `gh`，需要先 `gh auth login`；涉及仓库的单要在工作区里登记仓库（`multica repo add`）。
- 读一遍 `agents/` 里的指令，按自己的习惯改。

## 里面有什么

| 目录 | 内容 |
|---|---|
| `agents/` | 指令和 `manifest.yaml`（简介、绑哪些 skill） |
| `skills/` | `deep-research`、`tracker-orchestration` |
| `workspace/` | 状态和交接、标签、视图、自定义属性（目前为空） |
| `docs/` | 方案模板、验收评论模板（`docs/plans/` 是本仓库的运营文档，不会导入工作区） |
| `tutorial/` | 上手教程、父单和 5 张子单的正文 |
| `tools/` | `setup.py`、`leak_scan.py` |
| `assets/` | 说明页用的动图（不导入工作区） |

`*.yaml` 用 JSON 语法写（JSON 也是合法 YAML），脚本不依赖第三方库。

## 没带什么

- 模型、运行时、密钥、MCP 配置、自动化（Autopilot）。
- 原工作区的任务单、评论、项目、测试题库。
- 原工作区的硬性检查脚本和钩子（派单检查、合并检查、状态闸门、定时扫描、一键建单脚本）。所以指令里的规矩靠智能体自觉遵守，没有程序强制拦截。
- 和个人订阅、个人机器、具体项目绑定的流程和文档。

这是一次性快照，不会和原工作区同步。

## 试跑

实测结果（2026-12-04，全新空工作区；2026-12-06 去掉旧的「首审」状态和交接后少 2 条）：第一遍执行 53 条改动，建出 5 个智能体、2 个 skill、11 个标签、8 个视图、5 个状态和 1 个交接、3 篇文档、1 个项目和 6 张教程单；第二遍执行 0 条。第一次用，建议先在一个空的测试工作区（如「multica-starter-试跑」）跑两遍，确认没问题再用到正式工作区。在仓库目录里，用你自己的终端：

```bash
P=()                                                  # 装了桌面版就写 P=(--profile 配置名)，如 P=(--profile personal)
multica "${P[@]}" workspace create --name "multica-starter-试跑" --slug starter-trial --output json   # 记下返回的 id
W=<上一步的 id>
multica "${P[@]}" --workspace-id "$W" runtime list           # 记下一个在线的运行时 ID
python3 tools/setup.py "${P[@]}" --workspace-id "$W" --runtime <运行时 ID>
python3 tools/setup.py "${P[@]}" --workspace-id "$W" --runtime <运行时 ID>   # 应显示执行 0 条
for k in agent skill label view issue-status project doc; do echo "== $k"; multica "${P[@]}" --workspace-id "$W" $k list; done
multica "${P[@]}" --workspace-id "$W" issue list --limit 100     # 应有 6 张教程单
multica "${P[@]}" --workspace-id "$W" workflow get default       # 「顾问审」这一步应交给顾问
```

没装桌面版的，先 `multica login` 和 `multica daemon start`，`P=()` 保持不变。

## 自检

```bash
python3 tools/leak_scan.py
python3 -m unittest discover -s tests -p "test_*.py"
```

## English

**multica-starter** is a ready-to-use starter kit for [Multica](https://github.com/multica-ai/multica), the shared task board where people and AI coding agents work as teammates. One command (`python3 tools/setup.py --runtime <runtime-id>`) sets up a multi-agent workflow template in your workspace:

- **5 role-based agents**: a main partner that plans, files issues and delegates; an executor that ships tasks with acceptance commands; a devil's-advocate first reviewer; an advisor final reviewer; and a designer.
- **Two-layer review and acceptance gates**: important work passes the first reviewer and the advisor before it reaches you for sign-off.
- **A 5-step tutorial** as Multica issues, plus 2 skills, statuses with review handoffs, 11 labels and 8 views.

The script is idempotent: it skips anything that already exists by name and supports `--dry-run`. It was tested on 2026-12-04 in a fresh workspace (55 changes on the first run, 0 on the second); since the old first-review status was removed on 2026-12-06, a first run makes 53.

**Chinese-first**: agent instructions and the tutorial are in Chinese. If you want a full software delivery pipeline instead, see [multica-best-practices](https://github.com/it235/multica-best-practices).

### How do I set up agents in Multica with this kit?

Install Multica, run `multica login` and `multica daemon start`, clone this repo, pick a runtime with `multica runtime list`, then run `python3 tools/setup.py --runtime <runtime-id> --dry-run` and again without `--dry-run`. With the Multica desktop app, add `--profile <name>` to every command (list names with `ls "$HOME/.multica/profiles"`); add `--workspace-id <id>` to target a workspace other than the current one. After that, choose a model for each agent in Multica and open the project 「Multica 上手」.

### What do I need before installing?

A computer that can keep `multica daemon` running, a coding agent account such as Claude Code or Codex, Python 3.9+ and git, and owner or admin rights on the target workspace.

## 许可证

MIT，见 [LICENSE](LICENSE)。
