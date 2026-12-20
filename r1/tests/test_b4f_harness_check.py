"""Launch-path harness check for §4F (compute/20261219-75 addendum 75, B3 revision).

``b4f_executor.check_imported_harness`` must refuse a wrong commit, a dirty
root, a file digest mismatch and any manifest/root mismatch.  Synthetic git
checkouts in tmp_path stand in for the harness; one test checks the harness
this process actually imported against an independent git reading.
"""
from __future__ import annotations

import hashlib
import importlib
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import b4f_executor as E
from r1.c3.d3 import adapter as A

PKG = "pbc_b4f_hchk"


def _git(root: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"})
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                          check=True, env=env).stdout.strip()


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def harness(tmp_path, monkeypatch):
    """A clean synthetic harness checkout whose bound module is importable from it."""
    root = tmp_path / "harness"
    pkg = root / "src" / PKG
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text("")
    (pkg / "client.py").write_text("VALUE = 1\n")
    (root / "other.txt").write_text("a\n")
    (root / ".gitignore").write_text("__pycache__/\n")
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "pin")
    pin = _git(root, "rev-parse", "HEAD")
    monkeypatch.syspath_prepend(str(root / "src"))
    for name in [m for m in sys.modules if m == PKG or m.startswith(PKG + ".")]:
        monkeypatch.delitem(sys.modules, name)
    monkeypatch.setenv("AR_HARNESS_ROOT", str(root))
    monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "1")
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    files = {f"{PKG}.client": (f"src/{PKG}/client.py", _sha(pkg / "client.py"))}
    return SimpleNamespace(root=root, pin=pin, files=files, pkg=pkg)


def _check(h, *, manifest_commit=None, harness_root=None, files=None, imported_root=None,
           expected_commit=None):
    return E.check_imported_harness(
        SimpleNamespace(harness_commit=h.pin if manifest_commit is None else manifest_commit),
        harness_root=h.root if harness_root is None else harness_root,
        expected_commit=h.pin if expected_commit is None else expected_commit,
        expected_files=h.files if files is None else files,
        imported_root=h.root if imported_root is None else imported_root)


def test_clean_pinned_root_passes_and_records(harness):
    record = _check(harness)
    assert record["commit"] == harness.pin and record["dirty"] is False
    assert record["root"] == str(harness.root.resolve())
    assert record["file_sha256"] == {f"src/{PKG}/client.py": harness.files[f"{PKG}.client"][1]}


def test_refuses_manifest_commit_other_than_pin(harness):
    with pytest.raises(E.B4FHarnessRefusal, match="manifest harness_commit"):
        _check(harness, manifest_commit="0" * 40)


def test_refuses_checkout_head_other_than_pin(harness):
    (harness.root / "other.txt").write_text("b\n")
    _git(harness.root, "commit", "-q", "-am", "later")
    assert _git(harness.root, "rev-parse", "HEAD") != harness.pin
    with pytest.raises(E.B4FHarnessRefusal, match="HEAD"):
        _check(harness)


def test_refuses_dirty_tracked_file(harness):
    (harness.root / "other.txt").write_text("edited\n")
    with pytest.raises(E.B4FHarnessRefusal, match="not clean"):
        _check(harness)


def test_refuses_untracked_file(harness):
    (harness.root / "src" / PKG / "shadow.py").write_text("X = 1\n")
    with pytest.raises(E.B4FHarnessRefusal, match="not clean"):
        _check(harness)


def test_refuses_staged_change(harness):
    (harness.root / "new.txt").write_text("n\n")
    _git(harness.root, "add", "new.txt")
    with pytest.raises(E.B4FHarnessRefusal, match="not clean"):
        _check(harness)


def test_refuses_file_digest_mismatch(harness):
    rel, _ = harness.files[f"{PKG}.client"]
    with pytest.raises(E.B4FHarnessRefusal, match="sha256"):
        _check(harness, files={f"{PKG}.client": (rel, "f" * 64)})


def test_refuses_modified_bound_file_even_with_matching_pin_list(harness):
    # Edited bytes: the digest refusal fires before the dirty-tree refusal.
    (harness.pkg / "client.py").write_text("VALUE = 2\n")
    with pytest.raises(E.B4FHarnessRefusal, match="sha256"):
        _check(harness)


def test_refuses_ar_harness_root_unset(harness, monkeypatch):
    monkeypatch.delenv("AR_HARNESS_ROOT")
    with pytest.raises(E.B4FHarnessRefusal, match="AR_HARNESS_ROOT is not set"):
        _check(harness)


def test_refuses_ar_harness_root_other_than_imported(harness, tmp_path, monkeypatch):
    other = tmp_path / "other-root"
    other.mkdir()
    monkeypatch.setenv("AR_HARNESS_ROOT", str(other))
    with pytest.raises(E.B4FHarnessRefusal, match="AR_HARNESS_ROOT"):
        _check(harness)


def test_refuses_config_harness_root_other_than_imported(harness, tmp_path):
    with pytest.raises(E.B4FHarnessRefusal, match="executor_config.harness_root"):
        _check(harness, harness_root=tmp_path / "elsewhere")


