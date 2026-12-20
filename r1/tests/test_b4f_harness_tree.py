"""Hardened harness-root check for §4F (compute/20261219-75 addendum 78: R4, R5, N4).

``b4f_executor.verify_harness_tree`` must not trust the index or ``git status``.
Synthetic checkouts cover each rule; the four cases Local found (assume-unchanged,
skip-worktree, a shadow package hidden by ``info/exclude`` or the global
excludesFile, a stale ``.pyc``) also run on a real clone of the 9bb4168 pin, where
``git status`` is shown to be empty before the check refuses.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import b4f_consumers as CS
from r1.c3 import b4f_executor as E
from r1.c3 import b4f_guards as G
from r1.c3 import d3c_audit_isolation as AI
from r1.c3.d3 import adapter as A


def _git(root: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"})
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                          check=True, env=env).stdout.strip()


def _status(root: Path) -> str:
    return _git(root, "status", "--porcelain=v1", "--untracked-files=all", "--ignore-submodules=none")


@pytest.fixture(autouse=True)
def _bytecode_off(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.setattr(sys, "pycache_prefix", None)
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "harness"
    (root / "src" / "pkg").mkdir(parents=True)
    (root / "src" / "pkg" / "__init__.py").write_text("")
    (root / "src" / "pkg" / "client.py").write_text("VALUE = 1\n")
    (root / "nodes" / "openml_x" / "data_cache").mkdir(parents=True)
    (root / "nodes" / "openml_x" / "data_cache" / ".gitignore").write_text("*\n!.gitignore\n")
    (root / "nodes" / "openml_x" / "benchmark.py").write_text("B = 1\n")
    (root / "run.sh").write_text("#!/bin/sh\n")
    os.chmod(root / "run.sh", 0o755)
    (root / ".gitignore").write_text("__pycache__/\n")
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "pin")
    pin = _git(root, "rev-parse", "HEAD")
    tree = _git(root, "rev-parse", "HEAD^{tree}")
    return SimpleNamespace(root=root, pin=pin, tree=tree, files=6)


def _verify(r, **kw):
    kw.setdefault("expected_commit", r.pin)
    kw.setdefault("expected_tree", r.tree)
    return E.verify_harness_tree(r.root, **kw)


# --- synthetic rules -------------------------------------------------------------------

def test_clean_checkout_passes_and_records_tree_and_count(repo):
    rec = _verify(repo)
    assert rec == {"root": str(repo.root.resolve()), "commit": repo.pin, "tree": repo.tree,
                   "verified_files": repo.files, "data_cache_files": 0,
                   "bytecode_rule": "refuse_pycache"}


def test_git_blob_id_matches_hash_object_no_filters(repo):
    path = repo.root / "src" / "pkg" / "client.py"
    assert E._git_blob_id(path.read_bytes()) == _git(repo.root, "hash-object", "--no-filters", str(path))


def test_refuses_tree_other_than_pinned_tree(repo):
    with pytest.raises(E.B4FHarnessRefusal, match="pinned tree"):
        _verify(repo, expected_tree="0" * 40)


def test_section4f_pin_defaults_to_the_pinned_tree():
    assert E.B4F_HARNESS_COMMIT == A.HARNESS_PIN
    assert E.B4F_HARNESS_TREE == "c520138e36ae46d6fb27715ff3a37748d5324ad8"
    assert E.B4F_BYTECODE_RULE == "refuse_pycache"


def test_refuses_assume_unchanged_edit_that_git_status_hides(repo):
    (repo.root / "src" / "pkg" / "client.py").write_text("VALUE = 2\n")
    _git(repo.root, "update-index", "--assume-unchanged", "src/pkg/client.py")
    assert _status(repo.root) == ""
    with pytest.raises(E.B4FHarnessRefusal, match="tag 'h'"):
        _verify(repo)


def test_refuses_skip_worktree_edit_that_git_status_hides(repo):
    (repo.root / "src" / "pkg" / "client.py").write_text("VALUE = 3\n")
    _git(repo.root, "update-index", "--skip-worktree", "src/pkg/client.py")
    assert _status(repo.root) == ""
    with pytest.raises(E.B4FHarnessRefusal, match="tag 'S'"):
        _verify(repo)


def test_refuses_edit_even_when_index_stat_matches(repo):
    # Same size, refreshed index: only content verification by blob id catches it.
    path = repo.root / "src" / "pkg" / "client.py"
    path.write_text("VALUE = 9\n")
    with pytest.raises(E.B4FHarnessRefusal, match="content differs from blob"):
        _verify(repo)


def test_refuses_shadow_package_hidden_by_info_exclude(repo):
    shadow = repo.root / "src" / "shadowpkg"
    shadow.mkdir()
    (shadow / "__init__.py").write_text("X = 1\n")
    with (repo.root / ".git" / "info" / "exclude").open("a") as fh:
        fh.write("src/shadowpkg/\n")
    assert _status(repo.root) == ""
    with pytest.raises(E.B4FHarnessRefusal, match="foreign directory 'src/shadowpkg'"):
        _verify(repo)


def test_refuses_shadow_module_hidden_by_global_excludes_file(repo, tmp_path):
    excludes = tmp_path / "home" / "global-excludes"
    excludes.write_text("shadow_mod.py\n")
    (tmp_path / "home" / ".gitconfig").write_text(f"[core]\n\texcludesFile = {excludes}\n")
    (repo.root / "src" / "shadow_mod.py").write_text("Y = 1\n")
    assert _status(repo.root) == ""
    with pytest.raises(E.B4FHarnessRefusal, match="foreign path 'src/shadow_mod.py'"):
        _verify(repo)


def test_refuses_stale_pyc_in_ignored_pycache(repo):
    cache = repo.root / "src" / "pkg" / "__pycache__"
    cache.mkdir()
    (cache / f"client.{sys.implementation.cache_tag}.pyc").write_bytes(b"\x00" * 16)
    assert _status(repo.root) == ""
    with pytest.raises(E.B4FHarnessRefusal, match="foreign directory 'src/pkg/__pycache__'"):
        _verify(repo)


def test_refuses_sourceless_pyc_next_to_source(repo):
    (repo.root / "src" / "pkg" / "evil.pyc").write_bytes(b"\x00" * 16)
    with pytest.raises(E.B4FHarnessRefusal, match="foreign path 'src/pkg/evil.pyc'"):
        _verify(repo)


def test_bytecode_rule_refuses_pycache_prefix(repo, monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "pycache_prefix", str(tmp_path / "pyc"))
    with pytest.raises(E.B4FHarnessRefusal, match="pycache_prefix"):
        _verify(repo)


def test_bytecode_rule_refuses_bytecode_writes(repo, monkeypatch):
    monkeypatch.setattr(sys, "dont_write_bytecode", False)
    with pytest.raises(E.B4FHarnessRefusal, match="PYTHONDONTWRITEBYTECODE"):
        _verify(repo)


def test_refuses_foreign_empty_directory_and_nested_git(repo):
    (repo.root / "nodes" / "extra").mkdir()
    with pytest.raises(E.B4FHarnessRefusal, match="foreign directory 'nodes/extra'"):
        _verify(repo)


def test_refuses_foreign_symlink(repo):
    os.symlink(repo.root / "src" / "pkg", repo.root / "src" / "alias")
    with pytest.raises(E.B4FHarnessRefusal, match="foreign path 'src/alias'"):
        _verify(repo)


def test_refuses_pin_file_replaced_by_symlink(repo, tmp_path):
    other = tmp_path / "client_copy.py"
    path = repo.root / "src" / "pkg" / "client.py"
    other.write_bytes(path.read_bytes())
    path.unlink()
    os.symlink(other, path)
    with pytest.raises(E.B4FHarnessRefusal, match="not a regular file"):
        _verify(repo)


def test_refuses_missing_pin_file(repo):
    (repo.root / "nodes" / "openml_x" / "benchmark.py").unlink()
    with pytest.raises(E.B4FHarnessRefusal, match="missing on disk"):
        _verify(repo)


def test_refuses_executable_bit_change(repo):
    os.chmod(repo.root / "run.sh", 0o644)
    with pytest.raises(E.B4FHarnessRefusal, match="executable bit"):
        _verify(repo)


def test_refuses_index_path_not_in_pin(repo):
    (repo.root / "new.txt").write_text("n\n")
    _git(repo.root, "add", "new.txt")
    with pytest.raises(E.B4FHarnessRefusal, match="index paths differ|foreign path"):
        _verify(repo)


def test_inherited_git_environment_is_ignored(repo, tmp_path, monkeypatch):
    decoy = tmp_path / "decoy"
    decoy.mkdir()
    _git(decoy, "init", "-q")
    monkeypatch.setenv("GIT_DIR", str(decoy / ".git"))
    monkeypatch.setenv("GIT_INDEX_FILE", str(tmp_path / "decoy.index"))
    assert _verify(repo)["commit"] == repo.pin


def test_gitlink_must_be_an_empty_directory(tmp_path):
    root = tmp_path / "with-sub"
    root.mkdir()
    (root / "a.txt").write_text("a\n")
    _git(root, "init", "-q")
    _git(root, "add", "a.txt")
    _git(root, "update-index", "--add", "--cacheinfo", "160000,1af5ef124d2c2e0cabbf53576212bf5dc7361174,sub")
    _git(root, "commit", "-q", "-m", "pin")
    (root / "sub").mkdir()
    pin = _git(root, "rev-parse", "HEAD")
    rec = E.verify_harness_tree(root, expected_commit=pin)
    assert rec["verified_files"] == 2
    (root / "sub" / "planted.py").write_text("Z = 1\n")
    with pytest.raises(E.B4FHarnessRefusal, match="gitlink 'sub'"):
        E.verify_harness_tree(root, expected_commit=pin)


# --- declared data cache ---------------------------------------------------------------

def _cache_file(repo, name="openml/data.arff", data=b"rows\n"):
    path = repo.root / "nodes" / "openml_x" / "data_cache" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return f"nodes/openml_x/data_cache/{name}", hashlib.sha256(data).hexdigest()


def test_declared_data_cache_file_passes_by_its_digest(repo):
    rel, digest = _cache_file(repo)
    rec = _verify(repo, data_cache_sha256={rel: digest})
    assert rec["data_cache_files"] == 1 and rec["verified_files"] == repo.files


def test_undeclared_data_cache_file_refused(repo):
    _cache_file(repo)
    with pytest.raises(E.B4FHarnessRefusal, match="foreign directory 'nodes/openml_x/data_cache/openml'"):
        _verify(repo)


def test_declared_data_cache_file_with_other_bytes_refused(repo):
    rel, _ = _cache_file(repo)
    with pytest.raises(E.B4FHarnessRefusal, match="data-cache file"):
        _verify(repo, data_cache_sha256={rel: "f" * 64})


def test_declared_data_cache_file_missing_refused(repo):
    with pytest.raises(E.B4FHarnessRefusal, match="declared data-cache files missing"):
        _verify(repo, data_cache_sha256={"nodes/openml_x/data_cache/absent.arff": "f" * 64})


@pytest.mark.parametrize("rel", [
    "src/pkg/shadow.py", "nodes/openml_x/benchmark.py", "nodes/openml_x/data_cache/x.py",
    "nodes/openml_x/data_cache/../../../src/pkg/s.txt", "nodes/openml_x/data_cache/__pycache__/a.bin",
    "nodes/openml_x/data_cache/.gitignore",
])
def test_declaration_cannot_whitelist_code_or_pin_paths(repo, rel):
    with pytest.raises(E.B4FHarnessRefusal, match="declared data-cache path"):
        _verify(repo, data_cache_sha256={rel: "f" * 64})


# --- R5: the audit root ----------------------------------------------------------------

def test_audit_root_production_runner_needs_env_root(repo, monkeypatch):
    monkeypatch.delenv("B4F_AUDIT_HARNESS_ROOT", raising=False)
    with pytest.raises(E.B4FHarnessRefusal, match="B4F_AUDIT_HARNESS_ROOT is not set"):
        E._check_audit_harness({"harness_root": str(repo.root)}, E.production_audit_runner)


def test_audit_root_must_resolve_to_the_arm_root(repo, tmp_path, monkeypatch):
    monkeypatch.setenv("B4F_AUDIT_HARNESS_ROOT", str(tmp_path))
    with pytest.raises(E.B4FHarnessRefusal, match="does not resolve to the arm root"):
        E._check_audit_harness({"harness_root": str(repo.root)}, E.production_audit_runner)
    with pytest.raises(E.B4FHarnessRefusal, match="does not resolve to the arm root"):
        E._check_audit_harness({}, lambda *a: [])
    monkeypatch.delenv("B4F_AUDIT_HARNESS_ROOT")
    with pytest.raises(E.B4FHarnessRefusal, match="no audit harness root"):
        E._check_audit_harness({}, lambda *a: [])


def test_audit_root_runs_the_hardened_check(repo, monkeypatch):
    # The synthetic repo is not the §4F pin, so the default pin refuses it ...
    monkeypatch.setenv("B4F_AUDIT_HARNESS_ROOT", str(repo.root))
    with pytest.raises(E.B4FHarnessRefusal, match="is not the pin"):
        E._check_audit_harness({"harness_root": str(repo.root)}, E.production_audit_runner)
    # ... and with the pin patched to the synthetic one, a hidden shadow file still refuses.
    original = E.verify_harness_tree
    monkeypatch.setattr(E, "verify_harness_tree",
                        lambda root, **kw: original(root, expected_commit=repo.pin, **kw))
    rec =E._check_audit_harness({"harness_root": str(repo.root)}, E.production_audit_runner)
    assert rec["root"] == str(repo.root.resolve()) and rec["commit"] == repo.pin
    assert rec["tree"] == repo.tree and rec["source"] == "B4F_AUDIT_HARNESS_ROOT"
    assert rec["runner"] == "production"
    (repo.root / "src" / "pkg" / "hidden.py").write_text("H = 1\n")
    with (repo.root / ".git" / "info" / "exclude").open("a") as fh:
        fh.write("hidden.py\n")
    with pytest.raises(E.B4FHarnessRefusal, match="foreign path 'src/pkg/hidden.py'"):
        E._check_audit_harness({"harness_root": str(repo.root)}, E.production_audit_runner)


def test_audit_executor_refuses_before_any_fit_and_records_refusal(tmp_path, monkeypatch):
    monkeypatch.delenv("B4F_AUDIT_HARNESS_ROOT", raising=False)
    not_a_checkout = tmp_path / "not-a-checkout"
    not_a_checkout.mkdir()
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    row = {"campaign_id": "openml_climate__s11300005",
           "task": "openml_climate", "start_seed": 11300005, "order": 4,
           "arm_order": ["L", "K", "P", "X"],
           "audit_seeds": list(range(11400001, 11400011))}
    attempt_id = f"{row['campaign_id']}__a01"
    attempt_root = tmp_path / "attempt"
    attempt_root.mkdir()
    policy = AI.PathPolicy(permitted_read_roots=[attempt_root, tmp_path],
                           permitted_write_roots=[attempt_root, tmp_path])
    consumers = CS.B4FConsumerBoundary(
        admission_unit_id=row["campaign_id"], attempt_id=attempt_id,
        unit_root=attempt_root, policy=policy)
    consumers.prepare_roots()
    charged = []
    cfg = {"schema": E.EXECUTOR_SCHEMA, "roster_row": row, "harness_root": str(not_a_checkout),
           "audit_runner": lambda *_a, **_k: (_ for _ in ()).throw(
               AssertionError("runner must not be called on a harness refusal")),
           "audit_environment_probe": lambda: {"ok": True}}
    with pytest.raises(E.B4FHarnessRefusal):
        E.audit_executor(unit_id=row["campaign_id"], attempt_id=attempt_id,
                         attempt_root=attempt_root, consumers=consumers,
                         audit_fit=lambda **kw: charged.append(dict(kw)), limits=None,
                         executor_config=cfg)
    assert charged == []
    import json
    refusal = json.loads((attempt_root / "audits" / f"harness-refusal-{attempt_id}.json").read_text())
    assert refusal["fits_started"] == 0 and refusal["label_read"] is False
    assert not (attempt_root / "audits" / f"cache-{attempt_id}.jsonl").exists()
    assert not isinstance(E.B4FHarnessRefusal("x"), G.B4FEnvironmentRefusal)


# --- R4 on a real clone of the 9bb4168 pin ---------------------------------------------

@pytest.fixture
def real_pin(tmp_path):
    source = Path(os.environ.get("AR_HARNESS_ROOT", "")).resolve()
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    probe = subprocess.run(["git", "-C", str(source), "cat-file", "-e",
                            f"{E.B4F_HARNESS_COMMIT}^{{commit}}"], env=env, capture_output=True)
    if probe.returncode != 0:
        pytest.skip(f"AR_HARNESS_ROOT {source} is not a git repository holding the 9bb4168 pin")
    root = tmp_path / "real-9bb4168"
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(source), str(root)],
                   env=env, check=True, capture_output=True)
    _git(root, "checkout", "-q", "--detach", E.B4F_HARNESS_COMMIT)
    assert _status(root) == ""
    return root


def test_real_pin_clean_clone_passes(real_pin):
    rec = E.verify_harness_tree(real_pin)
    assert rec["commit"] == E.B4F_HARNESS_COMMIT and rec["tree"] == E.B4F_HARNESS_TREE
    assert rec["verified_files"] == 506


def test_real_pin_assume_unchanged(real_pin):
    path = real_pin / "src" / "autoresearch" / "control_plane" / "campaign.py"
    path.write_bytes(path.read_bytes() + b"\n# planted\n")
    _git(real_pin, "update-index", "--assume-unchanged", "src/autoresearch/control_plane/campaign.py")
    assert _status(real_pin) == ""
    with pytest.raises(E.B4FHarnessRefusal, match="not clean"):
        E.verify_harness_tree(real_pin)


def test_real_pin_skip_worktree(real_pin):
    path = real_pin / "src" / "autoresearch" / "llm" / "langchain_client.py"
    path.write_bytes(path.read_bytes() + b"\nPLANTED = True\n")
    _git(real_pin, "update-index", "--skip-worktree", "src/autoresearch/llm/langchain_client.py")
    assert _status(real_pin) == ""
    with pytest.raises(E.B4FHarnessRefusal, match="not clean"):
        E.verify_harness_tree(real_pin)


def test_real_pin_shadow_package_in_nodes_hidden_by_exclude(real_pin, tmp_path):
    task = sorted(p.name for p in (real_pin / "nodes").iterdir() if p.name.startswith("openml_"))[0]
    shadow = real_pin / "nodes" / task / "sklearn"
    shadow.mkdir()
    (shadow / "__init__.py").write_text("raise SystemExit('shadow')\n")
    with (real_pin / ".git" / "info" / "exclude").open("a") as fh:
        fh.write(f"nodes/{task}/sklearn/\n")
    excludes = tmp_path / "home" / "global-excludes"
    excludes.write_text("autoresearch_shadow.py\n")
    (tmp_path / "home" / ".gitconfig").write_text(f"[core]\n\texcludesFile = {excludes}\n")
    (real_pin / "src" / "autoresearch_shadow.py").write_text("S = 1\n")
    assert _status(real_pin) == ""
    with pytest.raises(E.B4FHarnessRefusal, match="not clean: foreign"):
        E.verify_harness_tree(real_pin)
    import shutil
    shutil.rmtree(shadow)
    with pytest.raises(E.B4FHarnessRefusal, match="foreign path 'src/autoresearch_shadow.py'"):
        E.verify_harness_tree(real_pin)


def test_real_pin_stale_pyc(real_pin):
    cache = real_pin / "src" / "autoresearch" / "manager" / "__pycache__"
    cache.mkdir()
    (cache / f"langgraph_manager.{sys.implementation.cache_tag}.pyc").write_bytes(b"\x00" * 16)
    assert _status(real_pin) == ""
    with pytest.raises(E.B4FHarnessRefusal, match="__pycache__"):
        E.verify_harness_tree(real_pin)
