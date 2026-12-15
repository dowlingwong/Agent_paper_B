"""Offline checks for tools/local_branches.py against disposable Git repositories."""
from pathlib import Path
import json
import os
import subprocess as sp
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools/local_branches.py"
OWNER = "11111111-2222-4333-8444-555555555555"
TASK = "local-20261215-02-driver"
REPORT = "compute-report-20261215-10-receipt"


class BranchPolicy(unittest.TestCase):
    def git(self, *args):
        return sp.check_output(["git", *args], cwd=self.repo, text=True, env=self.env,
                               stderr=sp.PIPE).strip()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "research"
        self.repo.mkdir()
        self.remote = str(self.repo.parent / "remote.git")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Offline")
        self.git("init", "--bare", "-q", self.remote)
        self.git("remote", "add", "origin", self.remote)
        self.git("commit", "--allow-empty", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD")
        self.git("push", "origin", "main", "HEAD:refs/heads/coord/compute")
        self.git("switch", "--detach")
        (self.repo / "COORDINATOR").write_text(f"holder: Claude Code session {OWNER} (offline)\n")
        (self.repo / "reports").mkdir()

    def publish(self, *rows):
        f = self.repo / "reports/local-branch-acceptance.tsv"
        if rows:
            f.write_text("".join("\t".join(row) + "\n" for row in rows))
        self.git("add", "COORDINATOR", "reports")
        self.git("commit", "-qm", "coordinator queue")
        self.git("push", "origin", "HEAD:refs/heads/coord/coordinator")

    def receipt(self, name=TASK, status="ACCEPTED", dest="main"):
        return (status, "card/02", name, self.base, dest)

    def check(self, code=0, owner=OWNER):
        cmd = [sys.executable, "-B", str(TOOL)]
        if owner:
            cmd += ["--collect", "--holder", owner]
        result = sp.run(cmd, cwd=self.repo, capture_output=True, text=True, env=self.env, timeout=30)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def test_verified_names_only_no_remote_writes_restore_and_replay(self):
        for name in (TASK, REPORT, "local-20261215-03-other"):
            self.git("branch", name)
        self.publish(self.receipt(), self.receipt(REPORT, dest="coord/compute"))
        old_remote = self.git("ls-remote", "origin")
        old_head = self.git("rev-parse", "HEAD")
        result = self.check()
        self.assertEqual(result["archived"], sorted([TASK, REPORT]))
        self.assertEqual(result["after"], 2)
        self.assertEqual(old_remote, self.git("ls-remote", "origin"))
        self.assertEqual(old_head, self.git("rev-parse", "HEAD"))
        self.assertEqual(self.check()["archived"], [])
        saved = f"refs/archive/paperb-accepted/{self.base}/{TASK}"
        self.assertEqual(self.git("rev-parse", saved), self.base)
        self.git("branch", TASK, saved)
        self.assertIn(TASK, self.check()["skipped"])

    def test_held_moved_unpublished_and_protected(self):
        moved, held = "tmp/local/revised", "review-20261215-02"
        names = ["main", "coord/compute", "exp/source", "author-work", "r1", "exam-x-test"]
        for name in names[1:] + [moved, held]:
            self.git("branch", name)
        self.git("commit", "--allow-empty", "-qm", "unpublished")
        unknown = self.git("rev-parse", "HEAD")
        self.git("branch", TASK)
        self.git("branch", "-f", moved, unknown)
        self.publish(*(self.receipt(name) for name in names), self.receipt(moved),
                     self.receipt(held), self.receipt(held, "HOLD"),
                     ("ACCEPTED", "02", TASK, unknown, "main"))
        result = self.check()
        self.assertEqual(result["archived"], [])
        self.assertEqual(result["skipped"][TASK], "not in published destination")
        self.assertEqual(result["skipped"][held], "hold")
        self.assertEqual(result["skipped"][moved], "tip changed")
        self.assertTrue(all(result["skipped"][n] == "protected" for n in names))

    def test_linked_worktree_and_files_are_untouched(self):
        w = self.repo.parent / "linked"
        self.git("worktree", "add", "-b", TASK, str(w), self.base)
        (w / "draft").write_text("staged")
        self.git("-C", str(w), "add", "draft")
        (w / "draft").write_text("edited")
        (w / "other").write_text("untracked")
        self.publish(self.receipt())
        self.assertEqual(self.check()["skipped"][TASK], "checked out")
        self.assertEqual(self.git("-C", str(w), "show", ":draft"), "staged")
        self.assertEqual((w / "draft").read_text(), "edited")
        self.assertEqual((w / "other").read_text(), "untracked")

    def test_no_ledger_no_cleanup_and_wrong_owner(self):
        self.git("branch", TASK)
        self.publish()
        self.assertEqual(self.check()["after"], 2)
        self.assertIn("holder", self.check(1, "wrong"))

    def test_stale_queue(self):
        self.git("branch", TASK)
        self.publish(self.receipt())
        self.git("update-ref", "refs/remotes/origin/coord/coordinator", self.base)
        self.assertIn("Stale queue", self.check(1))
        self.assertEqual(self.git("rev-parse", TASK), self.base)

    def test_bad_ledger_stops_whole_pass(self):
        self.git("branch", TASK)
        self.publish(self.receipt(), ("BAD", "entry"))
        self.assertIn("five tab-separated", self.check(1))
        self.assertEqual(self.git("rev-parse", TASK), self.base)

    def test_temporary_work_and_report_need_no_new_heads(self):
        before = self.git("for-each-ref", "--format=%(refname)", "refs/heads")
        w = str(self.repo.parent / "detached")
        self.git("worktree", "add", "--detach", w, self.base)
        self.git("-C", w, "commit", "--allow-empty", "-qm", "task")
        self.git("-C", w, "push", "origin", "HEAD:refs/heads/local-20261215-02")
        self.git("-C", w, "switch", "--detach", "origin/coord/compute")
        self.git("-C", w, "commit", "--allow-empty", "-qm", "report")
        self.git("-C", w, "push", "origin", "HEAD:refs/heads/coord/compute")
        self.assertEqual(self.git("-C", w, "rev-parse", "HEAD"), self.git("rev-parse", "origin/coord/compute"))
        self.assertEqual(before, self.git("for-each-ref", "--format=%(refname)", "refs/heads"))

    def test_stale_destination_and_active_operation(self):
        name = "local-round-close-20261215-b"
        self.git("branch", name)
        self.publish(self.receipt(name))
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.assertIn("stale", self.check()["skipped"][name])
        self.git("update-ref", "refs/remotes/origin/main", self.base)
        self.git("bisect", "start")
        self.assertIn("operation", self.check(1))
        self.git("bisect", "reset")
        self.assertEqual(self.check()["archived"], [name])

    def test_limit_counts_shared_heads_only(self):
        for i in range(19):
            self.git("branch", f"manual-{i}")
        self.git("tag", "keep")
        self.git("update-ref", "refs/archive/other", self.base)
        self.assertEqual(self.check(owner=None)["after"], 20)
        self.git("branch", TASK)
        self.publish(self.receipt())
        self.assertTrue(self.check(code=2, owner=None)["over_limit"])
        self.assertEqual(self.check()["after"], 20)


if __name__ == "__main__":
    unittest.main()