def test_refuses_missing_config_harness_root(harness):
    with pytest.raises(E.B4FHarnessRefusal, match="executor_config.harness_root"):
        E.check_imported_harness(SimpleNamespace(harness_commit=harness.pin), harness_root=None,
                                 expected_commit=harness.pin, expected_files=harness.files,
                                 imported_root=harness.root)


def test_refuses_module_loaded_from_another_root(harness, tmp_path, monkeypatch):
    # Same package name, same bytes, but imported from a second copy: the root is not the one imported.
    copy = tmp_path / "copy"
    (copy / "src" / PKG).mkdir(parents=True)
    for name in ("__init__.py", "client.py"):
        (copy / "src" / PKG / name).write_bytes((harness.pkg / name).read_bytes())
    monkeypatch.syspath_prepend(str(copy / "src"))
    importlib.invalidate_caches()
    with pytest.raises(E.B4FHarnessRefusal, match="was loaded from"):
        _check(harness)


def test_refuses_archive_without_git(harness, tmp_path, monkeypatch):
    archive = tmp_path / "archive"
    (archive / "src" / PKG).mkdir(parents=True)
    for name in ("__init__.py", "client.py"):
        (archive / "src" / PKG / name).write_bytes((harness.pkg / name).read_bytes())
    monkeypatch.syspath_prepend(str(archive / "src"))
    monkeypatch.setenv("AR_HARNESS_ROOT", str(archive))
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    importlib.invalidate_caches()
    with pytest.raises(E.B4FHarnessRefusal, match="git checkout"):
        E.check_imported_harness(SimpleNamespace(harness_commit=harness.pin), harness_root=archive,
                                 expected_commit=harness.pin, expected_files=harness.files,
                                 imported_root=archive)


def test_refuses_root_that_is_a_subdirectory_of_another_checkout(tmp_path, monkeypatch):
    outer = tmp_path / "outer"
    inner = outer / "vendored"
    (inner / "src" / PKG).mkdir(parents=True)
    (inner / "src" / PKG / "__init__.py").write_text("")
    (inner / "src" / PKG / "client.py").write_text("VALUE = 3\n")
    _git(outer, "init", "-q")
    _git(outer, "add", "-A")
    _git(outer, "commit", "-q", "-m", "outer")
    pin = _git(outer, "rev-parse", "HEAD")
    for name in [m for m in sys.modules if m == PKG or m.startswith(PKG + ".")]:
        monkeypatch.delitem(sys.modules, name)
    monkeypatch.syspath_prepend(str(inner / "src"))
    monkeypatch.setenv("AR_HARNESS_ROOT", str(inner))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    files = {f"{PKG}.client": (f"src/{PKG}/client.py", _sha(inner / "src" / PKG / "client.py"))}
    with pytest.raises(E.B4FHarnessRefusal, match="top level"):
        E.check_imported_harness(SimpleNamespace(harness_commit=pin), harness_root=inner,
                                 expected_commit=pin, expected_files=files, imported_root=inner)


def test_inherited_git_overrides_do_not_redirect_the_check(harness, tmp_path, monkeypatch):
    decoy = tmp_path / "decoy"
    decoy.mkdir()
    _git(decoy, "init", "-q")
    (decoy / "d.txt").write_text("d\n")
    _git(decoy, "add", "-A")
    _git(decoy, "commit", "-q", "-m", "decoy")
    monkeypatch.setenv("GIT_DIR", str(decoy / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(decoy))
    assert _check(harness)["commit"] == harness.pin


def test_pinned_constants_name_the_manifest_pin_and_three_files():
    assert E.B4F_HARNESS_COMMIT == A.HARNESS_PIN == "9bb416805175149eb87b71f28d77530572aa4bce"
    assert {rel for rel, _ in E.B4F_HARNESS_FILES.values()} == {
        "src/autoresearch/llm/langchain_client.py",
        "src/autoresearch/manager/langgraph_manager.py",
        "src/autoresearch/control_plane/campaign.py",
    }


def test_actually_imported_harness_matches_an_independent_reading():
    """The real imported root passes exactly when an independent git reading says it should."""
    root = Path(A.HARNESS).resolve()
    manifest = SimpleNamespace(harness_commit=A.HARNESS_PIN)
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def git(*args):
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, env=env)
        return r.returncode, r.stdout.strip()

    rc_top, top = git("rev-parse", "--show-toplevel")
    rc_head, head = git("rev-parse", "HEAD")
    _, status = git("status", "--porcelain=v1", "--untracked-files=all")
    digests_ok = all(
        hashlib.sha256((root / rel).read_bytes()).hexdigest() == want
        for rel, want in E.B4F_HARNESS_FILES.values())
    expected_pass = (rc_top == 0 and Path(top).resolve() == root and rc_head == 0
                     and head == E.B4F_HARNESS_COMMIT and not status and digests_ok
                     and Path(os.environ.get("AR_HARNESS_ROOT", "")).resolve() == root)
    if expected_pass:
        assert E.check_imported_harness(manifest, harness_root=root)["commit"] == head
    else:
        with pytest.raises(E.B4FHarnessRefusal):
            E.check_imported_harness(manifest, harness_root=root)
