import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import setup  # noqa: E402


class SetupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name, "state.json")
        env = mock.patch.dict(os.environ, {"MULTICA_CLI_PATH": str(ROOT / "tests/fake_multica.py"),
                                           "FAKE_STATE": str(self.state)})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(os.chdir, os.getcwd())

    def run_setup(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            setup.main(list(args))
        return out.getvalue()

    def load(self):
        return json.loads(self.state.read_text())

    def test_creates_everything_once(self):
        self.run_setup()
        first = self.load()
        want = lambda p, k: len(setup.load(p)[k])
        self.assertEqual(len(first["items"]["agent"]), want("agents/manifest.yaml", "agents"))
        self.assertEqual(len(first["items"]["label"]), want("workspace/labels.yaml", "labels"))
        self.assertEqual(len(first["items"]["view"]), want("workspace/views.yaml", "views") + 1)
        self.assertEqual(len(first["items"]["issue-status"]), want("workspace/statuses.yaml", "statuses"))
        self.assertEqual(len(first["items"]["skill"]), 2)
        self.assertEqual(len(first["items"]["doc"]), 3)
        [project] = first["items"]["project"]
        parent, *steps = first["items"]["issue"]
        self.assertEqual([parent["title"], *(s["title"] for s in steps)], [setup.PARENT, *setup.STEPS])
        self.assertEqual({s["parent"] for s in steps}, {parent["id"]})
        for i in first["items"]["issue"]:
            self.assertEqual((i["project"], i["status"], i["assignee"]), (project["id"], "todo", None))
        view = next(v for v in first["items"]["view"] if v["name"] == "上手进度")
        self.assertEqual(view["project"], project["id"])
        self.assertEqual(len(first["steps"]), 2)
        executor = next(a for a in first["items"]["agent"] if a["name"] == "执行员")
        self.assertEqual(len(executor["skills"]), 2)
        for a in first["items"]["agent"]:
            self.assertNotIn("{{agent:", a["instructions"])
        self.assertIn("完成，本次执行 0 条", self.run_setup())
        self.assertEqual(self.load()["writes"], first["writes"])

    def test_dry_run_writes_nothing(self):
        out = self.run_setup("--dry-run")
        self.assertIn("multica agent create", out)
        self.assertIn("multica workflow handoff set", out)
        self.assertEqual(out.count("multica issue create"), 6)
        self.assertEqual(self.load()["writes"], [])

    def test_passes_profile_and_workspace(self):
        out = self.run_setup("--profile", "personal", "--workspace-id", "w1")
        self.assertIn("目标工作区：测试（ws1）", out)
        calls = self.load()["calls"]
        self.assertGreater(len(calls), 10)
        for c in calls:
            self.assertEqual(c[:4], ["--profile", "personal", "--workspace-id", "w1"], c)

    def test_resumes_missing_skill_files(self):
        self.run_setup()
        state = self.load()
        skill = next(s for s in state["items"]["skill"] if s.get("files"))
        lost = skill["files"].pop()
        self.state.write_text(json.dumps(state))
        self.assertIn("本次执行 1 条", self.run_setup())
        self.assertIn(lost, next(s for s in self.load()["items"]["skill"] if s["id"] == skill["id"])["files"])


if __name__ == "__main__":
    unittest.main()
