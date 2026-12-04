#!/usr/bin/env python3
"""假的 multica 命令：状态存在 FAKE_STATE 指的 JSON 文件里。"""
import json
import os
import sys

path = os.environ["FAKE_STATE"]
state = json.load(open(path)) if os.path.exists(path) else {"items": {}, "writes": [], "steps": {}}
args = sys.argv[1:]
state.setdefault("calls", []).append(args)
while args[0] in ("--profile", "--workspace-id"):
    args = args[2:]


def flag(name):
    return args[args.index(name) + 1] if name in args else None


def items(kind):
    return state["items"].setdefault(kind, [])


def find(kind, ident):
    return next(x for x in items(kind) if x["id"] == ident)


cmd = args[:3]
out = {}
if cmd[:2] == ["workspace", "get"]:
    out = {"id": "ws1", "name": "测试"}
elif cmd[:2] == ["runtime", "list"]:
    out = [{"id": "rt1", "name": "only", "status": "online"}]
elif cmd[:2] == ["workflow", "get"]:
    out = {"steps": [{"status_key": k, "handler": v} for k, v in state["steps"].items()]}
elif cmd == ["workflow", "handoff", "set"]:
    state["writes"].append(args)
    state["steps"][args[4]] = {"type": "agent", "id": flag("--handler")}
elif cmd == ["agent", "skills", "list"]:
    out = [{"name": find("skill", i)["name"]} for i in find("agent", args[3]).get("skills", [])]
elif cmd == ["agent", "skills", "add"]:
    state["writes"].append(args)
    find("agent", args[3]).setdefault("skills", []).extend(flag("--skill-ids").split(","))
elif cmd == ["skill", "files", "list"]:
    out = [{"path": p} for p in find("skill", args[3]).get("files", [])]
elif cmd == ["skill", "files", "upsert"]:
    state["writes"].append(args)
    find("skill", args[3]).setdefault("files", []).append(flag("--path"))
elif cmd[:2] == ["issue", "list"]:
    out = {"issues": [i for i in items("issue") if i["project"] == flag("--project")], "has_more": False}
elif cmd[:2] == ["view", "list"] and flag("--project"):
    out = [v for v in items("view") if v["project"] == flag("--project")]
elif args[1] == "list":
    out = {"docs": items("doc")} if args[0] == "doc" else items(args[0])
elif args[1] == "get":
    out = find(args[0], args[2])
elif args[1] == "create":
    state["writes"].append(args)
    out = {"id": f"{args[0]}-{len(items(args[0]))}", "name": flag("--name"), "title": flag("--title"),
           "key": flag("--key"), "instructions": flag("--instructions"),
           "project": flag("--project"), "parent": flag("--parent"), "status": flag("--status"),
           "assignee": flag("--assignee") or flag("--assignee-id")}
    items(args[0]).append(out)
elif args[1] == "update":
    state["writes"].append(args)
    find(args[0], args[2])["instructions"] = flag("--instructions")
else:
    sys.exit(f"unknown: {args}")
json.dump(state, open(path, "w"))
print(json.dumps(out))
