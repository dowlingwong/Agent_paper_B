"""§4F campaign and audit executors (compute/20261219-75 addendum 34, tier 2).

The §4F unit runner injects two callables.  This module implements both while
reusing, not replacing, the released machinery:

* search campaigns use the released D.3 ``run_chunk`` / ``run_real_campaign``
  path (``r1.c3.d3.campaign_chunk.run_chunk``) and the §4A helpers
  ``a4_campaign_runner._SearchLimitWorker``, ``_BudgetedWorker``,
  ``_BudgetedManager`` and ``BudgetGuard`` plus the §4A controller wrappers
  ``a4_live_binding.make_f_arm`` / ``make_x_arm`` / ``make_ladder_arm``;
* policy routing is read from ``b4f_contracts.policy_routing_table`` (K/P are
  the Kev sidecar with the locked utility/RPS refits, L is the fitted LADDER
  rule, X is the history-only model);
* the four arms use identical proposer settings, legality, 20-run/80-call caps
  and fresh per-arm state, enforced through ``B4FCampaignLimits`` and the
  guarded consumer boundary;
* K/P require the terminal one-time refit receipt from ``B4FRefitGuard`` and
  audit execution is single-use behind the runner's ``B4FAuditGuard``
  consumption record; the audit code path is the released D.3
  ``audit_config`` / ``load_snapshot`` / ``Cache`` path used by §4A and this
  executor writes ``paperb_b4f_audits/v1`` for ``b4f_analysis.validate_audits``;
* no launch, GPU, lease, model call, data read or protected read happens on
  import or in the synthetic fixture tests.

Search semantics are inherited from §4A: the terminal status/retry mapping
follows ``a4_campaign_runner.py:1813-1918`` and the released D.3 campaign loop
handles cap accounting, failed-invalid trials, incumbent adoption and the
sealed final snapshot unchanged (see the addendum-34 extract for the verbatim
quotes).
"""
from __future__ import annotations

import functools
import hashlib
import importlib
import json
import math
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from r1.c3 import a4_campaign_runner as R4
from r1.c3 import a4_live_binding as LB
from r1.c3 import b4f_runner as BR
from r1.c3 import b4f_contracts as C
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_proposals as P
from r1.c3 import b4f_roster as R
from r1.c3 import d3c_audit_isolation as AI
from r1.c3.d3 import adapter as A
from r1.c3.d3 import audit as G6
from r1.c3.d3.campaign_chunk import ChunkSpec, run_chunk
from r1.c3.d3.snapshots import SnapshotRecorder
from r1.c3.d3_sidecar import D3SidecarPrior, SidecarLost, SidecarPinMismatch

B4F_STAGE = "4f"
AUDITS_SCHEMA = "paperb_b4f_audits/v1"
EXECUTOR_SCHEMA = "paperb_b4f_executor_config/v1"
TERMINAL_SCHEMA = "paperb_b4f_arm_terminal/v1"
SEARCH_TERMINAL_SCHEMA = R4.TERMINAL_SCHEMA
DEFAULT_TRIAL_CAPS = {"W": 20, "llm_cap": 80}
# Released D.3 snapshot vocabulary for a legitimate campaign cap stop.
CAP_STOP_ENDED_ON = frozenset({"worker_runs", "llm_call_cap"})
# Known primary metrics, used only when a direct unit call omits metric_name;
# arm_executor always passes the task's registered metric_name.
_KNOWN_PRIMARY_METRICS = ("val_score", "val_auc")
_ENVIRONMENT_REFUSAL = G.B4FEnvironmentRefusal


class B4FExecutorError(RuntimeError):
    """A §4F executor input or launch binding was refused."""


class B4FHarnessRefusal(B4FExecutorError):
    """The harness this process actually imported is not the pinned, clean §4F harness."""


# compute/20261219-75 addendum 75 (B3 revision, candidate for stage record 8h r3):
# the §4F launch path checks the harness root it actually imported.  One root
# supplies run_real_campaign, the manager and the client; it must be a clean git
# checkout of the D.3 manifest pin (adapter.HARNESS_PIN, R1-D3-VERIFY-SEED) and
# the three files the B3 overlays bind must have these exact bytes.
B4F_HARNESS_COMMIT = "9bb416805175149eb87b71f28d77530572aa4bce"
B4F_HARNESS_FILES = {
    "autoresearch.llm.langchain_client": (
        "src/autoresearch/llm/langchain_client.py",
        "307352c9a0efff16d23b03f8aad54e410381fff2d1e1dc442517e2c96855b618"),
    "autoresearch.manager.langgraph_manager": (
        "src/autoresearch/manager/langgraph_manager.py",
        "a71b7a52f7e47ebedc58f96bc7b5497d9e77be851f801a9d2564776aa8718297"),
    "autoresearch.control_plane.campaign": (
        "src/autoresearch/control_plane/campaign.py",
        "c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc"),
}


# Addendum 78 R4/N4: the tree id of the pin.  Content is verified against this tree
# (blob ids from the object database, never the index), and the arm terminal
# records it with the verified-file count.
B4F_HARNESS_TREE = "c520138e36ae46d6fb27715ff3a37748d5324ad8"
# Bytecode rule (8h r3 states it): no bytecode prefix, no bytecode writes, and no
# __pycache__ or .pyc anywhere in the harness root (the disk walk refuses them as
# foreign paths).  A stale .pyc therefore cannot be imported in place of verified source.
B4F_BYTECODE_RULE = "refuse_pycache"


def _harness_git(root: Path, *args: str, text: bool = True) -> Any:
    """Run git in the harness root with every inherited GIT_* override removed.

    Replace objects and the fsmonitor are disabled so that neither can change
    what the object database or ``ls-files -v`` reports.
    """
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    try:
        out = subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false",
                              "-C", str(root), *args], capture_output=True,
                             text=text, check=True, env=env, timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        raise B4FHarnessRefusal(f"harness root {root} is not a readable git checkout: {exc}") from exc
    return out.stdout


