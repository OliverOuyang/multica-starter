import contextlib
import hashlib
import io
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import leak_scan  # noqa: E402


class ScanTest(unittest.TestCase):
    def test_patterns(self):
        # 样例拼接着写，扫描器扫本文件时才不会命中
        for bad in ["id 12345678-" + "1234-1234-1234-123456789abc", "见MULT" + "-12说的", "回归题 R" + "7",
                    "连 10.1" + ".2.3", "127.0" + ".0.10", "a@" + "b.co", "cd ~" + "/work", "/Us" + "ers/x",
                    "C:" + "\\Us" + "ers\\x", "在 G" + "16 上", "M" + "ac 的"]:
            self.assertTrue(leak_scan.scan_text(bad), bad)

    def test_clean(self):
        for ok in ["改到 10.3 节", "127.0.0.1:8080", "macOS 和 machine", "PR#3 的 R 值", "sha256 ABR12"]:
            self.assertEqual(leak_scan.scan_text(ok), [], ok)

    def test_hashed_word_any_case_inside_text(self):
        hashed = [(6, hashlib.sha256(b"secret").hexdigest())]
        self.assertEqual(leak_scan.scan_text("看SeCrEt仓库", hashed), [(1, "专有名词", "SeCrEt")])

    def test_exit_code_includes_untracked(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            f = Path(d, "a.md")
            for content, code in (("干净", 0), ("MULT" + "-1", 1)):
                f.write_text(content, encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(leak_scan.main([d]), code)

    def test_images_skip_content_other_binaries_scanned(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            bad = ("MULT" + "-1").encode()
            cases = [("a.gif", b"GIF\0" + bad, 0), ("MULT" + "-1.png", b"\0", 1),
                     ("a.txt", ("MULT" + "-1").encode("utf-16"), 1)]
            for name, data, code in cases:
                for f in Path(d).iterdir():
                    if f.is_file():
                        f.unlink()
                Path(d, name).write_bytes(data)
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(leak_scan.main([d]), code, name)

    def test_stdin(self):
        for content, code in (("干净", 0), ("x MULT" + "-1 y", 1)):
            with mock.patch("sys.stdin", io.StringIO(content)), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(leak_scan.main(["--stdin"]), code)


if __name__ == "__main__":
    unittest.main()
