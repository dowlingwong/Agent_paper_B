"""§4F OpenML data caches (compute/20261219-75 add. 80 R6). CPU only; synthetic git checkouts.

* an ``openml_*`` task needs >= 1 declared cache file under ``nodes/<task>/data_cache/`` (arm and
  audit); no network fetch; add. 82 C7: exactly the four sklearn files (data, features, qualities,
  download) for one data id, and the map digest bound in ``harness_data_cache_map_sha256``;
* a declared cache file that is untracked (no ignore rule in the pin) is admitted by the launch
  clean check only by its own SHA-256; anything else untracked still refuses;
* the production audit runner stages caches through the verifying stager, so ``run_config``'s
  fallback to the L8 pilot cache path is never reached; ``B4F_AUDIT_DATA_CACHE_ROOT`` is refused.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import b4f_executor as E
from r1.c3 import b4f_guards as G
from r1.c3.d3 import audit as G6
from r1.tests.test_b4f_harness_check import harness  # noqa: F401  (fixture)

TASK = "openml_breast_w"
REL = f"nodes/{TASK}/data_cache/org/openml/www/datasets/15/dataset.arff"
BW = f"nodes/{TASK}/data_cache/openml/openml.org"
FOUR = [f"{BW}/api/v1/json/data/15.gz", f"{BW}/api/v1/json/data/features/15.gz",
        f"{BW}/api/v1/json/data/qualities/15.gz", f"{BW}/data/v1/download/52350/breast-w.arff.gz"]


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _plant(root: Path, rel: str = REL, data: bytes = b"@relation x\n") -> str:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return _sha(data)


def _check(h, declared):
    return E.check_imported_harness(
        SimpleNamespace(harness_commit=h.pin), harness_root=h.root, expected_commit=h.pin,
        expected_files=h.files, imported_root=h.root, data_cache_sha256=declared)


# ------------------------------------------------------------------------------- declared map

def test_openml_task_needs_a_declared_cache_file():
    with pytest.raises(E.B4FHarnessRefusal, match="no declared data-cache file"):
        E.declared_openml_cache_files(TASK, None)
    with pytest.raises(E.B4FHarnessRefusal, match="no declared data-cache file"):
        E.declared_openml_cache_files(TASK, {"nodes/openml_sonar/data_cache/a.arff": "0" * 64})
    with pytest.raises(E.B4FHarnessRefusal, match="no declared data-cache file"):  # prefix is exact
        E.declared_openml_cache_files(TASK, {f"nodes/{TASK}_x/data_cache/a.arff": "0" * 64})
    assert E.declared_openml_cache_files(TASK, {r: "0" * 64 for r in FOUR}) == 4
    assert E.declared_openml_cache_files("digits_mlp", None) == 0


@pytest.mark.parametrize("bad", ["one_file", "three_of_four", "extra_fifth", "wrong_kind", "ids_differ",
                                 "two_downloads", "not_sklearn_layout"])
def test_c7_openml_map_must_be_exactly_the_four_sklearn_files(bad):
    four = {r: "0" * 64 for r in FOUR}
    m = {"one_file": {FOUR[3]: "0" * 64},
         "three_of_four": {r: "0" * 64 for r in FOUR[:3]},
         "extra_fifth": dict(four, **{f"{BW}/api/v1/json/data/16.gz": "0" * 64}),
         "wrong_kind": dict({r: "0" * 64 for r in FOUR[:3]}, **{f"{BW}/data/v1/download/52350/x.csv": "0" * 64}),
         "ids_differ": dict({r: "0" * 64 for r in FOUR[1:]}, **{f"{BW}/api/v1/json/data/16.gz": "0" * 64}),
         "two_downloads": dict({r: "0" * 64 for r in FOUR[:3]},
                               **{f"{BW}/data/v1/download/52350/a.arff.gz": "0" * 64,
                                  f"{BW}/data/v1/download/52351/b.arff.gz": "0" * 64}),
         "not_sklearn_layout": {REL: "0" * 64}}[bad]
    with pytest.raises(E.B4FHarnessRefusal, match="incomplete data-cache map"):
        E.declared_openml_cache_files(TASK, m)


def test_c7_map_digest_is_bound_in_the_executor_config():
    four = {r: "0" * 64 for r in FOUR}
    digest = E.data_cache_map_sha256(four)
    assert digest == hashlib.sha256(json.dumps(four, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert E.bound_data_cache_map({"harness_data_cache_sha256": four,
                                   "harness_data_cache_map_sha256": digest}) == four
    for bad in (None, "0" * 64, E.data_cache_map_sha256({})):
        with pytest.raises(E.B4FHarnessRefusal, match="harness_data_cache_map_sha256"):
            E.bound_data_cache_map({"harness_data_cache_sha256": four, "harness_data_cache_map_sha256": bad})
    changed = dict(four, **{FOUR[0]: "1" * 64})
    with pytest.raises(E.B4FHarnessRefusal, match="harness_data_cache_map_sha256"):
        E.bound_data_cache_map({"harness_data_cache_sha256": changed, "harness_data_cache_map_sha256": digest})
    assert E.bound_data_cache_map({}) == {}
    with pytest.raises(E.B4FHarnessRefusal):
        E.bound_data_cache_map({"harness_data_cache_map_sha256": digest})


# ------------------------------------------------------------------------------- launch clean check

def test_untracked_declared_cache_file_is_admitted_by_its_digest(harness):  # noqa: F811
    want = _plant(harness.root)
    record = _check(harness, {REL: want})
    assert record["data_cache_files"] == 1 and record["dirty"] is False


def test_untracked_cache_file_refused_unless_declared_with_its_digest(harness):  # noqa: F811
    want = _plant(harness.root)
    with pytest.raises(E.B4FHarnessRefusal, match="foreign"):
        _check(harness, None)
    with pytest.raises(E.B4FHarnessRefusal, match="sha256"):
        _check(harness, {REL: "0" * 64})
    _plant(harness.root, f"nodes/{TASK}/data_cache/extra.arff", b"y")
    with pytest.raises(E.B4FHarnessRefusal, match="foreign path"):
        _check(harness, {REL: want})


def test_declared_cache_file_missing_refuses(harness):  # noqa: F811
    with pytest.raises(E.B4FHarnessRefusal, match="missing"):
        _check(harness, {REL: "0" * 64})


def test_other_untracked_entries_still_refuse_with_a_declared_cache(harness):  # noqa: F811
    want = _plant(harness.root)
    (harness.root / "other.txt").write_text("edited\n")
    with pytest.raises(E.B4FHarnessRefusal, match="not clean"):
        _check(harness, {REL: want})


# ------------------------------------------------------------------------------- audit stager

def _audit_tree(tmp_path, files):
    root = tmp_path / "h"
    cache = root / "nodes" / TASK / "data_cache"
    cache.mkdir(parents=True)
    for name, data in files.items():
        (cache / name).write_bytes(data)
    node_dir = tmp_path / "work" / TASK
    (node_dir / "data_cache").mkdir(parents=True)
    for name, data in files.items():
        (node_dir / "data_cache" / name).write_bytes(data)
    return root, node_dir


def test_stager_verifies_the_copy_and_rechecks_after_each_seed(tmp_path):
    root, node_dir = _audit_tree(tmp_path, {".gitkeep": b"", "d.arff": b"abc"})
    check = E.b4f_audit_cache_stager(root)(node_dir)
    check()
    (node_dir / "data_cache" / "d.arff").write_bytes(b"abd")
    with pytest.raises(G6.AuditStop, match="changed during the fit"):
        check()


@pytest.mark.parametrize("damage", ["missing", "differs", "extra", "link"])
def test_stager_refuses_a_copy_that_is_not_the_verified_cache(tmp_path, damage):
    root, node_dir = _audit_tree(tmp_path, {"d.arff": b"abc"})
    target = node_dir / "data_cache"
    if damage == "missing":
        (target / "d.arff").unlink()
        target.rmdir()
    elif damage == "differs":
        (target / "d.arff").write_bytes(b"xyz")
    elif damage == "extra":
        (target / "e.arff").write_bytes(b"e")
    else:
        (target / "d.arff").unlink()
        os.symlink(root / "nodes" / TASK / "data_cache" / "d.arff", target / "d.arff")
    with pytest.raises(G6.AuditStop):
        E.b4f_audit_cache_stager(root)(node_dir)


def test_stager_refuses_an_empty_harness_cache_and_ignores_other_tasks(tmp_path):
    root, node_dir = _audit_tree(tmp_path, {})
    with pytest.raises(G6.AuditStop, match="empty"):
        E.b4f_audit_cache_stager(root)(node_dir)
    other = tmp_path / "work" / "digits_mlp"
    other.mkdir()
    assert E.b4f_audit_cache_stager(root)(other) is None


def test_production_audit_runner_always_uses_the_stager(tmp_path, monkeypatch):
    seen = {}

    def fake_harness_runner(scratch, *, prepare_cache=None, expected_worker=None):
        seen["prepare_cache"] = prepare_cache
        return lambda node, files, seeds: []

    monkeypatch.setattr(E, "_PRODUCTION_AUDIT_RUNNERS", {})
    monkeypatch.setattr(E.G6, "harness_runner", fake_harness_runner)
    monkeypatch.setenv("B4F_AUDIT_PYTHON", sys.executable)
    monkeypatch.setenv("B4F_AUDIT_HARNESS_ROOT", str(tmp_path))
    monkeypatch.setenv("B4F_AUDIT_REQUIRED_MODULES", "json")
    monkeypatch.setenv("B4F_AUDIT_SCRATCH_ROOT", str(tmp_path))
    monkeypatch.delenv("B4F_AUDIT_DATA_CACHE_ROOT", raising=False)
    assert E.production_audit_runner(TASK, {}, [1]) == []
    stage = seen["prepare_cache"]
    assert callable(stage) and stage.__qualname__ == "b4f_audit_cache_stager.<locals>.stage"


def test_audit_environment_probe_refuses_a_separate_cache_root(tmp_path, monkeypatch):
    monkeypatch.setenv("B4F_AUDIT_PYTHON", sys.executable)
    monkeypatch.setenv("B4F_AUDIT_HARNESS_ROOT", str(tmp_path))
    monkeypatch.setenv("B4F_AUDIT_REQUIRED_MODULES", "json")
    monkeypatch.setenv("B4F_AUDIT_DATA_CACHE_ROOT", str(tmp_path))
    with pytest.raises(G.B4FEnvironmentRefusal, match="B4F_AUDIT_DATA_CACHE_ROOT"):
        E.production_audit_environment_probe()
    monkeypatch.delenv("B4F_AUDIT_DATA_CACHE_ROOT")
    assert E.production_audit_environment_probe()["data_cache"] == "harness_tree_declared_files"


def test_audit_harness_check_refuses_an_undeclared_openml_task(tmp_path, monkeypatch):
    called = []
    monkeypatch.setattr(E, "verify_harness_tree", lambda *a, **k: called.append(1) or {})
    monkeypatch.delenv("B4F_AUDIT_HARNESS_ROOT", raising=False)
    cfg = {"harness_root": str(tmp_path)}
    with pytest.raises(E.B4FHarnessRefusal, match="no declared data-cache file"):
        E._check_audit_harness(cfg, None, TASK)
    assert called == []
    four = {r: "0" * 64 for r in FOUR}
    with pytest.raises(E.B4FHarnessRefusal, match="harness_data_cache_map_sha256"):  # C7: digest unbound
        E._check_audit_harness(dict(cfg, harness_data_cache_sha256=four), None, TASK)
    assert called == []
    rec = E._check_audit_harness(dict(cfg, harness_data_cache_sha256=four,
                                      harness_data_cache_map_sha256=E.data_cache_map_sha256(four)), None, TASK)
    assert rec["task_data_cache_files"] == 4 and called == [1]
