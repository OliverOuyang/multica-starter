#!/usr/bin/env python3
"""扫仓库里所有受版本控制和未忽略的文件，命中禁词就退出码 1。

    python3 tools/leak_scan.py [目录]
    python3 tools/leak_scan.py --stdin   # 扫标准输入（PR 标题、正文、提交信息）

专有名词只存「长度 + 小写 SHA-256」，免得禁词表本身把名字公开出去。
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    "UUID": r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}",
    "单号": r"MULT-\d+",
    "回归题编号": r"(?<![A-Za-z0-9_])R\d{1,3}(?![A-Za-z0-9_])",
    "IP": r"(?<![\d.])(?!127\.0\.0\.1(?![\d.]))(?:\d{1,3}\.){3}\d{1,3}(?![\d.])",
    "邮箱": r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}",
    "本机路径": r"/Us" r"ers/|/home/\w|~" r"/|[A-Z]:\\|fi" r"le://",
    "机器名": r"(?<![A-Za-z])(?:M" r"ac|G1" r"6|V" r"PS)(?![A-Za-z])",
    "密钥": r"(?:sk-|ghp_|github_pat_|mul_|mat_)[A-Za-z0-9_-]{16,}",
}
HASHED = [
    (2, "1340558609b818387d21eb2f9a0045bd589bc00fe8fe2a82780bd644b51c6445"),
    (5, "7d02df10356e018382ca7cd167ad1f94d00f7e21dd08f6f0d1ff58748dec8e0d"),
    (6, "435d92ccc60fcc20f07fc4654627aef7897d47e0ec4baea631d2273a5dba7568"),
    (6, "5e2d82cbc971f731d22f59e8993f63865f0dd4b85c27a052a0709bc07e8ac009"),
    (6, "7dfef7aed2105b7eceb4d34e1ad84fdad4693bd5de041e1b47079efeb6001a83"),
    (6, "e26ef3b9bb0244244935f0176e2e4b5b623be3634276ee897810a380ae8c1314"),
    (7, "61a881df2f426222462b7da88aaa5496f7db09ac19aaa48fa3fd9d90acb0b9d8"),
    (7, "b4fde3cb4d420e8f3f809306e29882c9d6112a3ab5834a519322970e8e61153d"),
    (8, "b07ec327d75c97599409702ae5b5a44e76ce1b69e9cba41ac2348529e66851b4"),
    (9, "01efc73a799a1b2ea2b133d2b88d975a3ac9eec0e6afeb0cbb06044ee08aa3d2"),
    (9, "a9f08c7706d241a2f20a47928e6469f5d6bed7d2fdcf01679a102e4e059b248a"),
    (9, "fefaa42da40ecf93662a6f2852c1d4315ff7593420cd3538f6eaf6afee38f1a2"),
    (10, "36b1b501d4a82859ddb29db790515525bcdf986791e602fd603a1a2663d8b19d"),
    (10, "5125a5a463392f97f662d8bd02e623ecb74555e6777d3f999a5e14d6086bba14"),
    (10, "ced7b0338c52ec29c694443962b678b849de0b4be4c943077047b9c28fb0163a"),
    (11, "7dd772ab7dad191cc7af65c2bc60a5cc6d57e8f723a952efd129cfe7f1b004a7"),
    (13, "271644fcba97613fc0f6b29e846b4747208eeac9a77e2d738b8efd247f18d50f"),
    (13, "8314c0f0d4cd80f447c9d9e826e99aef08c4b69459e39e45adf0b0db1c5a75c9"),
    (16, "703bc8ec52890e19fbc0cc5c92b52bcbe80832e7830a0eb72eab09e07ea55d14"),
]


IMAGES = {".gif", ".png", ".jpg", ".jpeg"}


def scan_text(text, hashed=HASHED):
    """返回 [(行号, 类别, 命中内容)]。"""
    hits = []
    for no, line in enumerate(text.splitlines(), 1):
        for kind, pattern in PATTERNS.items():
            hits += [(no, kind, m.group(0)) for m in re.finditer(pattern, line)]
        low = line.lower()
        for size, digest in hashed:
            for i in range(len(low) - size + 1):
                if hashlib.sha256(low[i:i + size].encode()).hexdigest() == digest:
                    hits.append((no, "专有名词", line[i:i + size]))
    return hits


def files(root):
    out = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                         capture_output=True, check=True).stdout.decode()
    return [f for f in out.split("\0") if f]


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args == ["--stdin"]:
        hits = scan_text(sys.stdin.read())
        for no, kind, _ in hits:
            print(f"标准输入:{no}: {kind}")  # 不印原文：公开仓库的 Actions 日志外人能看
        print(f"命中 {len(hits)} 处。" if hits else "未发现禁词。")
        return 1 if hits else 0
    root = Path(args[0]) if args else Path(__file__).resolve().parent.parent
    bad = 0
    for name in files(root):
        path = root / name
        if not path.is_file():
            continue
        if path.suffix.lower() in IMAGES:
            # 图片只扫文件名：压缩字节里随机凑出的禁词全是误报，画面隐私靠人逐帧看
            print(f"{name}: 图片，只扫文件名")
            text = ""
        else:
            data = path.read_bytes()
            if b"\0" in data:  # UTF-16 文本或未知二进制：按 UTF-8 扫不出禁词，宁可报错不静默放过
                print(f"{name}: 含 NUL 字节，没法按文本扫，请转成 UTF-8 或确认后加进图片后缀")
                bad += 1
                continue
            text = data.decode("utf-8", errors="replace")
        for no, kind, found in scan_text(name) + scan_text(text):
            print(f"{name}:{no}: {kind}：{found}")
            bad += 1
    print(f"命中 {bad} 处。" if bad else "未发现禁词。")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