def _git_blob_id(data: bytes) -> str:
    """The git (SHA-1) blob id of raw bytes, as ``git hash-object --no-filters`` computes it."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _bytecode_rule_refusal() -> str | None:
    if getattr(sys, "pycache_prefix", None):
        return f"sys.pycache_prefix is set ({sys.pycache_prefix!r}); bytecode would be read from outside the root"
    if not sys.dont_write_bytecode:
        return "bytecode writing is enabled; the launch must run with -B / PYTHONDONTWRITEBYTECODE=1"
    if os.environ.get("PYTHONDONTWRITEBYTECODE") != "1":
        # add. 80 C6: -B covers this process only; every child Python inherits the environment.
        return "PYTHONDONTWRITEBYTECODE=1 is not set in the environment (children would write bytecode)"
    if os.environ.get("PYTHONPYCACHEPREFIX"):
        return "PYTHONPYCACHEPREFIX is set in the environment; children would read bytecode from outside the root"
    return None


def _valid_data_cache_path(rel: str) -> bool:
    parts = rel.split("/")
    return (len(parts) >= 4 and parts[0] == "nodes" and parts[2] == "data_cache"
            and all(p not in ("", ".", "..") for p in parts) and "__pycache__" not in parts
            and ".git" not in parts and not rel.endswith((".pyc", ".pyo", ".py", ".pth")))


def declared_openml_cache_files(task: str, data_cache_sha256: Mapping[str, str] | None) -> int:
    """Addendum 80 R6: an ``openml_*`` task needs >= 1 declared cache file; no network fetch.

    The declared map (``harness_data_cache_sha256``) must name at least one file under
    ``nodes/<task>/data_cache/``; :func:`verify_harness_tree` then admits exactly those files,
    each by its own SHA-256. Returns the number of declared files for the task (0 if not OpenML).
    """
    task = str(task)
    prefix = f"nodes/{task}/data_cache/"
    rels = sorted(str(rel)[len(prefix):] for rel in dict(data_cache_sha256 or {})
                  if str(rel).startswith(prefix))
    n = len(rels)
    if task.startswith("openml_") and n == 0:
        raise B4FHarnessRefusal(
            f"OpenML task {task!r} has no declared data-cache file under {prefix} "
            "(executor_config.harness_data_cache_sha256); a network fetch is never allowed")
    if task.startswith("openml_"):
        # add. 82 C7: the complete sklearn cache, exactly the four paths fetch_openml reads
        # (description, features, qualities for one data id, plus one ARFF download).
        kinds: dict[str, list[str]] = {}
        for rel in rels:
            for kind, pattern in _OPENML_CACHE_PATHS.items():
                m = pattern.fullmatch(rel)
                if m:
                    kinds.setdefault(kind, []).append(m.group(1))
                    break
            else:
                kinds.setdefault("other", []).append(rel)
        ids = {i for k in ("data", "features", "qualities") for i in kinds.get(k, [])}
        if (n != 4 or "other" in kinds or any(len(kinds.get(k, [])) != 1 for k in _OPENML_CACHE_PATHS)
                or len(ids) != 1):
            raise B4FHarnessRefusal(
                f"OpenML task {task!r}: incomplete data-cache map; exactly the four sklearn files "
                f"(data, features, qualities, download) are required, got {rels}")
    return n


_OPENML_CACHE_PATHS = {
    "data": re.compile(r"openml/openml\.org/api/v1/json/data/([0-9]+)\.gz"),
    "features": re.compile(r"openml/openml\.org/api/v1/json/data/features/([0-9]+)\.gz"),
    "qualities": re.compile(r"openml/openml\.org/api/v1/json/data/qualities/([0-9]+)\.gz"),
    "download": re.compile(r"openml/openml\.org/data/v1/download/([0-9]+)/[^/]+\.arff\.gz"),
}


def data_cache_map_sha256(data_cache_sha256: Mapping[str, str] | None) -> str:
    """Canonical digest of the declared map (sorted keys, compact JSON)."""
    return hashlib.sha256(json.dumps(dict(data_cache_sha256 or {}), sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def bound_data_cache_map(cfg: Mapping[str, Any]) -> dict[str, str]:
    """add. 82 C7: the declared map, only if its digest equals ``harness_data_cache_map_sha256``.

    A non-empty map without the bound digest, or a digest that differs, refuses.
    """
    mapping = dict(cfg.get("harness_data_cache_sha256") or {})
    want = cfg.get("harness_data_cache_map_sha256")
    if not mapping and want is None:
        return mapping
    got = data_cache_map_sha256(mapping)
    if want != got:
        raise B4FHarnessRefusal(
            f"executor_config.harness_data_cache_map_sha256 {want!r} is not the declared map's digest {got}")
    return mapping


def _cache_file_map(path: Path) -> dict[str, str]:
    """Per-file SHA-256 of a data-cache directory; links and special files refuse."""
    if path.is_symlink() or not path.is_dir():
        raise G6.AuditStop(f"audit data cache {path} missing or not a plain directory")
    out: dict[str, str] = {}
    for item in sorted(path.rglob("*")):
        if item.is_symlink():
            raise G6.AuditStop(f"audit data cache {path} contains a link: {item}")
        if item.is_dir():
            continue
        if not item.is_file():
            raise G6.AuditStop(f"audit data cache {path} contains a special file: {item}")
        out[item.relative_to(path).as_posix()] = hashlib.sha256(item.read_bytes()).hexdigest()
    return out


def b4f_audit_cache_stager(harness_root: str | Path) -> Callable[[Path], Callable[[], None] | None]:
    """Addendum 80 R6: the §4F ``prepare_cache`` for ``r1.c3.audit.run_config``.

    Supplying it replaces ``run_config``'s fallback to the L8 pilot cache path. For an OpenML node
    the copied ``data_cache`` must equal, file by file, the harness tree's
    ``nodes/<node>/data_cache`` (which :func:`verify_harness_tree` has just admitted only by the
    declared per-file digests); the returned checker re-verifies the copy after every seed.
    """
    root = Path(harness_root)

    def stage(node_dir: Path):
        node = Path(node_dir).name
        if not node.startswith("openml_"):
            return None
        source = _cache_file_map(root / "nodes" / node / "data_cache")
        if not source:
            raise G6.AuditStop(f"{node}: the harness data cache is empty")
        target = Path(node_dir) / "data_cache"
        if _cache_file_map(target) != source:
            raise G6.AuditStop(f"{node}: copied audit data cache differs from the verified harness cache")

        def check() -> None:
            if _cache_file_map(target) != source:
                raise G6.AuditStop(f"{node}: audit data cache changed during the fit")

        return check

    return stage


def verify_harness_tree(root: str | Path, *, expected_commit: str = B4F_HARNESS_COMMIT,
                        expected_tree: str | None = None,
                        data_cache_sha256: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Hardened clean check of a harness root against its pin (addendum 78 R4).

    Nothing here trusts the index or ``git status``:

    * the root is the top level of its checkout, HEAD is the pin, and the pin's
      tree id is the pinned tree (``B4F_HARNESS_TREE`` for the §4F pin);
    * ``git ls-files -v`` lists exactly the pin's paths, each with tag ``H``
      (assume-unchanged, skip-worktree and every other tag refuse);
    * every path of ``git ls-tree -r <pin>`` (the whole tree, ``nodes/`` included)
      is read from disk without following links, and its raw bytes must hash to
      the pin's blob id; the executable bit must match the mode; a gitlink must
      be an empty directory;
    * a disk walk refuses every file, link or directory that is not in the pin
      tree.  Only declared data-cache files (``nodes/<task>/data_cache/...``) are
      admitted, each by its own pinned SHA-256, and every declared file must exist;
    * bytecode rule ``refuse_pycache``: ``sys.pycache_prefix`` unset, bytecode
      writes disabled, and no ``__pycache__``/``.pyc`` (foreign paths) in the root.

    Every refusal reads "... is not clean: <reason>".  Returns
    ``{root, commit, tree, verified_files, data_cache_files, bytecode_rule}``.
    """
    root = Path(root).resolve()

    def refuse(reason: str) -> B4FHarnessRefusal:
        return B4FHarnessRefusal(f"harness checkout {root} is not clean: {reason}")

    reason = _bytecode_rule_refusal()
    if reason:
        raise refuse(reason)
    top = _harness_git(root, "rev-parse", "--show-toplevel").strip()
    if not top or Path(top).resolve() != root:
        raise B4FHarnessRefusal(f"harness root {root} is not the top level of its git checkout ({top!r})")
    head = _harness_git(root, "rev-parse", "--verify", "HEAD^{commit}").strip()
    if head != expected_commit:
        raise B4FHarnessRefusal(f"harness checkout HEAD {head!r} is not the pin {expected_commit}")
    tree = _harness_git(root, "rev-parse", "--verify", f"{expected_commit}^{{tree}}").strip()
    if expected_tree is None and expected_commit == B4F_HARNESS_COMMIT:
        expected_tree = B4F_HARNESS_TREE
    if expected_tree is not None and tree != expected_tree:
        raise refuse(f"pin tree {tree!r} is not the pinned tree {expected_tree}")
    entries: dict[str, tuple[str, str, str]] = {}
    for rec in _harness_git(root, "ls-tree", "-r", "-z", "--full-tree", expected_commit,
                            text=False).split(b"\0"):
        if not rec:
            continue
        meta, _, path_b = rec.partition(b"\t")
        mode, kind, oid = meta.decode("ascii").split(" ")
        entries[path_b.decode("utf-8", "surrogateescape")] = (mode, kind, oid)
    if not entries:
        raise refuse("the pin tree is empty")
    tags: dict[str, str] = {}
    for rec in _harness_git(root, "ls-files", "-v", "-z", "--full-name", text=False).split(b"\0"):
        if not rec:
            continue
        tag_b, _, path_b = rec.partition(b" ")
        tags[path_b.decode("utf-8", "surrogateescape")] = tag_b.decode("ascii", "replace")
    bad_tags = sorted(p for p, t in tags.items() if t != "H")
    if bad_tags:
        raise refuse(f"git ls-files -v tag {tags[bad_tags[0]]!r} on {bad_tags[0]!r} "
                     f"({len(bad_tags)} paths not tagged H)")
    if set(tags) != set(entries):
        extra = sorted(set(tags) - set(entries))
        missing = sorted(set(entries) - set(tags))
        raise refuse(f"index paths differ from the pin tree (extra {extra[:3]}, missing {missing[:3]})")
    cache = {}
    for rel, want in dict(data_cache_sha256 or {}).items():
        rel = str(rel)
        if not _valid_data_cache_path(rel) or rel in entries:
            raise refuse(f"declared data-cache path {rel!r} is not a nodes/<task>/data_cache file")
        if not isinstance(want, str) or len(want) != 64:
            raise refuse(f"declared data-cache path {rel!r} has no SHA-256")
        cache[rel] = want
    allowed_dirs = {""}
    for rel in list(entries) + list(cache):
        parts = rel.split("/")
        for i in range(1, len(parts)):
            allowed_dirs.add("/".join(parts[:i]))
    verified = 0
    for rel, (mode, kind, oid) in sorted(entries.items()):
        path = root / rel
        try:
            st = os.lstat(path)
        except OSError:
            raise refuse(f"pin path {rel!r} is missing on disk") from None
        if kind == "commit":
            if not stat.S_ISDIR(st.st_mode) or any(os.scandir(path)):
                raise refuse(f"gitlink {rel!r} is not an empty directory")
            verified += 1
            continue
        if kind != "blob":
            raise refuse(f"pin path {rel!r} has unsupported type {kind!r}")
        if mode == "120000":
            if not stat.S_ISLNK(st.st_mode):
                raise refuse(f"pin symlink {rel!r} is not a symlink on disk")
            data = os.fsencode(os.readlink(path))
        else:
            if not stat.S_ISREG(st.st_mode):
                raise refuse(f"pin file {rel!r} is not a regular file on disk")
            if bool(st.st_mode & 0o100) != (mode == "100755"):
                raise refuse(f"pin file {rel!r} executable bit differs from mode {mode}")
            data = path.read_bytes()
        if _git_blob_id(data) != oid:
            raise refuse(f"pin file {rel!r} content differs from blob {oid}")
        verified += 1
    gitlinks = {rel for rel, (_m, kind, _o) in entries.items() if kind == "commit"}
    seen_cache: set[str] = set()
    stack = [""]
    while stack:
        rel_dir = stack.pop()
        with os.scandir(root / rel_dir if rel_dir else root) as it:
            for de in it:
                rel = f"{rel_dir}/{de.name}" if rel_dir else de.name
                if rel == ".git":
                    continue
                if rel in gitlinks:
                    continue
                if de.is_dir(follow_symlinks=False):
                    if rel not in allowed_dirs:
                        raise refuse(f"foreign directory {rel!r} is not in the pin tree")
                    stack.append(rel)
                    continue
                if rel in entries:
                    continue
                if rel in cache and de.is_file(follow_symlinks=False):
                    got = hashlib.sha256(Path(de.path).read_bytes()).hexdigest()
                    if got != cache[rel]:
                        raise refuse(f"data-cache file {rel!r} sha256 {got} is not the pinned {cache[rel]}")
                    seen_cache.add(rel)
                    continue
                raise refuse(f"foreign path {rel!r} is not in the pin tree")
    if seen_cache != set(cache):
        raise refuse(f"declared data-cache files missing: {sorted(set(cache) - seen_cache)[:3]}")
    return {"root": str(root), "commit": head, "tree": tree, "verified_files": verified,
            "data_cache_files": len(cache), "bytecode_rule": B4F_BYTECODE_RULE}


def check_imported_harness(d3_manifest: Any, *, harness_root: str | Path | None,
                           expected_commit: str = B4F_HARNESS_COMMIT,
                           expected_files: Mapping[str, tuple[str, str]] | None = None,
                           imported_root: str | Path | None = None,
                           expected_tree: str | None = None,
                           data_cache_sha256: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Refuse unless the actually imported harness is the pinned, clean §4F harness.

    Checks, in order: ``AR_HARNESS_ROOT`` is set and resolves to the root the
    adapter imported (``adapter.HARNESS``); the executor config ``harness_root``
    resolves to the same root; the D.3 manifest ``harness_commit`` is the pin;
    each bound module is loaded from that root and has the pinned SHA-256; then
    :func:`verify_harness_tree` (addendum 78 R4: top level, HEAD, pin tree, H
    tags only, every pin blob by content, foreign-path disk walk with pinned
    data-cache digests, bytecode rule); finally ``git status`` must also be empty.
    Returns the observed record for the arm terminal, including the pin's tree
    id and the verified-file count (N4).
    """
    files = dict(B4F_HARNESS_FILES if expected_files is None else expected_files)
    root = Path(A.HARNESS if imported_root is None else imported_root).resolve()
    env_root = os.environ.get("AR_HARNESS_ROOT")
    if not env_root:
        raise B4FHarnessRefusal("AR_HARNESS_ROOT is not set; the imported harness root is unbound")
    if Path(env_root).resolve() != root:
        raise B4FHarnessRefusal(
            f"AR_HARNESS_ROOT {Path(env_root).resolve()} is not the imported harness root {root}")
    if harness_root is None or Path(harness_root).resolve() != root:
        raise B4FHarnessRefusal(
            f"executor_config.harness_root {harness_root!r} is not the imported harness root {root}")
    manifest_commit = str(getattr(d3_manifest, "harness_commit", "") or "")
    if manifest_commit != expected_commit:
        raise B4FHarnessRefusal(
            f"D.3 manifest harness_commit {manifest_commit!r} is not the pin {expected_commit}")
    digests: dict[str, str] = {}
    for module_name, (rel, want) in sorted(files.items()):
        try:
            module = importlib.import_module(module_name)
        except Exception as exc:  # noqa: BLE001 - any import failure is a refusal
            raise B4FHarnessRefusal(f"harness module {module_name} cannot be imported: {exc}") from exc
        loaded = Path(getattr(module, "__file__", "") or "").resolve()
        if loaded != (root / rel).resolve():
            raise B4FHarnessRefusal(
                f"harness module {module_name} was loaded from {loaded}, not {root / rel}")
        got = hashlib.sha256(loaded.read_bytes()).hexdigest()
        if got != want:
            raise B4FHarnessRefusal(f"harness file {rel} sha256 {got} is not the pinned {want}")
        digests[rel] = got
    tree = verify_harness_tree(root, expected_commit=expected_commit, expected_tree=expected_tree,
                               data_cache_sha256=data_cache_sha256)
    status = _harness_git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all",
                          "--ignore-submodules=none", text=False)
    # Addendum 80 R6: a declared data-cache file is untracked where the pin carries no ignore rule
    # for it (breast_w, credit_approval, ionosphere, wdbc); verify_harness_tree has just verified
    # each such file by its own SHA-256, so exactly those "??" entries are admitted, nothing else.
    declared = {str(rel) for rel in dict(data_cache_sha256 or {})}
    for rec in status.split(b"\0"):
        if not rec:
            continue
        entry = rec.decode("utf-8", "surrogateescape")
        if entry.startswith("?? ") and entry[3:] in declared:
            continue
        raise B4FHarnessRefusal(f"harness checkout {root} is not clean (first entry: {entry!r})")
    return {"root": str(root), "commit": tree["commit"], "dirty": False,
            "tree": tree["tree"], "verified_files": tree["verified_files"],
            "data_cache_files": tree["data_cache_files"], "bytecode_rule": tree["bytecode_rule"],
            "manifest_harness_commit": manifest_commit, "file_sha256": digests}


class _B4FLimitedPrior:
    """Charge each sidecar forecast to the campaign's B4FCampaignLimits cap."""

    def __init__(self, inner: Any, limits: Any):
        self._inner = inner
        self._limits = limits

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)

    def forecast(self, *args: Any, **kwargs: Any) -> Any:
        self._limits.sidecar_forecast()
        return self._inner.forecast(*args, **kwargs)


