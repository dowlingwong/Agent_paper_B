"""Exercise the shared limit with disposable repositories. No network or real worktrees."""
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools/worktree_budget.py"


class WorktreeBudget(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / "research"
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Offline")
        self.git("config", "user.email", "test@example.invalid")
        (self.repo / "tracked").write_text("baseline")
        (self.repo / ".gitignore").write_text("ignored\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.sha = self.git("rev-parse", "HEAD")
        self.git("update-ref", "refs/remotes/origin/main", self.sha)

    def git(self, *args):
        return sp.check_output(["git", *args], cwd=self.repo, text=True, env=self.env, stderr=sp.PIPE).strip()

    def run_tool(self, *args, cwd=None):
        return sp.run([sys.executable, "-B", str(TOOL), *map(str, args)], cwd=cwd or self.repo,
                      text=True, env=self.env, capture_output=True, timeout=30)

    def add(self, name, purpose="routine", cwd=None):
        return self.run_tool("--add", self.root / name, "--base", self.sha, "--purpose", purpose, cwd=cwd)

    def fill(self, total):
        for i in range(1, total):
            self.git("worktree", "add", "-q", "--detach", str(self.root / f"wt{i}"), self.sha)

    def test_shared_count_reserve_and_concurrent_last_slot(self):
        self.fill(23)
        self.assertEqual(self.add("ordinary").returncode, 0)
        self.assertEqual(json.loads(self.run_tool().stdout)["state"], "reserve-only")
        self.assertNotEqual(self.add("extra", cwd=self.root / "ordinary").returncode, 0)
        for i in range(7):
            self.assertEqual(self.add(f"reserve{i}", "review").returncode, 0)
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            jobs = [pool.submit(self.add, f"last{i}", "evidence", self.root / f"wt{i+1}") for i in range(2)]
            self.assertEqual(sorted(job.result().returncode for job in jobs), [0, 1])
        self.assertNotEqual(self.add("overflow", "recovery").returncode, 0)
        self.assertFalse((self.root / "overflow").exists())
        self.assertEqual(json.loads(self.run_tool().stdout)["total"], 32)
        self.assertEqual(self.git("for-each-ref", "--format=%(refname)", "refs/heads"), "refs/heads/main")

    def test_inherited_overage_does_not_remove_or_create(self):
        self.fill(33)
        self.assertEqual(json.loads(self.run_tool().stdout)["over_by"], 1)
        self.assertNotEqual(self.add("home", "worker-home").returncode, 0)
        self.assertEqual(json.loads(self.run_tool().stdout)["total"], 33)

    def test_reuse_check_never_changes_dirty_or_ignored_files(self):
        self.assertEqual(self.add("scratch").returncode, 0)
        w = self.root / "scratch"
        def check():
            return self.run_tool("--check-reuse", w)
        self.assertTrue(json.loads(check().stdout)["owner_release_required"])
        for f in ["ignored", "untracked"]:
            (w / f).write_text("keep")
            self.assertNotEqual(check().returncode, 0)
            self.assertEqual((w / f).read_text(), "keep")
            (w / f).unlink()
        (w / "tracked").write_text("staged")
        self.git("-C", str(w), "add", "tracked")
        (w / "tracked").write_text("edited")
        self.assertNotEqual(check().returncode, 0)
        self.assertEqual(self.git("-C", str(w), "show", ":tracked"), "staged")
        self.assertEqual((w / "tracked").read_text(), "edited")

    def test_protect_primary_attached_locked_unpublished_and_hidden_changes(self):
        self.assertNotEqual(self.run_tool("--check-reuse", self.repo).returncode, 0)
        w = self.root / "scratch"
        self.git("worktree", "add", "-b", "named", str(w), self.sha)
        self.assertNotEqual(self.run_tool("--check-reuse", w).returncode, 0)
        self.git("-C", str(w), "switch", "--detach")
        self.git("worktree", "lock", str(w))
        self.assertNotEqual(self.run_tool("--check-reuse", w).returncode, 0)
        self.git("worktree", "unlock", str(w))
        self.git("-C", str(w), "update-index", "--assume-unchanged", "tracked")
        self.assertNotEqual(self.run_tool("--check-reuse", w).returncode, 0)
        self.git("-C", str(w), "update-index", "--no-assume-unchanged", "tracked")
        self.git("-C", str(w), "commit", "--allow-empty", "-qm", "unpublished")
        self.assertNotEqual(self.run_tool("--check-reuse", w).returncode, 0)

    def test_refuse_non_pinned_base_or_occupied_destination(self):
        self.assertNotEqual(self.run_tool("--add", self.root / "q", "--base", "main").returncode, 0)
        self.assertNotEqual(self.add("research").returncode, 0)
        self.assertEqual(json.loads(self.run_tool().stdout)["total"], 1)


if __name__ == "__main__":
    unittest.main()
