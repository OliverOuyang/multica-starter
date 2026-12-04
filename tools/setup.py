#!/usr/bin/env python3
"""把本仓库的配置建进当前 Multica 工作区。按名字（状态按 key）判断已存在就跳过，可重复跑。

    python3 tools/setup.py --runtime <运行时 ID 或名字> [--workspace-id <ID>] [--profile <配置名>] [--dry-run]

workspace/*.yaml 和 agents/manifest.yaml 用 JSON 写（JSON 也是合法 YAML），所以不用装第三方库。
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLACEHOLDER = re.compile(r"\{\{agent:([^}]+)\}\}")
PROJECT = "Multica 上手"
PARENT = "上手：我"
STEPS = ["第 1 步：认识工作区", "第 2 步：派一件小事当场做完", "第 3 步：派一件要建单的事走完全流程",
         "第 4 步：拍板和验收", "第 5 步：反馈"]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


class Multica:
    def __init__(self, workspace, profile, dry_run):
        self.base = [os.environ.get("MULTICA_CLI_PATH") or "multica"]
        if profile:
            self.base += ["--profile", profile]
        if workspace:
            self.base += ["--workspace-id", workspace]
        self.dry_run = dry_run
        self.created = 0

    def read(self, *args):
        r = subprocess.run([*self.base, *args, "--output", "json"], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            sys.exit(f"失败：multica {' '.join(args)}\n{r.stderr.strip()}")
        return json.loads(r.stdout)

    def write(self, *args):
        """执行一条改动命令，返回解析后的 JSON；--dry-run 只打印。"""
        self.created += 1
        if self.dry_run:
            print("multica " + shlex.join(args))
            return {"id": "<新建后的ID>"}
        r = subprocess.run([*self.base, *args, "--output", "json"], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            sys.exit(f"失败：multica {' '.join(args[:3])}\n{r.stderr.strip()}")
        print("已执行：" + " ".join(args[:3]))
        return json.loads(r.stdout) if r.stdout.strip().startswith(("{", "[")) else {}


def statuses(m):
    have = {s["key"] for s in m.read("issue-status", "list", "--include-archived")}
    for s in load("workspace/statuses.yaml")["statuses"]:
        if s["key"] not in have:
            m.write("issue-status", "create", "--key", s["key"], "--name", s["name"], "--category", s["category"],
                    "--color", s["color"], "--icon", s["icon"], "--description", s["description"])


def labels(m):
    have = {x["name"]: x["id"] for x in m.read("label", "list", "--full-id")}
    for x in load("workspace/labels.yaml")["labels"]:
        if x["name"] not in have:
            have[x["name"]] = m.write("label", "create", "--name", x["name"], "--color", x["color"],
                                      "--description", x["description"])["id"]
    return have


def properties(m):
    wanted = load("workspace/properties.yaml")["properties"]
    if not wanted:
        return
    have = {p["name"] for p in m.read("property", "list", "--include-archived")}
    for p in wanted:
        if p["name"] not in have:
            options = [a for o in p.get("options", []) for a in ("--option", o)]
            m.write("property", "create", "--name", p["name"], "--type", p["type"], *options)


def views(m, label_ids, tmp):
    have = {v["name"] for v in m.read("view", "list")}
    for i, v in enumerate(load("workspace/views.yaml")["views"]):
        if v["name"] in have:
            continue
        query = dict(v["query"])
        if "labelFilters" in query:
            query["labelFilters"] = [label_ids[n] for n in query["labelFilters"]]
        f = tmp / f"view{i}.json"
        f.write_text(json.dumps({"query": query, "display": v["display"]}, ensure_ascii=False), encoding="utf-8")
        m.write("view", "create", "--name", v["name"], "--visibility", v["visibility"], "--definition-file", str(f))


def skills(m):
    have = {s["name"]: s["id"] for s in m.read("skill", "list")}
    for d in sorted((ROOT / "skills").iterdir()):
        main = d / "SKILL.md"
        if not main.is_file():
            continue
        name = d.name
        new = name not in have
        if new:
            desc = re.search(r"^description: (.+)$", main.read_text(encoding="utf-8"), re.M).group(1)
            have[name] = m.write("skill", "create", "--name", name, "--description", desc,
                                 "--content-file", str(main))["id"]
        refs = sorted(d.glob("references/*.md"))
        if not refs:
            continue
        # 上次中途失败时 skill 已在但附件不全，所以逐个补缺的
        files = set() if new and m.dry_run else {f["path"] for f in m.read("skill", "files", "list", have[name])}
        for f in refs:
            rel = f.relative_to(d).as_posix()
            if rel not in files:
                m.write("skill", "files", "upsert", have[name], "--path", rel, "--content-file", str(f))
    return have


def pick_runtime(m, wanted):
    runtimes = m.read("runtime", "list")
    if wanted:
        hit = [r for r in runtimes if wanted in (r["id"], r["name"])]
    else:
        hit = [r for r in runtimes if r.get("status") == "online"]
    if len(hit) == 1:
        return hit[0]["id"]
    listing = "\n".join(f"  {r['id']}  {r['name']}（{r.get('status')}）" for r in runtimes) or "  （没有，先启动后台程序）"
    sys.exit(f"请用 --runtime 指定一个运行时：\n{listing}")


def agents(m, skill_ids, runtime):
    manifest = load("agents/manifest.yaml")["agents"]
    have = {a["name"]: a["id"] for a in m.read("agent", "list", "--include-archived")}
    new = set()
    for a in manifest:
        if a["name"] in have:
            continue
        if runtime[0] is None:
            runtime[0] = pick_runtime(m, runtime[1])
        args = ["agent", "create", "--name", a["name"], "--description", a["description"],
                "--instructions", text(f"agents/{a['name']}.md"), "--runtime-id", runtime[0],
                "--visibility", "workspace"]
        if a.get("conversation_starters"):
            args += ["--conversation-starters", json.dumps(a["conversation_starters"], ensure_ascii=False)]
        have[a["name"]] = m.write(*args)["id"]
        new.add(a["name"])
    # 指令里互相 @ 要用真实 ID，所以全部建完再回填；只换占位符，不覆盖朋友改过的内容
    for a in manifest:
        name = a["name"]
        if name in new and m.dry_run:
            current = text(f"agents/{name}.md")
        else:
            current = m.read("agent", "get", have[name]).get("instructions") or ""
        filled = PLACEHOLDER.sub(lambda x: have.get(x.group(1), x.group(0)), current)
        for left in PLACEHOLDER.findall(filled):
            print(f"警告：{name} 的指令里找不到智能体「{left}」，占位符保留", file=sys.stderr)
        if filled != current:
            m.write("agent", "update", have[name], "--instructions", filled)
        if a["skills"]:
            attached = set() if name in new and m.dry_run else {
                s["name"] for s in m.read("agent", "skills", "list", have[name])}
            missing = [skill_ids[s] for s in a["skills"] if s not in attached]
            if missing:
                m.write("agent", "skills", "add", have[name], "--skill-ids", ",".join(missing))
    return have


def handoffs(m, agent_ids):
    steps = {s["status_key"]: s for s in m.read("workflow", "get", "default")["steps"]}
    for h in load("workspace/statuses.yaml")["handoffs"]:
        handler = steps.get(h["status_key"], {}).get("handler") or {}
        if handler.get("type", "none") != "none":
            continue
        m.write("workflow", "handoff", "set", "default", h["status_key"], "--handler", agent_ids[h["agent"]],
                "--instructions", h["instructions"], "--next", h["next_status_key"], "--back", h["back_status_key"])


def docs(m):
    have = {d["title"] for d in m.read("doc", "list")["docs"]}
    for f in [*sorted((ROOT / "docs").glob("*.md")), ROOT / "tutorial/上手教程.md"]:
        if f.stem not in have:
            m.write("doc", "create", "--title", f.stem, "--content-file", str(f))


def tutorial(m):
    projects = {p["title"]: p["id"] for p in m.read("project", "list")}
    new = PROJECT not in projects
    project = m.write("project", "create", "--title", PROJECT)["id"] if new else projects[PROJECT]
    skip_read = new and m.dry_run  # 项目还没真建出来，没东西可查
    have = {}
    more = not skip_read
    offset = 0
    while more:
        page = m.read("issue", "list", "--project", project, "--limit", "100", "--offset", str(offset))
        have.update({i["title"]: i["id"] for i in page["issues"]})
        offset += len(page["issues"])
        more = page["has_more"]

    def issue(title, body, *extra):
        if title not in have:
            # 不指派任何人：指派给智能体会立刻开跑
            have[title] = m.write("issue", "create", "--title", title, "--project", project, "--status", "todo",
                                  "--description-file", str(ROOT / body), *extra)["id"]
        return have[title]

    parent = issue(PARENT, "tutorial/parent.md")
    for n, title in enumerate(STEPS, 1):
        issue(title, f"tutorial/steps/{n}.md", "--parent", parent)
    views = set() if skip_read else {v["name"] for v in m.read("view", "list", "--project", project)}
    if "上手进度" not in views:
        m.write("view", "create", "--name", "上手进度", "--project", project, "--view-mode", "board",
                "--grouping", "status", "--visibility", "workspace")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runtime", help="建智能体用的运行时（ID 或名字）；只有一个在线时可省略")
    ap.add_argument("--workspace-id", help="目标工作区；省略则用 multica 当前工作区")
    ap.add_argument("--profile", help="multica 配置名；装了桌面版、命令行报「No server configured」时用")
    ap.add_argument("--dry-run", action="store_true", help="只打印将执行的改动命令（仍会读取现状）")
    a = ap.parse_args(argv)
    m = Multica(a.workspace_id, a.profile, a.dry_run)
    # CLI 只读当前目录内的文件
    os.chdir(ROOT)
    ws = m.read("workspace", "get")
    print(f"目标工作区：{ws['name']}（{ws['id']}）")
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".setup-") as tmp:
        statuses(m)
        label_ids = labels(m)
        properties(m)
        views(m, label_ids, Path(tmp))
        skill_ids = skills(m)
        agent_ids = agents(m, skill_ids, [None, a.runtime])
        handoffs(m, agent_ids)
        docs(m)
        tutorial(m)
    print(f"{'将执行' if a.dry_run else '完成，本次执行'} {m.created} 条改动命令。")


if __name__ == "__main__":
    main()