class _B4FLimitedManager:
    """Charge every proposer call to the campaign's 80-call cap."""

    def __init__(self, inner: Any, limits: Any):
        self._inner = inner
        self._limits = limits
        call = inner.propose_next_trial

        @functools.wraps(call)
        def propose_next_trial(*args: Any, **kwargs: Any) -> Any:
            self._limits.manager_call()
            return call(*args, **kwargs)

        self.propose_next_trial = propose_next_trial

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)


def _checked_worker_result(result, metric):
    from dataclasses import replace
    values = result.parsed_metrics
    if not result.success or (isinstance(values, Mapping) and _finite_metric(values.get(metric))):
        return result
    return replace(result, success=False, parsed_metrics={},
                   failure_message="missing or non-finite executed primary metric",
                   extra={**(result.extra or {}), "failure_category": "metric_missing"})


class _B4FLimitedWorker:
    """Charge every worker run (including verification) to the 20-run cap.

    It wraps ``R4._SearchLimitWorker`` from outside (addendum 68 item 2): the charge and the
    invocation record happen in the parent before the fork, on the campaign's shared
    ``B4FCampaignLimits``. Inside the forked child they reached only a pickled copy.
    """

    def __init__(self, inner: Any, limits: Any, metric: str):
        self._metric = metric
        self._inner = inner
        self._limits = limits
        self.mode = getattr(inner, "mode", "unknown_worker")
        # Independent meter (addendum 68 item 2): one entry per real worker invocation.
        self.invocations: list[dict[str, Any]] = []
        if hasattr(inner, "run_trial_at_seed"):
            def run_trial_at_seed(*args: Any, **kwargs: Any) -> Any:
                self._limits.worker_run()
                self.invocations.append({"kind": "verify", "budget_index": None})
                return _checked_worker_result(self._inner.run_trial_at_seed(*args, **kwargs), self._metric)
            self.run_trial_at_seed = run_trial_at_seed

    def __getattr__(self, name: str) -> Any:
        if name in ("_inner", "invocations") or name.startswith("__"):
            raise AttributeError(name)
        return getattr(self._inner, name)

    def run_trial(self, *args: Any, **kwargs: Any) -> Any:
        self._limits.worker_run()
        index = args[2] if len(args) > 2 else kwargs.get("budget_index")
        self.invocations.append({"kind": "search",
                                 "budget_index": int(index) if type(index) is int else None})
        return _checked_worker_result(self._inner.run_trial(*args, **kwargs), self._metric)


class _NoShadowPrior:
    """Placeholder required by LiveA4Arm's constructor; shadow calls are disabled."""

    version = "none"
    digest = "none"
    llm_calls_per_forecast = 0

    def forecast(self, *_args: Any, **_kwargs: Any):  # pragma: no cover - never called
        raise B4FExecutorError("shadow prior is disabled in §4F arms")


def _resolve_callable(spec: Any, *, what: str) -> Callable[..., Any] | None:
    """Return a hook captured at binding; a string is never re-imported here."""
    if spec is None:
        return None
    if callable(spec):
        return spec
    if not isinstance(spec, str) or spec.count(":") != 1:
        raise B4FExecutorError(f"{what} must be a callable or 'module:callable'")
    target = BR.lookup_bound_callable(spec)
    if target is None:
        raise B4FExecutorError(
            f"{what} is an unbound string declaration reaching the executor; "
            f"hooks must be bound before execution (refused): {spec}")
    return target


def _bound_launch(executor_config: Any, *, attempt_root: Any = None) -> BR.BoundLaunch:
    """Return the immutable bound launch; direct unit calls bind once here."""
    if isinstance(executor_config, BR.BoundLaunch):
        return executor_config
    if executor_config is None:
        raise B4FExecutorError(
            "b4f executor requires a BoundLaunch executor_config")
    try:
        return BR.bind_executor_config(
            executor_config, strict=False, require_manifest=False,
            require_probe=False)
    except BR.B4FRunnerError as exc:
        raise B4FExecutorError(str(exc)) from exc


def _load_json_mapping(path: str | Path, what: str) -> dict[str, Any]:
    p = Path(path)
    if not p.is_file() or p.is_symlink():
        raise B4FExecutorError(f"{what} is not a regular file: {p}")
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise B4FExecutorError(f"{what} is unreadable: {type(exc).__name__}") from exc
    if not isinstance(doc, Mapping):
        raise B4FExecutorError(f"{what} must be a JSON object")
    return dict(doc)





def _sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _sha256_json(obj: Any) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def _atomic_json(path: Path, data: Mapping[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp-{os.getpid()}")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n",
                   encoding="utf-8")
    tmp.replace(path)


def _finite_metric(value: Any) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(float(value)))


def _require_roster_row(cfg: Mapping[str, Any], unit_id: str) -> dict[str, Any]:
    row = cfg.get("roster_row")
    if not isinstance(row, Mapping):
        raise B4FExecutorError("executor_config.roster_row is required")
    if str(row.get("campaign_id")) != str(unit_id):
        raise B4FExecutorError("roster_row.campaign_id differs from the runner unit_id")
    order = row.get("arm_order")
    if not isinstance(order, list) or sorted(order) != sorted(R.ARMS):
        raise B4FExecutorError("roster_row.arm_order must be a permutation of K/P/L/X")
    seeds = row.get("audit_seeds")
    if (not isinstance(seeds, list) or len(seeds) != R.AUDIT_K
            or any(type(s) is not int or s <= 0 for s in seeds)
            or len(set(seeds)) != R.AUDIT_K):
        raise B4FExecutorError("roster_row.audit_seeds must be ten distinct positive integers")
    return dict(row)


def _load_d3_manifest(cfg: Mapping[str, Any], harness_root: Path):
    raw = cfg.get("d3_manifest")
    if isinstance(raw, (str, Path)):
        path = Path(raw)
        raw = _load_json_mapping(path, "d3_manifest")
    if not isinstance(raw, Mapping):
        raise B4FExecutorError("executor_config.d3_manifest is required (released d3 manifest)")
    base_dir = cfg.get("base_dir")
    d3 = A.load_manifest(dict(raw), repo_root=Path(base_dir) if base_dir else None)
    if int(d3.raw.get("W", -1)) != DEFAULT_TRIAL_CAPS["W"] or \
            int(d3.raw.get("llm_cap", -1)) != DEFAULT_TRIAL_CAPS["llm_cap"]:
        raise B4FExecutorError("§4F campaigns fix W=20 and llm_cap=80")
    return d3


def _validate_proposer_reset(cfg: Mapping[str, Any], roster_row: Mapping[str, Any]) -> None:
    manifest = cfg.get("proposer_manifest")
    if manifest is None:
        return
    C.validate_proposer_and_state_reset(manifest, roster_row)


