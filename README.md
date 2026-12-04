# Multica 起步包

一套可直接用的 Multica 工作区配置：一套上手教程、5 个分工明确的智能体（主力搭档、执行员、顾问、反方审阅、设计）、2 个 skill、状态和送审交接、标签、视图、2 篇方法模板。一条命令建进你自己的工作区。

> 配置脚本 2026-12-04 在一个全新的空工作区实测过：第一遍建好全部配置，第二遍零新建。用到正式工作区前，仍建议先按下面「试跑」一节在测试工作区跑一遍。

## 前提

1. 装好 Multica（含 `multica` 命令行）。
2. `multica login`。
3. `multica daemon start`（智能体要靠它在你的电脑上跑）。
4. 有 Python 3.9 以上和 git；你是目标工作区的所有者或管理员。
5. 建议用新工作区。已有工作区里同名的东西会被当作「已存在」跳过。

## 一条命令配置

```bash
multica runtime list                      # 挑一个运行时
python3 tools/setup.py --runtime <运行时 ID> --workspace-id <工作区 ID>
```

- `--workspace-id` 省略时用命令行当前工作区（`multica workspace list` 里带 `*` 的）。
- 先看会做什么：加 `--dry-run`，只打印改动命令。
- 可重复跑：按名字（状态按 key）判断已存在就跳过，不覆盖你改过的内容。唯一例外：指令里没填上的 `{{agent:名字}}` 占位符会补成真实 ID。
- 命令行报「No server configured」：装了桌面版时，登录存在单独的配置里。`ls "$HOME/.multica/profiles"` 列出配置名（桌面版常见的是 `personal`），用 `multica --profile <配置名> workspace list` 能列出你的工作区的那个就是。之后每条 `multica` 命令和脚本都加上 `--profile <配置名>`。
- 脚本开头会打印「目标工作区：名字（ID）」，不是你想要的就马上 Ctrl+C。
- 也可以把本 README 交给你自己的智能体，让它照着跑。

配好后打开项目「Multica 上手」，跟着父单「上手：我」走。教程单不指派任何智能体，不会自己开跑。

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
| `docs/` | 方案模板、验收评论模板 |
| `tutorial/` | 上手教程、父单和 5 张子单的正文 |
| `tools/` | `setup.py`、`leak_scan.py` |

`*.yaml` 用 JSON 语法写（JSON 也是合法 YAML），脚本不依赖第三方库。

## 没带什么

- 模型、运行时、密钥、MCP 配置、自动化（Autopilot）。
- 原工作区的任务单、评论、项目、测试题库。
- 原工作区的硬性检查脚本和钩子（派单检查、合并检查、状态闸门、定时扫描、一键建单脚本）。所以指令里的规矩靠智能体自觉遵守，没有程序强制拦截。
- 和个人订阅、个人机器、具体项目绑定的流程和文档。

这是一次性快照，不会和原工作区同步。

## 试跑

实测结果（2026-12-04，全新空工作区）：第一遍执行 55 条改动，建出 5 个智能体、2 个 skill、11 个标签、8 个视图、6 个状态和 2 个交接、3 篇文档、1 个项目和 6 张教程单；第二遍执行 0 条。第一次用，建议先在一个空的测试工作区（如「multica-starter-试跑」）跑两遍，确认没问题再用到正式工作区。在仓库目录里，用你自己的终端：

```bash
P=()                                                  # 装了桌面版就写 P=(--profile 配置名)，如 P=(--profile personal)
multica "${P[@]}" workspace create --name "multica-starter-试跑" --slug starter-trial --output json   # 记下返回的 id
W=<上一步的 id>
multica "${P[@]}" --workspace-id "$W" runtime list           # 记下一个在线的运行时 ID
python3 tools/setup.py "${P[@]}" --workspace-id "$W" --runtime <运行时 ID>
python3 tools/setup.py "${P[@]}" --workspace-id "$W" --runtime <运行时 ID>   # 应显示执行 0 条
for k in agent skill label view issue-status project doc; do echo "== $k"; multica "${P[@]}" --workspace-id "$W" $k list; done
multica "${P[@]}" --workspace-id "$W" issue list --limit 100     # 应有 6 张教程单
multica "${P[@]}" --workspace-id "$W" workflow get default       # 首审、顾问审两步应分别交给反方审阅和顾问
```

没装桌面版的，先 `multica login` 和 `multica daemon start`，`P=()` 保持不变。

## 自检

```bash
python3 tools/leak_scan.py
python3 -m unittest discover -s tests -p "test_*.py"
```

## 许可证

MIT，见 [LICENSE](LICENSE)。