def _routing(cfg: Mapping[str, Any], refit_guard: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    arm_pins = cfg.get("arm_pins")
    if not isinstance(arm_pins, Mapping):
        raise B4FExecutorError("executor_config.arm_pins is required")
    refit_models = cfg.get("refit_models")
    routing = C.policy_routing_table(arm_pins, refit_models=refit_models)
    routes = routing.get("routing")
    if not isinstance(routes, Mapping) or set(routes) != set(R.ARMS):
        raise B4FExecutorError("policy routing table must contain exactly K/P/L/X")
    if refit_guard is not None:
        for arm in ("K", "P"):
            receipt = refit_guard.terminal_receipt(arm)
            expected = routes[arm].get("deployed_model", {}).get("sha256")
            if not isinstance(receipt, Mapping) or receipt.get("terminal") is not True:
                raise B4FExecutorError(
                    f"refit {arm} has no terminal receipt; campaign launch refused")
            if receipt.get("status") != "complete":
                raise B4FExecutorError(f"refit {arm} status is not complete; campaign launch refused")
            if receipt.get("weights_sha256") != expected:
                raise B4FExecutorError(
                    f"refit {arm} deployed weight digest differs from the routing table")
    return routing, routes


def _build_arm_object(arm: str, route: Mapping[str, Any], cfg: Mapping[str, Any], *,
                      bound: BR.BoundLaunch,
                      ctx: Any, tokenizers: Mapping[str, Any] | None,
                      fallback: Any, ledger_path: Path, start_id: str, task: str,
                      progress: Callable[..., Any], limits: Any) -> Any:
    channel = route.get("channel")
    if arm in ("K", "P"):
        if channel != "kev_sidecar":
            raise B4FExecutorError(f"arm {arm} routing channel must be kev_sidecar")
        sidecar = cfg.get("sidecar")
        if not isinstance(sidecar, Mapping):
            raise B4FExecutorError("executor_config.sidecar is required for K/P")
        urls = sidecar.get("urls") if isinstance(sidecar.get("urls"), Mapping) else {}
        url = urls.get(arm, sidecar.get("url"))
        if not url:
            raise B4FExecutorError("executor_config.sidecar.url (or urls.per-arm) is required for K/P")
        model = route.get("deployed_model")
        if not isinstance(model, Mapping) or not isinstance(model.get("sha256"), str):
            raise B4FExecutorError(f"arm {arm} routing lacks a deployed_model digest")
        prior = D3SidecarPrior(
            str(url), fallback, name="A5",
            expected_digest=str(model["sha256"]),
            poll_s=float(cfg.get("sidecar_poll_s", 0.02)), on_progress=progress)
        limited_prior = _B4FLimitedPrior(prior, limits)
        arm_obj = LB.make_f_arm(
            ctx, tokenizers, limited_prior, shadow_x=lambda *_a, **_k: None,
            ledger_path=ledger_path, start_id=start_id, fallback=fallback,
            on_progress=progress,
            model_pin={"arm": arm, "model_sha256": str(model["sha256"]),
                       "learning_rate": route.get("learning_rate"),
                       "selector": route.get("selector")},
            calibration_pin={"temperature_applied": False, "bin0": "as_served"},
            verify_runs=A.VERIFY_RUNS, split_policy=A.VERIFY_SPLIT_POLICY)
        arm_obj.arm = arm
        arm_obj.shadow_x = None
        return arm_obj
    if arm == "X":
        if channel != "history_only_model":
            raise B4FExecutorError("arm X routing channel must be history_only_model")
        model = route.get("deployed_model")
        if not isinstance(model, Mapping) or not isinstance(model.get("sha256"), str):
            raise B4FExecutorError("arm X routing lacks a deployed_model digest")
        supply = bound.executor_hook("x_supply")
        if supply is None and cfg.get("x_supply") is not None:
            raise B4FExecutorError(
                "executor_config.x_supply string reached the executor unbound (refused)")
        kwargs: dict[str, Any] = {
            "ledger_path": ledger_path, "start_id": start_id,
            "shadow_prior": _NoShadowPrior(), "fallback": fallback,
            "model_pin": {"arm": "X", "model_sha256": str(model["sha256"])},
            "calibration_pin": {"temperature": None, "scaling": "none"},
            "on_progress": progress, "verify_runs": A.VERIFY_RUNS,
            "split_policy": A.VERIFY_SPLIT_POLICY,
        }
        if supply is not None:
            arm_obj = LB.make_x_arm(ctx, tokenizers, supply, **kwargs)
        else:
            path = str(model.get("path") or "")
            if not path:
                raise B4FExecutorError("arm X requires x_supply or a pinned model path")
            base_dir = cfg.get("base_dir")
            resolved = Path(path)
            if not resolved.is_absolute() and base_dir:
                resolved = Path(base_dir) / resolved
            arm_obj = LB.make_x_arm(
                ctx, tokenizers, None, x_model_path=resolved,
                x_model_sha256=str(model["sha256"]), **kwargs)
        # §4F X is history-only; no shadow sidecar call is part of the contract.
        arm_obj.shadow_wrapper = None
        return arm_obj
    if arm == "L":
        if channel != "local_ladder_rule":
            raise B4FExecutorError("arm L routing channel must be local_ladder_rule")
        constants = route.get("deployed_constants")
        if not isinstance(constants, Mapping) or not constants.get("path"):
            raise B4FExecutorError("arm L routing lacks deployed_constants")
        c_path = Path(str(constants["path"]))
        if not c_path.is_absolute() and cfg.get("base_dir"):
            c_path = Path(cfg["base_dir"]) / c_path
        scales = R.load_task_scales(c_path, expected_sha256=str(constants.get("sha256")))
        g2 = {task: {"c": float(scales["ladder_c"][task])}}
        return LB.make_ladder_arm(
            ctx, ledger_path=ledger_path, start_id=start_id, task=task,
            g2_constants=g2,
            model_pin={"arm": "L", "constants_sha256": scales["constants_sha256"],
                       "c": float(scales["ladder_c"][task])},
            calibration_pin={"temperature": None})
    raise B4FExecutorError(f"unknown §4F arm {arm!r}")


def _make_factory(*, cfg: Mapping[str, Any], bound: BR.BoundLaunch,
                  d3_manifest: Any, constants: Any,
                  arm: str, task: str, harness: Path, consumers: Any,
                  limits: Any, guard: Any, routing: Mapping[str, Any],
                  capture: list, runtime_state: dict, manager_factory: Any,
                  worker_factory: Any, tokenizers: Mapping[str, Any] | None) -> Callable[..., Any]:
    def build_manager(manifest: Any, seed: int, repetition: int) -> Any:
        # add. 76 R3: the production path (no injected factory) must leave option-(b) call
        # records; an injected manager marks a rehearsal and is named in the terminal.
        runtime_state["option_b_required"] = manager_factory is None
        if manager_factory is not None:
            return manager_factory(manifest, seed, repetition)
        # Owner decision 19 Dec 23:32 option (b): 1,024 per study proposal (addendum 68 item 1).
        return P.option_b_manager(manifest, seed, repetition)

    def build_worker(node_dir: Path, seed: int) -> Any:
        if worker_factory is not None:
            inner = worker_factory(node_dir, seed)
        else:
            from autoresearch.worker.local_worker import LocalWorker
            try:
                inner = LocalWorker(node_root=node_dir, artifact_dir=node_dir.parent / "art",
                                    timeout_seconds=R4.SEARCH_RUN_LIMIT_S,
                                    train_seed=int(seed), split_seed=int(seed))
            except TypeError:
                inner = LocalWorker(node_root=node_dir, artifact_dir=node_dir.parent / "art",
                                    train_seed=int(seed), split_seed=int(seed))
        wrapped = R4._SearchLimitWorker(inner, train_seed=int(seed), split_seed=int(seed))
        limited = _B4FLimitedWorker(wrapped, limits, _task_metric_name(task, harness))
        runtime_state["limited_worker"] = limited
        return R4._BudgetedWorker(limited, guard) if guard.enabled else limited

    def get_tokenizers() -> Mapping[str, Any]:
        if tokenizers is not None:
            return dict(tokenizers)
        from r1.c3.train.serialize import pool_tokenizers
        return pool_tokenizers(local_files_only=True)

    def factory(spec: Any, seed: int, campaign_dir: Path, recorder: SnapshotRecorder):
        arm_name, node = str(spec.arm), str(spec.node)
        if arm_name != arm:
            raise A.AdapterStop(f"chunk arm {arm_name!r} differs from executor arm {arm!r}")
        if node != task:
            raise A.AdapterStop(f"node {node!r} differs from roster task {task!r}")
        if str(spec.stage) != B4F_STAGE:
            raise A.AdapterStop(f"chunk stage {spec.stage!r} is not the §4F stage {B4F_STAGE!r}")
        spec_node = A.load_registered_node(node, repo_root=harness)
        R4._require_openml_cache(node, harness=harness,
                                 data_cache_root=d3_manifest.data_cache_root,
                                 spec_node=spec_node)
        node_dir = Path(campaign_dir) / "node"
        consumers.search_write(f"b4f:{arm}:{consumers.admission_unit_id}", node_dir)
        node_dir = A.prepare_node_dir(node, node_dir, spec=spec_node, harness=harness,
                                      data_cache_root=d3_manifest.data_cache_root)
        ctx = A.node_context(node, node_dir, spec_node, constants)
        instance_id = spec.instance_id(seed)
        event_store = A._event_store(Path(campaign_dir) / "events.jsonl")
        campaign_id = instance_id

        def progress(record):
            from autoresearch.control_plane.events import emit
            emit(event_store, campaign_id=campaign_id,
                 trial_id=f"{campaign_id}-trial-{record['budget_index']:03d}",
                 event_type="sidecar_waiting", payload=record)

        if arm in ("K", "P"):
            from r1.c3.d3_verify_namespaces import check_verify_namespaces
            check_verify_namespaces(A.VERIFY_SEED_BASE)
        tokenizers_map = get_tokenizers() if arm in ("K", "P", "X") else None
        fallback = A.build_prior("A1", node, constants) if arm in ("K", "P", "X") else None
        ledger_path = Path(campaign_dir) / "a4_ledger.jsonl"
        shadow_path = Path(campaign_dir) / "shadow.jsonl"
        consumers.history_write(f"b4f:{arm}:{consumers.admission_unit_id}", ledger_path)
        consumers.search_write(f"b4f:{arm}:{consumers.admission_unit_id}", shadow_path)
        shadow_path.parent.mkdir(parents=True, exist_ok=True)
        shadow_path.touch(exist_ok=True)
        route = routing[arm]
        arm_obj = _build_arm_object(
            arm, route, cfg, bound=bound, ctx=ctx, tokenizers=tokenizers_map,
            fallback=fallback,
            ledger_path=ledger_path, start_id=instance_id, task=node,
            progress=progress, limits=limits)
        sidecar_label = {"K": "A5", "P": "A5", "X": "A5", "L": "LADDER"}[arm]
        worker_obj = build_worker(node_dir, seed)
        kwargs = A.campaign_kwargs(sidecar_label, arm_obj, verify_runs=A.VERIFY_RUNS,
                                   verify_seed_base=A.VERIFY_SEED_BASE)

        def record_sends(status, payload):
            from autoresearch.control_plane.events import emit
            emit(event_store, campaign_id=campaign_id,
                 trial_id=f"{campaign_id}-trial-{int(status.budget_index):03d}",
                 event_type="llm_call_failed", payload=payload)

        manager = build_manager(d3_manifest, seed, spec.repetition)
        runtime_state["proposal_manager"] = manager
        if guard.enabled:
            manager = R4._BudgetedManager(manager, guard, record_sends=record_sends)
            runtime_state["budgeted_manager"] = manager
        manager = _B4FLimitedManager(manager, limits)
        kwargs.update({
            "node_spec": spec_node,
            "campaign_id": campaign_id,
            "manager_mode": "langgraph_manager",
            "memory_mode": A.MEMORY_MODE,
            "records_path": Path(campaign_dir) / "ledger.jsonl",
            "worker": worker_obj,
            "proposal_backend": manager,
            "event_store": event_store,
        })
        capture.append(arm_obj)
        runtime_state.update({
            "recorder": recorder, "worker": worker_obj, "node_spec": spec_node,
            "campaign_dir": Path(campaign_dir), "arm": arm,
            "routing": dict(route),
        })

        def ended_on(rec):
            if getattr(rec, "controller_stopped", False):
                return "stop"
            return A._ended_on(rec, sidecar_label)

        return A.wrap(kwargs, recorder), ended_on

    return factory


def _task_metric_name(task: str, harness: Path) -> str:
    """Return the task's registered primary metric name (never a hardcoded guess)."""
    spec_node = A.load_registered_node(task, repo_root=harness)
    metric_name = getattr(spec_node, "metric_name", None)
    if not isinstance(metric_name, str) or not metric_name:
        raise B4FExecutorError(f"task {task!r} has no registered primary metric_name")
    return metric_name


def _arm_terminal_entries(ledger_path: Path, *, campaign_id: str, attempt_id: str,
                          metric_name: str | None = None) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    if not ledger_path.is_file():
        return entries
    for index, line in enumerate(ledger_path.read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise B4FExecutorError(f"campaign ledger line {index} is not JSON: {exc}") from exc
        metric = None
        metrics = row.get("parsed_metrics")
        if isinstance(metrics, Mapping):
            if metric_name is not None:
                metric = metrics.get(metric_name)
            else:
                for candidate in _KNOWN_PRIMARY_METRICS:
                    if candidate in metrics:
                        metric = metrics.get(candidate)
                        break
        decision = str(row.get("decision") or "")
        if decision.lower() in ("keep", "kept") and not _finite_metric(metric):
            raise B4FExecutorError("KEPT without finite executed primary metric")
        outcome = None
        if decision == "failed_invalid":
            outcome = {"kind": "divergent"}
        elif metric is not None and not _finite_metric(metric):
            outcome = {"kind": "divergent"}
        elif metric is not None:
            outcome = {"kind": "ok", "value": float(metric)}
        entry = {
            "campaign_id": campaign_id,
            "attempt_id": attempt_id,
            "trial_index": int(row.get("budget_index", index)),
            "decision": decision,
        }
        if outcome is not None:
            entry["final_outcome"] = outcome
        entries.append(entry)
    return entries


def _validate_final(snapshot, entries):
    kept = [row for row in entries if row["decision"].lower() in ("keep", "kept")]
    for row in kept:
        outcome = row.get("final_outcome", {})
        if outcome.get("kind") != "ok" or not _finite_metric(outcome.get("value")):
            raise B4FExecutorError("invalid KEPT snapshot metric")
    start = snapshot.get("start_config")
    if not kept and (not start or snapshot.get("incumbent_config") != start
                     or snapshot.get("last_kept_trial_index") is not None):
        raise B4FExecutorError("zero-keep snapshot differs from shared start")


def _write_arm_record(consumers: Any, campaign_id: str, path: Path,
                      data: Mapping[str, Any]) -> Path:
    checked = consumers.search_write(campaign_id, path)
    _atomic_json(checked, data)
    return checked


def _read_events(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    events: list[dict[str, Any]] = []
    for index, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        obj = json.loads(line)
        if not isinstance(obj, Mapping):
            raise B4FExecutorError(f"campaign event line {index} is not an object")
        events.append(dict(obj))
    return events


def _is_context_overflow_error(*values: Any) -> bool:
    text = " ".join(str(v) for v in values if v is not None).casefold()
    return any(token in text for token in (
        "contextexceeded", "context_overflow", "context overflow",
        "exceed_context_size", "context_size", "maximum context",
    ))


WORKER_ACCOUNTING_SCHEMA = "paperb_b4f_worker_accounting/v1"


def _worker_accounting(events_path: Path, runtime_state: Mapping[str, Any],
                       limits: Any) -> dict[str, Any]:
    """Worker invocations and charged sends from the independent meters (addendum 68 item 2).

    The released harness also emits ``worker_started``/``worker_finished`` for a proposal that
    fails its precondition (parse failure, option-(b) length stop, no usable edit; E1 is not
    asked) and for a revised proposal that fails the recheck. No worker runs there, so those
    events are counted as synthetic and never as invocations. Invocations (search and
    verification) come from ``_B4FLimitedWorker``; charged sends (transport attempts included)
    from the ``_BudgetedManager`` meter; logical proposer calls from ``B4FCampaignLimits``.

    ``meters_agree`` (add. 76 R3) is true only when, in addition to the limits runs equalling the
    metered invocations: the event stream exists and was read without error; every metered
    search invocation has its ``worker_started`` event; every synthetic event sits at a budget
    index with an unused ``proposal_calls`` record whose ``invalid_proposal`` is true; and the
    charged sends are at least the answered proposal calls; and, on the production path (no
    injected ``manager_factory``), the option-(b) manager left call records. ``proposal_manager``
    says which manager ran. ``disagreements`` lists each failure.
    """
    limited = runtime_state.get("limited_worker")
    invocations = list(getattr(limited, "invocations", None) or [])
    search = sorted(i["budget_index"] for i in invocations
                    if i["kind"] == "search" and i["budget_index"] is not None)
    meter = getattr(runtime_state.get("budgeted_manager"), "_meter", None)
    counts = dict(getattr(limits, "counts", None) or {})
    out: dict[str, Any] = {
        "schema": WORKER_ACCOUNTING_SCHEMA,
        "worker_invocations": len(invocations),
        "search_invocations": sum(i["kind"] == "search" for i in invocations),
        "verify_invocations": sum(i["kind"] == "verify" for i in invocations),
        "search_budget_indices": search,
        "limits_runs": counts.get("runs"),
        "manager_calls": counts.get("manager_calls"),
        "charged_sends": getattr(meter, "sent", None),
        "worker_started_events": None,
        "synthetic_worker_events": None,
        "synthetic_budget_indices": None,
        "unmatched_search_invocations": None,
        "error": None,
    }
    events = None
    try:
        if not Path(events_path).is_file():
            raise B4FExecutorError(f"campaign event stream missing: {events_path}")
        events = _read_events(Path(events_path))
    except Exception as exc:  # noqa: BLE001 - recorded; the arm STOPs (add. 76 R3)
        out["error"] = f"{type(exc).__name__}: {exc}"
        events = None
    if events is not None:
        started = []
        for event in events:
            if event.get("event_type") != "worker_started":
                continue
            tail = str(event.get("trial_id") or "").rsplit("-trial-", 1)
            started.append(int(tail[1]) if len(tail) == 2 and tail[1].isdigit() else None)
        real = list(search)
        synthetic = []
        for index in started:
            if index is not None and index in real:
                real.remove(index)
            else:
                synthetic.append(index)
        out.update(worker_started_events=len(started), synthetic_worker_events=len(synthetic),
                   synthetic_budget_indices=synthetic, unmatched_search_invocations=real)
    # add. 76 R3: the proposal records that may explain synthetic events, and the answered calls
    # the charged-send meter must cover.
    calls = getattr(runtime_state.get("proposal_manager"), "proposal_calls", None)
    required = runtime_state.get("option_b_required")
    out["proposal_manager"] = ("option_b" if required is True
                               else "injected" if required is False else None)
    records_missing = calls is None and required is True
    calls = list(calls) if calls is not None else []
    invalid_at: dict[Any, int] = {}
    for call in calls:
        if call.get("invalid_proposal") is True and type(call.get("budget_index")) is int:
            invalid_at[call["budget_index"]] = invalid_at.get(call["budget_index"], 0) + 1
    unexplained: list[Any] = []
    for index in out["synthetic_budget_indices"] or []:
        if index is not None and invalid_at.get(index, 0) > 0:
            invalid_at[index] -= 1
        else:
            unexplained.append(index)
    answered = len(calls)
    sends = out["charged_sends"]
    reasons = []
    if limited is None:
        reasons.append("no independent worker meter")
    if out["limits_runs"] != len(invocations):
        reasons.append("limits runs differ from metered worker invocations")
    if out["error"] is not None or events is None:
        reasons.append("event stream not read without error")
    if out.get("unmatched_search_invocations") != []:
        reasons.append("metered search invocation without a worker_started event")
    if unexplained:
        reasons.append("synthetic worker event without an invalid proposal record")
    if (sends if type(sends) is int else 0) < answered:
        reasons.append("charged sends fewer than answered proposal calls")
    if records_missing:
        reasons.append("production option-(b) manager left no call records")
    out.update(answered_proposal_calls=answered, unexplained_synthetic_indices=unexplained,
               disagreements=reasons, meters_agree=not reasons)
    return out


def _evaluate_fallback_rule(events_path: Path, campaign_id: str) -> dict[str, Any]:
    """Evaluate the frozen per-campaign fallback rule on the real event stream."""
    try:
        events = _read_events(events_path)
    except Exception as exc:  # noqa: BLE001 - unreadable event evidence is a STOP
        return {
            "schema": C.B4FFallbackRule.SCHEMA, "campaign_id": campaign_id,
            "denominator": 0, "denominator_definition": C.B4FFallbackRule.DENOMINATOR,
            "counting_interval": C.B4FFallbackRule.COUNTING_INTERVAL,
            "numerator_fallback_calls": 0, "fallback_share": 0.0,
            "threshold": C.B4FFallbackRule.THRESHOLD, "over_threshold": False,
            "action": "STOP", "endpoint_status": "MISSING", "scored": False,
            "retry_allowed": False, "reasons": ["event_log_unreadable"],
            "error": f"{type(exc).__name__}: {exc}",
            "sidecar_calls_attempted": 0, "fallback_calls": 0,
            "non_context_overflow_errors": 0, "proposer_errors": 0,
        }
    sidecar_calls = 0
    failed_decisions = 0
    fallback_events = 0
    non_context_errors = 0
    proposer_errors = 0
    for event in events:
        etype = str(event.get("event_type") or "")
        payload = event.get("payload") if isinstance(event.get("payload"), Mapping) else {}
        if etype == "control_decision":
            detail = payload.get("detail") if isinstance(payload.get("detail"), Mapping) else {}
            failed = str(detail.get("fallback") or "").startswith("prior_unavailable")
            if "sidecar_compute_s" in detail or failed:
                sidecar_calls += 1
            if failed:
                failed_decisions += 1
        elif etype == "prior_unavailable":
            fallback_events += 1
            if not _is_context_overflow_error(payload.get("reason"), payload.get("error")):
                non_context_errors += 1
        elif etype == "llm_call_failed":
            proposer_errors += 1
    inconsistent = fallback_events != failed_decisions
    fallback_calls = fallback_events
    if fallback_calls > sidecar_calls:
        # Fail closed rather than passing a denominator that cannot hold the numerator.
        inconsistent = True
    try:
        rule = C.B4FFallbackRule.evaluate(
            campaign_id, sidecar_calls_attempted=sidecar_calls,
            fallback_calls=fallback_calls,
            non_context_overflow_errors=non_context_errors,
            proposer_errors=proposer_errors)
    except Exception as exc:  # noqa: BLE001 - invalid counts are a STOP
        rule = {
            "schema": C.B4FFallbackRule.SCHEMA, "campaign_id": campaign_id,
            "denominator": sidecar_calls, "denominator_definition": C.B4FFallbackRule.DENOMINATOR,
            "counting_interval": C.B4FFallbackRule.COUNTING_INTERVAL,
            "numerator_fallback_calls": fallback_calls, "fallback_share": None,
            "threshold": C.B4FFallbackRule.THRESHOLD, "over_threshold": False,
            "action": "STOP", "endpoint_status": "MISSING", "scored": False,
            "retry_allowed": False, "reasons": ["fallback_rule_input_invalid"],
            "error": f"{type(exc).__name__}: {exc}",
        }
    if inconsistent:
        rule = dict(rule)
        rule["action"] = "STOP"
        rule["endpoint_status"] = "MISSING"
        rule["scored"] = False
        rule["retry_allowed"] = False
        rule["reasons"] = list(rule.get("reasons") or []) + ["fallback_event_inconsistent"]
    rule = dict(rule)
    rule.update({
        "sidecar_calls_attempted": sidecar_calls,
        "fallback_calls": fallback_calls,
        "non_context_overflow_errors": non_context_errors,
        "proposer_errors": proposer_errors,
    })
    return rule


def _trace_steps(consumers: Any, arm: str, search_root: Path,
                 campaign_id: str) -> list[dict[str, Any]]:
    """Build the sealed per-decision trace for first-actionable-disagreement analysis."""
    ledger_path = search_root / "chunk" / "campaigns" / campaign_id / "a4_ledger.jsonl"
    checked = consumers.audit_read_search(consumers.campaign_id(arm), ledger_path)
    if not checked.is_file():
        return []
    steps: list[dict[str, Any]] = []
    for line in checked.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            return []
        if not isinstance(record, Mapping):
            return []
        if isinstance(record.get("record"), Mapping):
            record = record["record"]
        randomization = record.get("randomization")
        randomization = randomization if isinstance(randomization, Mapping) else {}
        charges = record.get("charges")
        charges = charges if isinstance(charges, Mapping) else {}
        steps.append({
            "pre_action_history_sha256": record.get("prefix_sha256"),
            "proposal_sha256": record.get("proposal_sha256"),
            "remaining": {
                "runs": charges.get("worker_runs_remaining"),
                "calls": charges.get("llm_calls_remaining"),
            },
            "action": randomization.get("action_selected"),
            "epoch": randomization.get("epoch"),
        })
    return steps


def arm_executor(*, campaign_id: str, arm: str, index: int, attempt_id: str,
                 consumers: Any, limits: Any, refit_guard: Any,
                 executor_config: Any = None, **kwargs: Any) -> dict[str, Any]:
    """Run one arm campaign through the released D.3/§4A machinery."""
    if consumers is None:
        raise B4FExecutorError("arm_executor requires a B4FConsumerBoundary")
    if arm not in R.ARMS:
        raise B4FExecutorError(f"arm_executor arm must be one of {R.ARMS}")
    expected_cid = consumers.campaign_id(arm)
    if str(campaign_id) != expected_cid:
        raise B4FExecutorError("arm_executor campaign_id differs from the consumer boundary")
    bound = _bound_launch(executor_config, attempt_root=consumers.unit_root)
    cfg = bound.executor_config
    roster_row = _require_roster_row(cfg, consumers.admission_unit_id)
    if arm not in roster_row["arm_order"]:
        raise B4FExecutorError(f"arm {arm} is outside roster arm_order")
    harness = Path(cfg.get("harness_root") or A.REPO)
    d3_manifest = _load_d3_manifest(cfg, harness)
    # Launch path (addendum 75): refuse before any consumer write, sidecar,
    # manager or worker unless the imported harness is the pinned clean root.
    # Addendum 78 R4/N4: hardened tree check; the terminal records tree and verified-file count.
    cache_map = bound_data_cache_map(cfg)  # add. 82 C7: the map digest is bound in the config
    harness_record = check_imported_harness(
        d3_manifest, harness_root=cfg.get("harness_root"),
        data_cache_sha256=cache_map)
    # Addendum 80 R6: caches come only from the verified harness tree (no D.3 cache root).
    if d3_manifest.data_cache_root is not None:
        raise B4FHarnessRefusal(
            f"D.3 manifest data_cache_root {d3_manifest.data_cache_root!r} must be null for §4F; "
            "OpenML caches come only from the declared files in the verified harness tree")
    declared_openml_cache_files(roster_row["task"], cache_map)
    _validate_proposer_reset(cfg, roster_row)
    routing_full, routes = _routing(cfg, refit_guard)
    task = str(roster_row["task"])
    start_seed = int(roster_row["start_seed"])
    if task not in d3_manifest.nodes:
        raise B4FExecutorError(f"task {task!r} is not a node of the released D3 manifest")
    metric_name = _task_metric_name(task, harness)
    if bool(cfg.get("apply_env", False)):
        # Match §4A run_campaign_from_manifest: bind the manifest's proposer
        # base URL and refuse a contradictory existing LLAMACPP_BASE_URL.
        A.apply_proposer_environment(d3_manifest)
    observed = cfg.get("observed")
    if not isinstance(observed, Mapping):
        raise B4FExecutorError("executor_config.observed is required by the released run_chunk path")
    constants = A.load_constants(d3_manifest)
    manager_factory = bound.executor_hook("manager_factory")
    if manager_factory is None and cfg.get("manager_factory") is not None:
        raise B4FExecutorError(
            "executor_config.manager_factory string reached the executor unbound (refused)")
    worker_factory = bound.executor_hook("worker_factory")
    if worker_factory is None and cfg.get("worker_factory") is not None:
        raise B4FExecutorError(
            "executor_config.worker_factory string reached the executor unbound (refused)")
    tokenizers_hook = bound.executor_hook("tokenizers")
    raw_tokenizers = cfg.get("tokenizers")
    if tokenizers_hook is not None:
        tokenizers = tokenizers_hook()
    else:
        tokenizers = raw_tokenizers
        if isinstance(tokenizers, str):
            raise B4FExecutorError(
                "executor_config.tokenizers string reached the executor unbound (refused)")
    if tokenizers is not None and not isinstance(tokenizers, Mapping):
        raise B4FExecutorError(
            "executor_config.tokenizers must be a callable or mapping")

    search_root = consumers.unit_root / "search" / arm / attempt_id
    search_root = consumers.search_write(campaign_id, search_root)
    if search_root.exists():
        raise B4FExecutorError(f"refusing existing arm attempt directory {search_root}")
    search_root.mkdir(parents=True, mode=0o700)
    chunk_dir = search_root / "chunk"
    consumers.search_write(campaign_id, chunk_dir)
    guard_limits = cfg.get("budget_limits", {
        "charged_runs": 20, "manager_requests": 80,
        "charged_runs_first": 20, "manager_requests_first": 80,
        "manager_request_timeout_s": R4.MANAGER_REQUEST_TIMEOUT_S,
    })
    guard = R4.BudgetGuard(dict(guard_limits), 1, None)
    capture: list[Any] = []
    runtime_state: dict[str, Any] = {}
    factory = _make_factory(
        cfg=cfg, bound=bound, d3_manifest=d3_manifest, constants=constants, arm=arm, task=task,
        harness=harness, consumers=consumers, limits=limits, guard=guard,
        routing=routes, capture=capture, runtime_state=runtime_state,
        manager_factory=manager_factory, worker_factory=worker_factory,
        tokenizers=tokenizers)
    chunk_manifest = d3_manifest.chunk_manifest()
    spec = ChunkSpec(
        stage=B4F_STAGE, arm=arm, node=task, repetition=0,
        instance_seeds=(start_seed,), W=20, llm_cap=80,
        launcher=str(cfg.get("launcher", "direct")), host=str(cfg.get("host", "local")),
        campaign_model_source=dict(d3_manifest.raw["campaign_model_source"]),
        notes={"b4f_executor": True, "unit_id": consumers.admission_unit_id,
               "attempt_id": attempt_id})
    status, retry_allowed, stop_class, error, private_error = "COMPLETE", False, None, None, None
    summary = None
    try:
        summary = run_chunk(spec, chunk_dir, factory, manifest=chunk_manifest, observed=observed)
    except R4.WorkerLimitHit as exc:
        status, retry_allowed, stop_class, error = "STOP", False, "limit_hit", "WorkerLimitHit"
        private_error = f"{type(exc).__name__}: {exc}"
    except R4.BudgetStop as exc:
        status, retry_allowed, stop_class, error = "BUDGET_STOP", False, "budget_stop", "BudgetStop"
        private_error = f"BudgetStop: {exc.operation}"
    except P.RefusedRetry as exc:
        # add. 87 R12: a refused retry ends as the transport loss that caused it (retryable unit).
        status, retry_allowed, stop_class = "INFRASTRUCTURE_STOP", True, "transport_loss"
        error = "ProposerTransportLoss(refused_retry)"
        private_error = f"RefusedRetry: {exc}"
    except R4.ScienceStop as exc:
        status, retry_allowed, stop_class, error = "STOP", False, exc.stop_class, type(exc).__name__
        private_error = f"{type(exc).__name__}: {exc.message}"
    except SidecarLost as exc:
        status, retry_allowed, stop_class, error = "INFRASTRUCTURE_STOP", True, "service_lost", "SidecarLost"
        private_error = f"SidecarLost: {exc}"
    except SidecarPinMismatch as exc:
        status, retry_allowed, stop_class, error = "STOP", False, "digest_or_pin_drift", "SidecarPinMismatch"
        private_error = f"SidecarPinMismatch: {exc}"
    except Exception as exc:  # noqa: BLE001 - preserve every failure as a terminal STOP
        transport = R4.classify_proposer_transport_loss(exc)
        private_text = f"{type(exc).__name__}: {exc}"
        if transport is not None:
            status, retry_allowed, stop_class = "INFRASTRUCTURE_STOP", True, "service_lost"
            error = f"ProposerTransportLoss({transport})"
        else:
            stop_class = R4.classify_stop_class(private_text, exc)
            status, retry_allowed, error = "STOP", False, type(exc).__name__
        private_error = private_text

    cdir = chunk_dir / "campaigns" / roster_row["campaign_id"]
    final_path = cdir / "snapshots" / "final.json"
    if status == "COMPLETE" and (not isinstance(summary, Mapping)
                                 or int(summary.get("campaigns", 0) or 0) != 1
                                 or not final_path.is_file()):
        status, retry_allowed, error = "STOP", False, "released chunk summary/final snapshot missing"
    fallback_rule = _evaluate_fallback_rule(cdir / "events.jsonl", campaign_id)
    if fallback_rule.get("action") == "STOP" and status == "COMPLETE":
        status, retry_allowed, stop_class, error = "STOP", False, "fallback_stop", "B4FFallbackRule"
    worker_accounting = _worker_accounting(cdir / "events.jsonl", runtime_state, limits)
    if not worker_accounting["meters_agree"] and status == "COMPLETE":
        status, retry_allowed, stop_class, error = "STOP", False, "worker_accounting", "B4FWorkerAccounting"
    proposal_calls = None
    manager = runtime_state.get("proposal_manager")
    calls = getattr(manager, "proposal_calls", None)
    if calls is not None:
        calls_path = consumers.search_write(campaign_id, search_root / "proposal_calls.jsonl")
        with calls_path.open("w", encoding="utf-8") as handle:
            for call in calls:
                handle.write(json.dumps(call, sort_keys=True, allow_nan=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        # add. 76 N1: attempts of calls that never got an answer are sealed beside the calls.
        failed = list(getattr(manager, "failed_call_attempts", None) or [])
        failed_path = consumers.search_write(campaign_id,
                                             search_root / "proposal_failed_attempts.jsonl")
        with failed_path.open("w", encoding="utf-8") as handle:
            for item in failed:
                handle.write(json.dumps(item, sort_keys=True, allow_nan=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        # add. 83 item 3: r5 denominator (attempted calls), send/retry reconciliation, reservation.
        reservation = getattr(manager, "send_reservation", None)
        try:
            proposal_calls = dict(
                P.call_summary(calls, failed,
                               None if reservation is None else reservation.snapshot()),
                certifiable=True)
        except (ValueError, KeyError, TypeError) as exc:  # missing usage / unreconciled sends
            proposal_calls = dict(certifiable=False, accounting_error=f"{type(exc).__name__}: {exc}")
            if status == "COMPLETE":
                status, retry_allowed, stop_class, error = (
                    "STOP", False, "proposal_accounting", "B4FProposalAccounting")
        proposal_calls.update(path=str(calls_path), file_sha256=_sha256_file(calls_path))
        proposal_calls.update(
            failed_call_transport_attempts=sum(int(i["transport_attempts"]) for i in failed),
            answered_call_transport_attempts=sum(int(c.get("transport_attempts", 1)) for c in calls),
            failed_attempts_path=str(failed_path),
            failed_attempts_file_sha256=_sha256_file(failed_path))
    early_final_error = None
    if status != "COMPLETE":
        early_final_error = R4._write_early_final(runtime_state, cdir, final_path)
    ledger_path = cdir / "ledger.jsonl"
    history_entries = _arm_terminal_entries(
        ledger_path, campaign_id=campaign_id, attempt_id=attempt_id,
        metric_name=metric_name)
    validated_entries = consumers.history_validate(campaign_id, history_entries)
    history_path = consumers.history_write(campaign_id, search_root / "history.jsonl")
    with history_path.open("w", encoding="utf-8") as handle:
        for entry in validated_entries:
            handle.write(json.dumps(entry, sort_keys=True, allow_nan=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    divergent = sum(1 for e in validated_entries
                    if (e.get("final_outcome") or {}).get("kind") == "divergent")
    if private_error is not None:
        err_path = consumers.search_write(campaign_id, search_root / "private-error.txt")
        err_path.write_text(private_error + "\n", encoding="utf-8")
    final = json.loads(final_path.read_text()) if final_path.is_file() else {}
    if status == "COMPLETE" or final.get("ended_on") in CAP_STOP_ENDED_ON:
        _validate_final(final, validated_entries)
    terminal = {
        "ended_on": final.get("ended_on"),
        "ledger_sha256": _sha256_file(ledger_path) if ledger_path.is_file() else None,
        "schema": TERMINAL_SCHEMA,
        "status": status,
        "retry_allowed": bool(retry_allowed),
        "retry_attempted": False,
        "stop_class": stop_class,
        "error": error,
        "private_error_path": str(search_root / "private-error.txt") if private_error else None,
        "campaign_id": campaign_id,
        "unit_id": consumers.admission_unit_id,
        "attempt_id": attempt_id,
        "arm": arm,
        "arm_index": int(index),
        "task": task,
        "start_seed": start_seed,
        "audit_seeds": list(roster_row["audit_seeds"]),
        "roster_arm_order": list(roster_row["arm_order"]),
        "campaign_dir": str(cdir),
        "chunk_dir": str(chunk_dir),
        "search_root": str(search_root),
        "final_snapshot": str(final_path),
        "final_snapshot_sha256": _sha256_file(final_path) if final_path.is_file() else None,
        "early_final_error": early_final_error,
        "metric_name": metric_name,
        "routing": dict(routes[arm]),
        "limits": limits.snapshot() if limits is not None and hasattr(limits, "snapshot") else None,
        "worker_accounting": worker_accounting,
        "proposal_calls": proposal_calls,
        "harness": harness_record,
        "divergent_runs": divergent,
        "history_entries": len(validated_entries),
        "history_sha256": _sha256_file(history_path),
        "cap_stop": bool(
            final_path.is_file() and json.loads(final_path.read_text()).get("ended_on")
            in CAP_STOP_ENDED_ON),
        "sidecar_calls_attempted": int(fallback_rule["sidecar_calls_attempted"]),
        "fallback_calls": int(fallback_rule["fallback_calls"]),
        "non_context_overflow_errors": int(fallback_rule["non_context_overflow_errors"]),
        "proposer_errors": int(fallback_rule["proposer_errors"]),
        "fallback_rule": fallback_rule,
        "endpoint_status": str(fallback_rule["endpoint_status"]),
        "search_semantics": "released D3 run_chunk/run_real_campaign unchanged; "
                            "terminal status/retry mapping per a4_campaign_runner.py:1813-1918",
        "completed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "binding": {
            "executor_commit_sha256": _sha256_file(Path(__file__)),
            "routing_table_sha256": _sha256_json(routing_full),
            "d3_manifest_nodes": list(d3_manifest.nodes),
            "proposer_sha256": _sha256_json(dict(d3_manifest.raw.get("proposer") or {})),
        },
    }
    terminal_path = _write_arm_record(consumers, campaign_id, search_root / "terminal.json", terminal)
    return {**terminal, "terminal_path": str(terminal_path)}


def _read_audit_doc(path: Path) -> dict[str, Any]:
    return _load_json_mapping(path, "search terminal")


def _find_arm_search(attempt_root: Path, arm: str, attempt_id: str) -> Path | None:
    root = attempt_root / "search" / arm / attempt_id
    return root if root.is_dir() else None


PRODUCTION_AUDIT_ENVIRONMENT_PROBE = "r1.c3.b4f_executor:production_audit_environment_probe"
PRODUCTION_AUDIT_RUNNER = "r1.c3.b4f_executor:production_audit_runner"
AUDIT_ENVIRONMENT_PROBE_SCHEMA = "paperb_b4f_audit_environment_probe/v1"
_PRODUCTION_AUDIT_RUNNERS: dict[tuple[str, str, str], Any] = {}
_PRODUCTION_AUDIT_SCRATCH_ROOT: Path | None = None


def production_audit_environment_probe() -> dict[str, Any]:
    """Pre-fit/pre-label-read production environment probe for the §4F audit path.

    Runs before any audit fit, label read, cache open or search read.  The launch
    binding supplies the pinned worker interpreter, harness checkout, required
    modules through the declared environment variables.  OpenML data caches come
    only from the verified harness tree (addendum 80 R6); a separate cache root
    (the former ``B4F_AUDIT_DATA_CACHE_ROOT``) is refused.  Missing/unusable
    prerequisites refuse with ``B4FEnvironmentRefusal`` so the runner can settle a
    zero-fit ``environment_refusal`` and exercise only the single stage-wide retry.
    """
    python = os.environ.get("B4F_AUDIT_PYTHON")
    harness_root = os.environ.get("B4F_AUDIT_HARNESS_ROOT")
    if not python or not os.path.isfile(python) or not os.access(python, os.X_OK):
        raise G.B4FEnvironmentRefusal("audit worker python missing or not executable")
    if not harness_root or not os.path.isdir(harness_root):
        raise G.B4FEnvironmentRefusal("audit harness root missing or not a directory")
    raw_modules = os.environ.get("B4F_AUDIT_REQUIRED_MODULES", "numpy")
    modules = [m.strip() for m in raw_modules.split(",") if m.strip()]
    if "B4F_AUDIT_DATA_CACHE_ROOT" in os.environ:
        raise G.B4FEnvironmentRefusal(
            "B4F_AUDIT_DATA_CACHE_ROOT is not used by §4F; caches come only from the harness tree")
    code = (
        "import importlib, sys\n"
        "for module in sys.argv[1:]:\n"
        "    importlib.import_module(module)\n"
    )
    try:
        proc = subprocess.run(
            [python, "-c", code, *modules],
            capture_output=True, text=True, timeout=60,
        )
    except Exception as exc:  # noqa: BLE001 - a failed probe is an environment refusal
        raise G.B4FEnvironmentRefusal(
            f"audit worker environment probe failed: {type(exc).__name__}: {exc}") from exc
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()[-300:]
        raise G.B4FEnvironmentRefusal(
            "audit worker required modules unavailable: " + (detail or str(proc.returncode)))
    return {
        "schema": AUDIT_ENVIRONMENT_PROBE_SCHEMA,
        "ok": True,
        "python": python,
        "harness_root": harness_root,
        "required_modules": modules,
        "data_cache": "harness_tree_declared_files",
    }


def _production_audit_scratch_root() -> Path:
    """Process scratch root for the production audit harness runner.

    ``B4F_AUDIT_SCRATCH_ROOT`` may name a cleared writable directory.  When it
    is absent, one private temporary directory is created for the process and
    reused by every fit; the released ``run_config`` creates a fresh work
    directory inside it per fit and preserves the scene.
    """
    global _PRODUCTION_AUDIT_SCRATCH_ROOT
    configured = os.environ.get("B4F_AUDIT_SCRATCH_ROOT")
    if configured:
        root = Path(configured)
        if not root.is_dir():
            raise G.B4FEnvironmentRefusal(
                "audit scratch root missing or not a directory")
        return root
    if (_PRODUCTION_AUDIT_SCRATCH_ROOT is None
            or not _PRODUCTION_AUDIT_SCRATCH_ROOT.is_dir()):
        _PRODUCTION_AUDIT_SCRATCH_ROOT = Path(
            tempfile.mkdtemp(prefix="b4f_audit_scratch_"))
    return _PRODUCTION_AUDIT_SCRATCH_ROOT


def production_audit_runner(node: str, files: Mapping[str, str],
                            seeds: Sequence[int]) -> list[Any]:
    """Pinned production ``audit_runner`` for the §4F audit executor.

    Uses the released D.3 ``harness_runner`` (the ``r1.c3.audit.run_config``
    path used by §4A) with the pinned audit environment validated by
    :func:`production_audit_environment_probe`: the worker interpreter must be
    the running interpreter, the harness root is taken from
    ``B4F_AUDIT_HARNESS_ROOT``, and the process scratch root is private.
    """
    probe = production_audit_environment_probe()
    harness_root = str(Path(probe["harness_root"]).resolve())
    worker_python = str(Path(probe["python"]).resolve())
    current_python = str(Path(sys.executable).resolve())
    if current_python != worker_python:
        raise G.B4FEnvironmentRefusal(
            "audit worker python differs from the running interpreter")
    scratch = _production_audit_scratch_root()
    key = (harness_root, str(scratch), worker_python)
    runner = _PRODUCTION_AUDIT_RUNNERS.get(key)
    if runner is None:
        # Addendum 80 R6: always stage caches through the verifying stager, so run_config's
        # fallback to the L8 pilot cache path is never reached.
        runner = G6.harness_runner(scratch, prepare_cache=b4f_audit_cache_stager(harness_root))
        _PRODUCTION_AUDIT_RUNNERS[key] = runner
    previous = os.environ.get("AR_HARNESS_ROOT")
    os.environ["AR_HARNESS_ROOT"] = harness_root
    try:
        return runner(node, dict(files), [int(s) for s in seeds])
    finally:
        if previous is None:
            os.environ.pop("AR_HARNESS_ROOT", None)
        else:
            os.environ["AR_HARNESS_ROOT"] = previous


def _environment_refusal_reason(cfg: Any, runner_fn: Any,
                                roster_row: Mapping[str, Any]) -> str | None:
    """Run an explicitly bound pre-fit environment probe; return a refusal reason or None.

    The probe object was captured in the immutable BoundLaunch; it is never
    re-imported from a config string here.  A fallback exposed as
    ``runner.environment_probe`` / ``runner.preflight`` remains supported.
    """
    bound = cfg if isinstance(cfg, BR.BoundLaunch) else _bound_launch(cfg)
    probe = bound.executor_hook("audit_environment_probe")
    if probe is None:
        probe = getattr(runner_fn, "environment_probe", None)
    if probe is None:
        probe = getattr(runner_fn, "preflight", None)
    if probe is None:
        return None
    if not callable(probe):
        raise B4FExecutorError(
            "audit_environment_probe is not a bound callable; string reaching "
            "the executor is refused")
    try:
        result = probe()
    except G.B4FEnvironmentRefusal as exc:
        return str(exc) or "environment_refusal"
    except Exception as exc:  # noqa: BLE001 - an explicit environment probe failure is a refusal
        return f"{type(exc).__name__}: {exc}"
    if result is False:
        return "environment_probe_returned_false"
    if isinstance(result, Mapping):
        status = str(result.get("status") or "")
        if (result.get("refused") is True or result.get("ok") is False
                or result.get("passed") is False or status in ("environment_refusal", "refused")):
            return str(result.get("reason") or result.get("detail") or "environment_probe_refused")
    return None


def _check_audit_harness(cfg: Mapping[str, Any], runner_fn: Any, task: str | None = None) -> dict[str, Any]:
    """Addendum 78 R5: the hardened check on the audit harness root before the first fit.

    The audit root is ``B4F_AUDIT_HARNESS_ROOT`` (required with the production
    runner, which imports the harness from it); an injected runner without it
    falls back to ``executor_config.harness_root``.  Either way the root must
    resolve to the arm root (``executor_config.harness_root``, already bound to
    the imported root by :func:`check_imported_harness`) and pass
    :func:`verify_harness_tree`.  Returns ``{root, commit, tree, ...}`` for
    the audit terminal.
    """
    arm_root = cfg.get("harness_root")
    env_root = os.environ.get("B4F_AUDIT_HARNESS_ROOT")
    production = runner_fn is production_audit_runner
    if production and not env_root:
        raise B4FHarnessRefusal("B4F_AUDIT_HARNESS_ROOT is not set for the production audit runner")
    root = env_root or arm_root
    source = "B4F_AUDIT_HARNESS_ROOT" if env_root else "executor_config.harness_root"
    if not root:
        raise B4FHarnessRefusal("no audit harness root: B4F_AUDIT_HARNESS_ROOT and "
                                "executor_config.harness_root are both unset")
    if not arm_root or Path(root).resolve() != Path(arm_root).resolve():
        raise B4FHarnessRefusal(
            f"audit harness root {Path(root).resolve()} does not resolve to the arm root {arm_root!r}")
    declared = bound_data_cache_map(cfg)  # add. 82 C7
    n_cache = declared_openml_cache_files(task, declared) if task is not None else None  # add. 80 R6
    record = verify_harness_tree(root, data_cache_sha256=declared)
    return {**record, "source": source, "runner": "production" if production else "injected",
            "task_data_cache_files": n_cache}


def _guard_search_read(consumers: Any, arm: str, path: Path) -> Path:
    return consumers.audit_read_search(consumers.campaign_id(arm), path)


def audit_executor(*, unit_id: str, attempt_id: str, attempt_root: str | Path,
                   consumers: Any, audit_fit: Callable[..., Any], limits: Any,
                   executor_config: Any = None, **kwargs: Any) -> dict[str, Any]:
    """Run 50 audit fits (start + four arms) with the roster seeds and record audits."""
    if consumers is None:
        raise B4FExecutorError("audit_executor requires a B4FConsumerBoundary")
    if not callable(audit_fit):
        raise B4FExecutorError("audit_executor requires the runner's audit_fit callback")
    attempt_root = Path(attempt_root)
    bound = _bound_launch(executor_config, attempt_root=attempt_root)
    cfg = bound.executor_config
    try:
        roster_row = _require_roster_row(cfg, unit_id)
    except B4FExecutorError as exc:
        raise B4FExecutorError(
            f"audit_runner requires a valid roster_row: {exc}") from exc
    seeds = [int(s) for s in roster_row["audit_seeds"]]
    task = str(roster_row["task"])
    start_seed = int(roster_row["start_seed"])
    campaign_id = str(roster_row["campaign_id"])
    runner_fn = bound.executor_hook("audit_runner")
    if runner_fn is None:
        if cfg.get("audit_runner") is not None:
            raise B4FExecutorError(
                "executor_config.audit_runner string reached the executor "
                "unbound (refused)")
        raise B4FExecutorError(
            "executor_config.audit_runner is required (bound callable)")
    # Pre-fit/pre-label-read environment refusal producer.  Runs before any
    # durable fit charge, cache open or search/audit read.
    refusal = _environment_refusal_reason(bound, runner_fn, roster_row)
    if refusal is not None:
        refusal_path = consumers.audit_write(
            consumers.campaign_id("K"),
            attempt_root / "audits" / f"environment-refusal-{attempt_id}.json")
        _atomic_json(refusal_path, {
            "schema": "paperb_b4f_audit_environment_refusal/v1",
            "unit_id": unit_id, "attempt_id": attempt_id, "task": task,
            "reason": refusal, "fits_started": 0, "label_read": False,
            "completed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        })
        raise G.B4FEnvironmentRefusal(refusal)
    # Addendum 78 R5: hardened audit-root check before any cache open, search read or fit.
    try:
        audit_harness = _check_audit_harness(cfg, runner_fn, task)
    except B4FHarnessRefusal as exc:
        refusal_path = consumers.audit_write(
            consumers.campaign_id("K"),
            attempt_root / "audits" / f"harness-refusal-{attempt_id}.json")
        _atomic_json(refusal_path, {
            "schema": "paperb_b4f_audit_harness_refusal/v1",
            "unit_id": unit_id, "attempt_id": attempt_id, "task": task,
            "reason": str(exc), "fits_started": 0, "label_read": False,
            "completed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        })
        raise
    cache_path = attempt_root / "audits" / f"cache-{attempt_id}.jsonl"
    cache_path = consumers.audit_write(consumers.campaign_id("K"), cache_path)
    cache = G6.Cache(cache_path)
    fit_seconds: list[float] = []
    fit_index = [0]

    def run_fit(node: str, config: Mapping[str, Any], seed: int) -> Any:
        # Durable B4FAuditGuard charge BEFORE the fit (worst-case per-fit ceiling),
        # then the per-start campaign counter.  A later error can no longer leave
        # executed fits uncharged.
        audit_fit(cpu_seconds=G.AUDIT_FIT_CEILING_S)
        if limits is not None and hasattr(limits, "audit_fit"):
            limits.audit_fit(1)
        started = time.monotonic()
        try:
            runs = G6.audit_config(node, dict(config), (int(seed),), runner_fn, cache)
            run = runs[int(seed)]
            metric = float(run.metric)
            if not math.isfinite(metric):
                raise G6.AuditStop("non-finite audit gain")
            return run
        finally:
            elapsed = max(0.0, time.monotonic() - started)
            fit_seconds.append(elapsed)
            fit_index[0] += 1

    arm_docs: dict[str, dict[str, Any]] = {}
    start_config: dict[str, str] | None = None
    start_runs: dict[int, Any] = {}
    start_error: str | None = None
    for arm in R.ARMS:
        arm_docs[arm] = {"status": "MISSING", "missing_reason": "search_not_run"}
    # Locate search outputs first so all four arms share one start configuration.
    # Every search-tree read passes through the consumer read guard.
    snapshots: dict[str, tuple[Path, dict[str, Any], dict[str, Any]]] = {}
    from r1.c3 import b4f_analysis as analysis
    search_roots: dict[str, Path] = {}
    for arm in R.ARMS:
        root_path = _guard_search_read(
            consumers, arm, attempt_root / "search" / arm / attempt_id)
        search_root = root_path if root_path.is_dir() else None
        if search_root is None:
            continue
        search_roots[arm] = search_root
        term_path = _guard_search_read(consumers, arm, search_root / "terminal.json")
        term = _read_audit_doc(term_path) if term_path.is_file() else {}
        final_path = _guard_search_read(
            consumers, arm,
            search_root / "chunk" / "campaigns" / campaign_id / "snapshots" / "final.json")
        seal = getattr(consumers, "terminal_seals", {}).get(arm)
        if (not seal or seal != analysis.terminal_digest(term)
                or not final_path.is_file()
                or not analysis.eligible_terminal(term, unit_id, arm, attempt_id,
                                                  _sha256_file(final_path))):
            arm_docs[arm] = {"status": "MISSING_ENDPOINT", "missing_reason": "invalid search terminal",
                             "search_status": term.get("status")}
            continue
        fallback_rule = term.get("fallback_rule") if isinstance(term, dict) else None
        if (term.get("endpoint_status") == "MISSING"
                or (isinstance(fallback_rule, Mapping)
                    and fallback_rule.get("endpoint_status") == "MISSING")):
            arm_docs[arm] = {
                "status": "MISSING",
                "missing_reason": "fallback_rule_stop",
                "cap_stop": bool(term.get("cap_stop")),
                "fallback_rule": dict(fallback_rule) if isinstance(fallback_rule, Mapping) else None,
                "search_status": term.get("status"),
            }
            continue
        if not final_path.is_file():
            arm_docs[arm] = {
                "status": str(term.get("status") or "MISSING"),
                "missing_reason": str(term.get("error") or "no_final_snapshot"),
                "cap_stop": bool(term.get("cap_stop")),
                "endpoint_status": term.get("endpoint_status"),
            }
            continue
        try:
            snap = G6.load_snapshot(final_path, stage=B4F_STAGE, arm=arm, node=task,
                                    repetition=0, instance_id=campaign_id)
        except G6.AuditStop as exc:
            arm_docs[arm] = {"status": "FAILED", "missing_reason": str(exc),
                             "cap_stop": bool(term.get("cap_stop"))}
            continue
        ledger = _guard_search_read(consumers, arm, final_path.parent.parent / "ledger.jsonl")
        if not ledger.is_file() or _sha256_file(ledger) != term.get("ledger_sha256"):
            raise B4FExecutorError("sealed search ledger changed")
        entries = _arm_terminal_entries(ledger, campaign_id=term["campaign_id"],
                                        attempt_id=attempt_id, metric_name=term["metric_name"])
        _validate_final(snap, entries)
        if (snap.get("ended_on") != term["ended_on"] or len(entries) != term["history_entries"]
                or _sha256_file(final_path) != term["final_snapshot_sha256"]):
            raise B4FExecutorError("search snapshot binding changed")
        snapshots[arm] = (final_path, snap, term)
        if start_config is None:
            start_config = dict(snap["start_config"])
        elif dict(snap["start_config"]) != start_config:
            arm_docs[arm] = {"status": "FAILED",
                             "missing_reason": "start_configuration_differs_across_arms"}
            snapshots.pop(arm, None)
    traces = {
        arm: _trace_steps(consumers, arm, search_roots[arm], campaign_id)
        if arm in search_roots else []
        for arm in ("K", "P")
    }
    if start_config is not None:
        try:
            for seed in seeds:
                start_runs[seed] = run_fit(task, start_config, seed)
        except BaseException as exc:  # noqa: BLE001 - preserve audit failure
            start_error = f"{type(exc).__name__}: {exc}"
    else:
        start_error = "no_sealed_search_snapshot_for_any_arm"
    for arm in R.ARMS:
        if arm in arm_docs and arm_docs[arm]["status"] != "MISSING":
            continue
        if arm not in snapshots:
            continue
        final_path, snap, term = snapshots[arm]
        cap_stop = bool(term.get("cap_stop"))
        if start_error is not None:
            arm_docs[arm] = {"status": "FAILED", "missing_reason": start_error,
                             "cap_stop": cap_stop}
            continue
        config = dict(snap["incumbent_config"])
        try:
            final_runs = {}
            for seed in seeds:
                final_runs[seed] = run_fit(task, config, seed)
            gains: list[float] = []
            for seed in seeds:
                delta = float(final_runs[seed].metric) - float(start_runs[seed].metric)
                if not math.isfinite(delta):
                    raise G6.AuditStop("non-finite audit gain")
                gains.append(delta)
            if len(gains) != R.AUDIT_K:
                raise G6.AuditStop("audit gain count differs from 10")
            arm_docs[arm] = {
                "status": "COMPLETE",
                "search_terminal": term,
                "search_terminal_sha256": consumers.terminal_seals[arm],
                "audit_raw_gains": gains,
                "cap_stop": cap_stop,
                "final_snapshot": str(final_path),
                "final_snapshot_sha256": _sha256_file(final_path),
                "final_config_sha256": snap.get("config_sha256"),
                "divergent_runs": int(term.get("divergent_runs", 0)),
                "search_status": term.get("status"),
            }
        except BaseException as exc:  # noqa: BLE001 - missing endpoint preserved
            arm_docs[arm] = {
                "status": "FAILED",
                "missing_reason": f"{type(exc).__name__}: {exc}",
                "failure": type(exc).__name__,
                "cap_stop": cap_stop,
                "final_snapshot": str(final_path),
                "divergent_runs": int(term.get("divergent_runs", 0)),
                "search_status": term.get("status"),
            }
    record = {
        "schema": AUDITS_SCHEMA,
        "starts": [{
            "attempt_id": attempt_id,
            "campaign_id": campaign_id,
            "task": task,
            "start_seed": start_seed,
            "audit_seeds": seeds,
            "arms": arm_docs,
            "traces": traces,
            "harness": audit_harness,
        }],
        "executor": {
            "attempt_id": attempt_id,
            "harness": audit_harness,
            "fits_started": len(fit_seconds),
            "fit_cpu_seconds": length_summary(fit_seconds),
            "fits_precharged_via_audit_fit": True,
            "audit_code_path": "r1.c3.d3.audit load_snapshot/audit_config/Cache",
            "schema": "paperb_b4f_audit_executor/v1",
        },
        "failures": [
            {"arm": arm, "reason": arm_docs[arm].get("missing_reason")}
            for arm in R.ARMS if arm_docs[arm].get("status") != "COMPLETE"
        ],
    }
    out_path = consumers.audit_write(
        consumers.campaign_id("K"), attempt_root / "audits" / f"audits-{attempt_id}.json")
    _atomic_json(out_path, record)
    return {
        "fits": len(fit_seconds),
        "fit_cpu_seconds": fit_seconds,
        "audit_records_path": str(out_path),
        "audit_records_sha256": _sha256_file(out_path),
        "audit_start_sha256": analysis.terminal_digest(record["starts"][0]),
        "arm_statuses": {arm: arm_docs[arm]["status"] for arm in R.ARMS},
        "failures": record["failures"],
        "audit_harness": audit_harness,
    }


def length_summary(values: Sequence[float]) -> dict[str, Any]:
    return {"count": len(values), "sum": float(math.fsum(values)),
            "max": max(values) if values else 0.0}
