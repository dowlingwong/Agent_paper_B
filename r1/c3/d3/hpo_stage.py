"""HPO-REF CPU stage: plan, inert preflight and the signed production launcher.

The campaign unit is :mod:`r1.c3.d3.hpo_runner` and the method implementation is
:mod:`r1.c3.d3_hpo_ref`.  This module only does what a *stage* needs:

* ``plan`` builds the exact 252-campaign grid (7 nodes x 2 arms x 18 seeds x 1
  repetition), checks the pinned configuration spaces against the G1 start and
  records the per-node OpenML cache tree hashes;
* ``preflight`` is inert: it runs no worker and no manager.  It checks the
  code/harness/pre-declaration/cache/SMAC/worker/host conditions and writes a
  sealed receipt to a fresh directory;
* ``run`` refuses unless a signed note binds the passed preflight receipt and
  the exact code commit; it then runs every campaign in a fresh path, audits
  every sealed campaign with G6 and writes the validated ``r1_d3_outcome/v2``
  HPO-REF table.

Nothing here reads a label or evaluation partition.  A STOP preserves the
scene and is never retried into the same directory.
"""
from __future__ import annotations

import argparse
import contextlib
import getpass
import hashlib
import json
import math
import os
import platform
import re
import resource
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, distributions, version
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from r1.c3 import analysis_guard, d3_analysis as D3, d3_hpo_ref as hpo
from r1.c3.d3 import audit as g6, hpo_runner
from r1.harness import harness_commit, import_harness
from r1.noise.screen_measure import read_data_cache, tree_sha256

try:  # POSIX only; the stage runs on deepthought, but the tests may run on a non-POSIX host.
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None  # type: ignore[assignment]

STAGE = hpo.STAGE
PLAN_SCHEMA = "r1_d3_hpo_stage_plan/v1"
PREFLIGHT_SCHEMA = "r1_d3_hpo_stage_preflight/v1"
STAGE_SCHEMA = "r1_d3_hpo_stage/v1"
SMOKE_SCHEMA = "r1_d3_hpo_smoke/v1"
COMPLETION_SCHEMA = "r1_d3_hpo_stage_completion/v1"
# Remedy B: complete only the audits a sealed stage did not reach.  The campaign scene and every
# completed audit stay byte-identical; the completion writes new files only.
COMPLETION_NODE = "tabular_mlp"
COMPLETION_CACHE_NAME = "audit-cache-completion.jsonl"
COMPLETION_SCRATCH_NAME = "scratch-completion"
COMPLETION_COTENANCY_NAME = "completion-cotenancy.log"
COMPLETION_RECEIPT_NAME = "completion.json"
COMPLETION_MANIFEST_NAME = "SHA256SUMS.completion"
COMPLETION_STOP_NAME = "COMPLETION-STOP.json"
PRESERVED_EMPTY_AUDIT_DIR = "preserved-empty-audit-dirs"
# Attempt 1 of the completion stopped before any audit (compute 195).  Its two receipts live
# outside the sealed ``run/`` tree for attempt 2, so the original 29,937-entry manifest stays exact.
# These are the only two extra files attempt 2 may carry; the note binds the same hashes and the
# directory that holds them, and the sealed run tree must no longer hold either file.
COMPLETION_ATTEMPT1_STOP_SHA256 = "2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf"
COMPLETION_ATTEMPT1_MANIFEST_SHA256 = "f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc"
MAX_WORKERS = 8
MIN_FREE_CPUS = 10
# The operator protocol (§7.2): a declared 24-CPU block, locked on deepthought.  0-23 leaves 24-39
# free for a later 16-worker audit (C1, the A4 gate, a terminal audit).  Campaigns run one thread
# each; eight concurrent jobs use eight of the block's 24 CPUs.
CPU_BLOCK = tuple(range(0, 24))
CPU_BLOCK_LABEL = "0-23"
CPU_BLOCK_SIZE = len(CPU_BLOCK)
CPU_LOCK_NAME = "cpus-0-23.lock"
THREAD_ENV = {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
              "NUMEXPR_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
OPENML_NODES = tuple(n for n in D3.NODES if n.startswith("openml_"))
# The engineering smoke uses the declared smoke instances and two engineering-only audit blocks
# (6311-6320, 6321-6330).  They never enter an outcome table or a production audit.
SMOKE_NODES = ("digits_mlp", "openml_breast_w")
SMOKE_AUDIT_SEEDS = {6301: tuple(range(6311, 6321)), 6302: tuple(range(6321, 6331))}
# Frozen sources: the note may restate these, but a restated value never overrides the frozen constant.
PREDECL_SHA256 = "259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af"
ANALYSIS_SHA256 = "e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb"
# The audit phase standardises Y by the D.3a sigma_node.  Its only source is the pinned D28
# summary (r1.c3.d3_analysis.NOISE_SOURCE_*), cross-checked against the frozen G2 constants file.
# dataset.noise_table()'s default is the 22 Oct E1 summary and has no openml_climate row; calling it
# with no argument stopped the first HPO-REF production launch before the first audit (compute 179).
D3_CONSTANTS_PATH = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
D3_CONSTANTS_SHA256 = "4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93"
# Revision 7 section 7.2 e1 audit basis on deepthought ("a difference is a STOP").  The campaign
# worker uses the same four package versions; Python 3.13.15 differs from Ada's 3.11.12 exactly as
# §7.2(4) already discloses.
AUDIT_PINS = {"python": "3.13.15", "numpy": "2.4.4", "pandas": "3.0.3", "scipy": "1.17.1",
              "scikit-learn": "1.8.0"}
WORKER_PINS = {"numpy": "2.4.4", "pandas": "3.0.3", "scipy": "1.17.1", "scikit-learn": "1.8.0"}
NOTE_REQUIRED = (
    "stage", "label", "phase", "approved", "signed_by", "predeclaration",
    "predeclaration_sha256", "paper_commit", "harness_commit", "analysis_sha256",
    "launcher_sha256", "plan_sha256", "data_cache_root", "data_cache_manifest_sha256",
    "data_cache_tree_sha256", "smac_pins_sha256", "preflight_receipt",
    "preflight_receipt_sha256", "audit_python", "worker_python", "worker_pins_sha256",
    "arms", "nodes", "instances", "W", "proposal_cap", "repetitions", "audit", "host",
    "workers", "cpu_block",
)


class StageStop(RuntimeError):
    """The stage cannot proceed; the message names the check and the observed value."""


# ---------------------------------------------------------------------------
# small file / hash / JSON helpers
# ---------------------------------------------------------------------------

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sha256_file(path: Path | str) -> str:
    return sha256_bytes(Path(path).read_bytes())


def sha256_json(obj: Any) -> str:
    return sha256_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def write_sha256sums(root: Path, *, name: str = "SHA256SUMS") -> Path:
    root = Path(root)
    manifest = root / name
    entries = {}
    for path in sorted(root.rglob("*")):
        analysis_guard.refuse_sealed(path)
        if path.is_symlink():
            raise StageStop(f"{path}: a sealed stage cannot contain a symlink")
        if path.is_file() and path != manifest:
            entries[path.relative_to(root).as_posix()] = sha256_file(path)
    manifest.write_text("".join(f"{sha}  {entry}\n" for entry, sha in sorted(entries.items())), encoding="utf-8")
    return manifest


def _git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def _repo_state(root: Path) -> dict[str, Any]:
    return {
        "code_commit": _git(root, "rev-parse", "HEAD"),
        # --untracked-files=all: an untracked production file under r1/ is not "clean".
        "code_dirty": bool(_git(root, "status", "--porcelain", "--untracked-files=all", "--", "r1").strip()),
        "docs_dirty": bool(_git(root, "status", "--porcelain", "--untracked-files=no", "--", "docs/r1", "canon").strip()),
    }


def _is_sparse_checkout(root: Path) -> bool:
    """True when the checkout has a sparse index (a partial working tree)."""
    root = Path(root)
    config = subprocess.run(["git", "-C", str(root), "config", "--bool", "core.sparseCheckout"],
                            capture_output=True, text=True)
    if config.returncode == 0 and config.stdout.strip() == "true":
        return True
    listing = subprocess.run(["git", "-C", str(root), "sparse-checkout", "list"],
                             capture_output=True, text=True)
    return listing.returncode == 0 and bool(listing.stdout.strip())


def _require_full_checkout(root: Path) -> None:
    """Attempt 2 runs only from a full (non-sparse) checkout with the two pinned audit inputs.

    The failed attempt 1 used a sparse checkout that omitted the D28 noise summary and the G2
    constants; ``_sigma_table()`` then raised only after the CPU lease.  This check is read-only.
    """
    root = Path(root)
    _require(not _is_sparse_checkout(root),
             "the completion checkout is sparse; attempt 2 needs a full non-sparse checkout")
    for rel in (D3.NOISE_SOURCE_PATH, D3_CONSTANTS_PATH):
        _require((root / rel).is_file(), f"the completion checkout lacks the pinned input {rel}")


def _changed_paths(root: Path, base: str, head: str = "HEAD") -> list[str]:
    """Files changed between ``base`` and ``head`` (committed tree, no working tree)."""
    raw = _git(root, "diff", "--name-only", f"{base}..{head}")
    return [line for line in raw.splitlines() if line.strip()]


def _docs_or_tests_only(paths: Sequence[str]) -> bool:
    return all(path.startswith("docs/") or path.startswith("r1/tests/") for path in paths)


def _require(condition: Any, message: str) -> None:
    if not condition:
        raise StageStop(message)


# ---------------------------------------------------------------------------
# stage note
# ---------------------------------------------------------------------------

def parse_note(text: str) -> dict[str, str]:
    """Read exactly one ```text key block and return its ``key: value`` fields."""
    blocks = re.findall(r"^```text[ \t]*\r?\n(.*?)^```[ \t]*$", text, re.M | re.S)
    _require(len(blocks) == 1, "the stage note must carry exactly one text key block")
    pairs = [line.split(": ", 1) for line in blocks[0].splitlines() if line.strip()]
    fields: dict[str, str] = {}
    for pair in pairs:
        _require(len(pair) == 2, f"malformed stage-note line: {pair!r}")
        key, value = pair[0].strip(), pair[1].strip()
        _require(key and key not in fields, f"duplicate or empty stage-note key: {key}")
        fields[key] = value
    missing = [key for key in NOTE_REQUIRED if key not in fields]
    _require(not missing, f"the stage note lacks fields: {missing}")
    return fields


def read_note(path: Path | str) -> tuple[dict[str, str], str, str]:
    path = Path(path)
    raw = path.read_bytes()
    return parse_note(raw.decode("utf-8")), sha256_bytes(raw), str(path)


def _is_ancestor(root: Path, ancestor: str, descendant: str) -> bool:
    return subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", ancestor, descendant],
                          capture_output=True).returncode == 0


def _note_hash(fields: Mapping[str, str], key: str) -> str:
    value = fields[key].strip()
    if value.startswith("<") and value.endswith(">"):
        return ""
    _require(re.fullmatch(r"[a-f0-9]{64}", value), f"{key} is not a sha256")
    return value


def _note_int(fields: Mapping[str, str], key: str, expected: int) -> int:
    _require(re.fullmatch(r"[0-9]+", fields[key].strip()), f"{key} is not an integer")
    value = int(fields[key])
    _require(value == expected, f"{key} is {value}, expected {expected}")
    return value


def note_approval(fields: Mapping[str, str], *, require_signed: bool) -> None:
    _require(fields["stage"] == "hpo_ref", f"note stage is {fields['stage']!r}, not hpo_ref")
    _require(fields["label"] == "EVIDENCE", "the HPO-REF note is an EVIDENCE stage")
    _require(fields["phase"] == "hpo_ref_cpu", "the HPO-REF note phase is hpo_ref_cpu")
    _require(fields["approved"] in {"true", "false"}, "approved must be true or false")
    if require_signed:
        _require(fields["approved"] == "true", "the production launcher needs approved: true")
        _require(fields["signed_by"] == "author", "the production launcher needs the author's signature")
    else:
        _require(fields["signed_by"] == "author" or fields["signed_by"].startswith("<"),
                 "a draft note has signed_by: <pending>")
    _note_int(fields, "W", D3.W)
    _note_int(fields, "proposal_cap", D3.HPO_PROPOSAL_CAP)
    _note_int(fields, "repetitions", D3.REPETITIONS)
    _note_int(fields, "workers", MAX_WORKERS)
    _require(fields["arms"] == ", ".join(D3.ARMS_HPO), "the note arms differ from D.3's HPO arms")
    _require(fields["nodes"] == ", ".join(D3.NODES), "the note nodes differ from D.3's seven T0 nodes")
    _require(fields["instances"] == "6201-6218", "the note instance block is not 6201-6218")
    _require(fields["host"] == "deepthought CPU only", "the HPO-REF stage runs on deepthought CPUs only")
    _require(fields["cpu_block"] == CPU_BLOCK_LABEL,
             f"the note cpu_block is not the declared {CPU_BLOCK_LABEL}")
    _require("K = 10" in fields["audit"] and "6701-6880" in fields["audit"],
             "the note audit block is not K = 10, 6701-6880")


# ---------------------------------------------------------------------------
# pinned inputs
# ---------------------------------------------------------------------------

def _pinned_harness(root: Path | str) -> Path:
    root = Path(root)
    observed = harness_commit(root)
    _require(observed["commit"] == hpo.HARNESS_PIN, f"harness is {observed['commit']}, pinned {hpo.HARNESS_PIN}")
    _require(not observed["dirty"], "the harness checkout is dirty")
    return root


def _node_space(node: str, harness: Path) -> tuple[Any, dict[str, str]]:
    space = hpo.load_node_space(node, harness_root=harness)
    spec = hpo_runner.load_registered_node(node, repo_root=harness)
    files, _sites, _start = hpo_runner._start_config(harness / "nodes" / node, spec, space)
    return space, files


def _start_hash(files: Mapping[str, str]) -> str:
    from r1.c3.d3.snapshots import config_sha256

    return config_sha256(dict(files))


def _cache_manifest(root: Path) -> dict[str, Any]:
    root = Path(root)
    manifest_path = root / "MANIFEST.json"
    _require(manifest_path.is_file(), f"no cache MANIFEST.json at {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    _require(manifest.get("schema") == "r1_screen_measure_data_cache/1",
             f"unexpected cache manifest schema: {manifest.get('schema')!r}")
    _require(isinstance(manifest.get("nodes"), dict), "the cache manifest has no nodes object")
    nodes = manifest["nodes"]
    _require(set(OPENML_NODES).issubset(nodes),
             "the cache manifest does not hold the five HPO-REF OpenML nodes")
    # Check every manifest entry (the D.3 cache also carries openml_wdbc) and the manifest's total tree.
    verified = read_data_cache(root, sorted(nodes))
    per_node = {node: verified["nodes"][node] for node in OPENML_NODES}
    return {"path": str(root), "manifest_sha256": sha256_file(manifest_path),
            "tree_sha256": verified["tree_sha256"], "nodes": per_node}


def _probe_python(python: Path | str) -> dict[str, Any]:
    python = Path(python)
    _require(python.is_absolute() and python.is_file() and os.access(python, os.X_OK),
             f"worker interpreter is not an executable file: {python}")
    code = (
        "import json, sys, platform\n"
        "from importlib.metadata import version, PackageNotFoundError\n"
        "d={'executable': sys.executable, 'prefix': sys.prefix, 'version': platform.python_version()}\n"
        "d['packages']={n:version(n) for n in ('numpy','scipy','scikit-learn','pandas','pyyaml')}\n"
        "print(json.dumps(d, sort_keys=True))\n"
    )
    try:
        raw = subprocess.check_output([str(python), "-c", code], text=True, stderr=subprocess.STDOUT)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise StageStop(f"the worker interpreter probe failed: {exc}") from None
    try:
        probe = json.loads(raw.strip().splitlines()[-1])
    except (ValueError, IndexError) as exc:
        raise StageStop(f"the worker interpreter probe returned no JSON: {raw[-400:]}") from exc
    _require(Path(probe["executable"]).resolve() == python.resolve(),
             f"the worker interpreter resolves to {probe['executable']}, not {python}")
    return probe


def _probe_worker_runtime(python: Path | str) -> dict[str, Any]:
    """Probe an interpreter exactly as ``r1.c3.audit.worker_runtime`` will at the audit.

    The probe resolves ``python3`` from a PATH led by the interpreter's own ``bin`` directory,
    records the full installed package list hash and the four frozen numerical versions, and
    returns the four fields the signed audit worker identity needs.
    """
    python = Path(python)
    _require(python.is_absolute() and python.is_file() and os.access(python, os.X_OK),
             f"audit interpreter is not an executable file: {python}")
    code = (
        "import hashlib, importlib.metadata as m, json, os, sys\n"
        "p={}\n"
        "for d in m.distributions():\n"
        " n=(d.metadata.get('Name') or '').lower().replace('_','-')\n"
        " if not n or n in p: raise ValueError('duplicate or missing package name')\n"
        " p[n]=d.version\n"
        "v={n:m.version(n) for n in ('scikit-learn','numpy','scipy','pandas')}\n"
        "print(json.dumps({'worker_python':sys.executable,"
        "'worker_python_realpath':os.path.realpath(sys.executable),"
        "'prefix':sys.prefix,'base_prefix':sys.base_prefix,'version':sys.version.split()[0],"
        "'versions':v,'package_list_sha256':hashlib.sha256("
        "json.dumps(p,sort_keys=True,separators=(',',':')).encode()).hexdigest()}))\n"
    )
    env = dict(os.environ)
    env["PATH"] = str(python.parent) + os.pathsep + env.get("PATH", "")
    # The audit runner starts the node command ``python3 ...`` and resolves it from
    # this PATH (``r1.c3.audit.worker_runtime``).  Probe exactly that interpreter,
    # not the possibly different ``python`` path the caller named, or the recorded
    # identity would not match the one the audit observes.
    command = shutil.which("python3", path=env["PATH"])
    _require(command is not None, f"python3 is not available beside {python}")
    _require(Path(command).parent == python.parent,
             f"python3 resolves to {command}, not beside {python}")
    try:
        raw = subprocess.check_output([command, "-B", "-c", code], env=env, text=True,
                                      stderr=subprocess.STDOUT, timeout=60)
    except (OSError, subprocess.SubprocessError) as exc:
        raise StageStop(f"the audit interpreter probe failed: {exc}") from None
    try:
        probe = json.loads(raw.strip().splitlines()[-1])
    except (ValueError, IndexError) as exc:
        raise StageStop(f"the audit interpreter probe returned no JSON: {raw[-400:]}") from exc
    _require(Path(probe["worker_python_realpath"]) == Path(probe["worker_python"]).resolve(),
             f"the audit interpreter resolves to {probe['worker_python_realpath']}, not {probe['worker_python']}")
    return {
        "worker_python": probe["worker_python"],
        "worker_prefix": probe["prefix"],
        "base_prefix": probe["base_prefix"],
        "worker_versions": probe["versions"],
        "package_list_sha256": probe["package_list_sha256"],
        "python_version": probe["version"],
    }


def _probe_audit_python(python: Path | str) -> dict[str, Any]:
    """Probe the frozen revision-7 section 7.2 e1 audit interpreter and refuse any difference."""
    observed = _probe_worker_runtime(python)
    _require(observed["worker_prefix"] != observed["base_prefix"],
             f"the audit interpreter is not a virtual environment: {python}")
    versions = {"python": observed["python_version"], **observed["worker_versions"]}
    wrong = {name: (versions.get(name), pin) for name, pin in AUDIT_PINS.items() if versions.get(name) != pin}
    _require(not wrong, f"the audit environment differs from the frozen section 7.2 e1 basis: {wrong}")
    return observed


def _probe_campaign_worker(python: Path | str) -> dict[str, Any]:
    """Probe the campaign worker and refuse any package version that differs from ``WORKER_PINS``.

    B1: every worker run that drives an HPO-REF keep/incumbent decision must run under D.3's
    package basis (revision 7 §7.2(4)), not under the separate SMAC environment.
    """
    observed = _probe_worker_runtime(python)
    wrong = {name: (observed["worker_versions"].get(name), pin) for name, pin in WORKER_PINS.items()
             if observed["worker_versions"].get(name) != pin}
    _require(not wrong, f"the campaign worker differs from the D.3 worker basis: {wrong}")
    return observed


def _same_worker(expected: Mapping[str, Any], observed: Mapping[str, Any]) -> bool:
    keys = ("worker_python", "worker_prefix", "worker_versions", "package_list_sha256")
    return all(expected.get(key) == observed.get(key) for key in keys)


def _current_worker_environment() -> dict[str, Any]:
    packages = {dist.metadata["Name"].lower().replace("_", "-"): dist.version
                for dist in distributions() if dist.metadata["Name"]}
    return {
        "worker_python": str(Path(sys.executable).with_name("python3")) if Path(sys.executable).with_name("python3").is_file()
        else str(Path(sys.executable)),
        "worker_prefix": sys.prefix,
        "worker_versions": {name: version(name) for name in ("scikit-learn", "numpy", "scipy", "pandas")},
        "package_list_sha256": sha256_json(packages),
    }


def _smac_environment() -> dict[str, Any]:
    try:
        hpo.require_smac()
    except hpo.SmacUnavailable as exc:
        raise StageStop(f"the pinned SMAC3 environment is unavailable: {exc}") from None
    installed = {name: version(name) for name in hpo.SMAC_PINS}
    _require(installed == hpo.SMAC_PINS, f"SMAC distribution versions differ from SMAC_PINS: {installed}")
    return {"version": hpo.SMAC_VERSION_REQUIRED, "pins": dict(hpo.SMAC_PINS),
            "pins_sha256": sha256_json(hpo.SMAC_PINS), "installed": installed}


def _cotenancy_snapshot() -> dict[str, Any]:
    """Other users' process count and resident memory only (no names, no command lines)."""
    try:
        raw = subprocess.check_output(["ps", "-eo", "user=,rss="], text=True, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return {"foreign_processes": None, "foreign_rss_mib": None, "captured_utc": utc_now()}
    me = getpass.getuser()
    foreign = 0
    foreign_rss_kib = 0
    for line in raw.splitlines():
        columns = line.split()
        if len(columns) < 2 or not columns[1].isdigit():
            continue
        if columns[0] != me:
            foreign += 1
            foreign_rss_kib += int(columns[1])
    return {"foreign_processes": foreign, "foreign_rss_mib": round(foreign_rss_kib / 1024.0, 1),
            "captured_utc": utc_now()}


def _append_cotenancy_at(path: Path, phase: str, campaign_id: str, workers: int) -> None:
    record = {"captured_utc": utc_now(), "phase": phase, "campaign_id": campaign_id,
              "host": socket.gethostname(), "our_workers": workers,
              "cpu_block": CPU_BLOCK_LABEL, **_cotenancy_snapshot()}
    with Path(path).open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")


def _append_cotenancy(out: Path, phase: str, campaign_id: str, workers: int) -> None:
    _append_cotenancy_at(Path(out) / "cotenancy.log", phase, campaign_id, workers)


def _apply_cpu_block() -> None:
    """Pin this process (and every child it starts) to the declared CPU block."""
    if not hasattr(os, "sched_setaffinity"):
        return
    current = set(os.sched_getaffinity(0))
    _require(set(CPU_BLOCK).issubset(current),
             f"the process affinity {sorted(current)} does not cover the declared block {CPU_BLOCK_LABEL}")
    os.sched_setaffinity(0, set(CPU_BLOCK))


def _set_thread_caps() -> None:
    for key, value in THREAD_ENV.items():
        os.environ[key] = value


def _lead_path_with_audit_python(python: Path | str) -> None:
    """Put the audit interpreter's ``bin`` first on ``PATH`` for the in-process audit runner.

    The G6 runner starts each node command as ``python3 ...`` and
    :func:`r1.c3.audit.worker_runtime` resolves that name from the *current* ``PATH``.
    The smoke runs the audit in this process, so without this the node would run under
    whichever ``python3`` the caller's shell had (the SMAC environment, in the failed
    attempt) and the recorded identity would not match the probed audit worker.
    Production already sets the same prefix on the audit subprocess environment.
    """
    bin_dir = str(Path(python).parent)
    current = os.environ.get("PATH", "")
    parts = current.split(os.pathsep) if current else []
    if not parts or Path(parts[0]) != Path(bin_dir):
        os.environ["PATH"] = bin_dir + (os.pathsep + current if current else "")


def _host_state(workers: int) -> dict[str, Any]:
    _require(type(workers) is int and 1 <= workers <= MAX_WORKERS,
             f"workers must be 1..{MAX_WORKERS}, not {workers!r}")
    _require(socket.gethostname() == "deepthought",
             f"the HPO-REF stage runs on deepthought, not {socket.gethostname()!r}")
    _require(getpass.getuser() == "dwong",
             f"the HPO-REF stage runs as dwong, not {getpass.getuser()!r}")
    cpu = os.cpu_count() or 1
    affinity = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else list(range(cpu))
    _require(CPU_BLOCK_SIZE <= len(affinity),
             f"the {CPU_BLOCK_LABEL} block needs {CPU_BLOCK_SIZE} CPUs, the process has {len(affinity)}")
    _require(set(CPU_BLOCK).issubset(set(affinity)),
             f"the process affinity {affinity} does not cover the declared block {CPU_BLOCK_LABEL}")
    _require(len(affinity) - workers >= MIN_FREE_CPUS,
             f"{workers} workers leave {len(affinity) - workers} CPUs in the block, less than the "
             f"{MIN_FREE_CPUS} the host keeps free")
    load = os.getloadavg()[0]
    mem = os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    return {"hostname": socket.gethostname(), "platform": platform.platform(),
            "cpu_count": cpu, "cpu_affinity": affinity, "cpu_block": CPU_BLOCK_LABEL,
            "cpu_block_size": CPU_BLOCK_SIZE, "load1": float(load),
            "memory_available_bytes": int(mem), "workers": workers,
            "free_cpus_after_workers": len(affinity) - workers,
            "cotenancy": _cotenancy_snapshot()}


def _output_check(out: Path, repo_root: Path) -> dict[str, Any]:
    out = Path(out)
    _require(out.is_absolute(), f"the output directory must be absolute: {out}")
    analysis_guard.refuse_sealed(out)
    _require(not out.is_relative_to(repo_root.resolve()), f"the output directory is inside the checkout: {out}")
    _require(not out.exists(), f"the output directory already exists: {out}")
    _require(out.parent.is_dir(), f"the output parent does not exist: {out.parent}")
    _require(os.access(out.parent, os.W_OK), f"the output parent is not writable: {out.parent}")
    return {"path": str(out), "parent": str(out.parent)}


@contextlib.contextmanager
def _cpu_lock(root: Path):
    """Exclusive non-blocking lease on the declared CPU block (``cpus-0-23.lock``)."""
    if fcntl is None:  # pragma: no cover - the production host is POSIX
        yield None
        return
    path = Path(root) / CPU_LOCK_NAME
    handle = path.open("a+", encoding="utf-8")
    try:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise StageStop(f"the declared CPU block {CPU_BLOCK_LABEL} is leased by another job: {path}") from exc
        handle.seek(0)
        handle.truncate()
        handle.write(json.dumps({"pid": os.getpid(), "host": socket.gethostname(),
                                 "cpu_block": CPU_BLOCK_LABEL, "acquired_utc": utc_now()},
                                sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
        yield path
    finally:
        handle.close()


# ---------------------------------------------------------------------------
# plan
# ---------------------------------------------------------------------------

def build_plan(*, repo_root: Path | str, harness: Path | str, note_path: Path | str,
               data_cache_root: Path | str, worker_python: Path | str, audit_python: Path | str,
               workers: int) -> dict[str, Any]:
    repo_root, harness = Path(repo_root), Path(harness)
    fields, _note_sha, note_file = read_note(note_path)
    _require(fields["predeclaration"] == "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md",
             "the HPO-REF note must bind frozen revision 7")
    predecl = repo_root / fields["predeclaration"]
    _require(predecl.is_file(), f"the pre-declaration is missing: {predecl}")
    predecl_sha = sha256_file(predecl)
    _require(predecl_sha == PREDECL_SHA256,
             f"the pre-declaration is {predecl_sha}, not the frozen revision 7 {PREDECL_SHA256}")
    declared_predecl = _note_hash(fields, "predeclaration_sha256")
    if declared_predecl:
        _require(predecl_sha == declared_predecl, "the pre-declaration sha256 differs from the note")

    _pinned_harness(harness)
    _require(fields["harness_commit"] == hpo.HARNESS_PIN, "the note's harness_commit differs from the reviewed pin")
    _require(fields["workers"] == str(workers), "the note's workers differ from --workers")
    _require(fields["cpu_block"] == CPU_BLOCK_LABEL,
             f"the note's cpu_block is not the reviewed {CPU_BLOCK_LABEL}")
    state = _repo_state(repo_root)
    _require(not state["code_dirty"], "the R1 code tree has uncommitted changes")
    # The note's paper_commit must name this checkout (a placeholder is allowed only in the preflight draft).
    if not (fields["paper_commit"].startswith("<") and fields["paper_commit"].endswith(">")):
        _require(fields["paper_commit"] == state["code_commit"],
                 f"the note's paper_commit {fields['paper_commit']} is not the checkout {state['code_commit']}")
    cache = _cache_manifest(data_cache_root)
    analysis_sha = sha256_file(repo_root / "r1/c3/d3_analysis.py")
    _require(analysis_sha == ANALYSIS_SHA256,
             f"d3_analysis.py is {analysis_sha}, not the frozen revision-7 section 9 {ANALYSIS_SHA256}")
    declared_analysis = _note_hash(fields, "analysis_sha256")
    if declared_analysis:
        _require(analysis_sha == declared_analysis, "d3_analysis.py differs from the note")
    worker = _probe_campaign_worker(worker_python)
    declared_worker_pins = _note_hash(fields, "worker_pins_sha256")
    if declared_worker_pins:
        _require(sha256_json(WORKER_PINS) == declared_worker_pins,
                 "WORKER_PINS differs from the note")
    audit_worker = _probe_audit_python(audit_python)
    launcher_sha = sha256_file(Path(__file__))
    declared_launcher = _note_hash(fields, "launcher_sha256")
    if declared_launcher:
        _require(launcher_sha == declared_launcher, "the HPO-REF launcher differs from the note")
    declared_cache = _note_hash(fields, "data_cache_tree_sha256")
    if declared_cache:
        _require(cache["tree_sha256"] == declared_cache, "the OpenML cache tree differs from the note")
    declared_manifest = _note_hash(fields, "data_cache_manifest_sha256")
    if declared_manifest:
        _require(cache["manifest_sha256"] == declared_manifest, "the cache manifest differs from the note")
    _require(fields["data_cache_root"] == cache["path"], "the note data_cache_root differs from --data-cache-root")
    declared_smac = _note_hash(fields, "smac_pins_sha256")
    if declared_smac:
        _require(sha256_json(hpo.SMAC_PINS) == declared_smac, "SMAC_PINS differs from the note")

    nodes: dict[str, Any] = {}
    grid = []
    for node in D3.NODES:
        space, files = _node_space(node, harness)
        start = _start_hash(files)
        nodes[node] = {"start_config_sha256": start, "space_keys": [p.name for p in space.params],
                       "data_cache_sha256": cache["nodes"].get(node)}
        for arm in D3.ARMS_HPO:
            for seed in D3.INSTANCE_SEEDS:
                for repetition in range(D3.REPETITIONS):
                    grid.append({
                        "campaign_id": D3.campaign_id(STAGE, arm, node, seed, repetition),
                        "arm": arm, "node": node, "instance_seed": int(seed), "repetition": int(repetition),
                        "start_config_sha256": start,
                        "data_cache_sha256": cache["nodes"].get(node),
                    })
    _require(len(grid) == len(D3.NODES) * len(D3.ARMS_HPO) * len(D3.INSTANCE_SEEDS) * D3.REPETITIONS,
             "the campaign grid is not the complete seven-node, two-arm, 18-instance design")
    _require(len({c["campaign_id"] for c in grid}) == len(grid), "the campaign grid has duplicate ids")
    _require(not set(D3.SMOKE_SEEDS) & {c["instance_seed"] for c in grid},
             "a smoke seed is in the HPO-REF production grid")
    _require(fields["worker_python"] == str(Path(worker_python)),
             f"the note's worker_python {fields['worker_python']} differs from {worker_python}")
    _require(fields["audit_python"] == str(Path(audit_python)),
             f"the note's audit_python {fields['audit_python']} differs from {audit_python}")
    try:
        note_field = str(Path(note_file).resolve().relative_to(repo_root.resolve()))
    except ValueError:
        note_field = note_file
    plan = {
        "schema": PLAN_SCHEMA, "stage": STAGE, "created_utc": utc_now(),
        "code_commit": state["code_commit"], "code_dirty": state["code_dirty"],
        "harness_root": str(harness), "harness_commit": hpo.HARNESS_PIN,
        "predeclaration": fields["predeclaration"], "predeclaration_sha256": predecl_sha,
        "analysis_script": "r1/c3/d3_analysis.py", "analysis_sha256": analysis_sha,
        "launcher_sha256": launcher_sha,
        "note_path": note_field,
        "arms": list(D3.ARMS_HPO), "nodes": list(D3.NODES),
        "instance_seeds": list(D3.INSTANCE_SEEDS), "repetitions": D3.REPETITIONS, "W": D3.W,
        "proposal_cap": D3.HPO_PROPOSAL_CAP, "audit_k": D3.K_AUDIT,
        "audit_seed_base": D3.AUDIT_SEED_BASE,
        "data_cache": cache, "smac": {"version": hpo.SMAC_VERSION_REQUIRED, "pins": dict(hpo.SMAC_PINS),
                                       "pins_sha256": sha256_json(hpo.SMAC_PINS)},
        "worker_python": str(Path(worker_python)), "worker": worker,
        "worker_pins": dict(WORKER_PINS), "worker_pins_sha256": sha256_json(WORKER_PINS),
        "workers": workers, "cpu_block": CPU_BLOCK_LABEL, "cpu_block_size": CPU_BLOCK_SIZE,
        "cpu_lock": CPU_LOCK_NAME, "thread_env": dict(THREAD_ENV),
        "audit_python": str(Path(audit_python)), "audit_worker": audit_worker,
        "node_inputs": nodes, "grid": grid,
        "expected": {
            "campaigns": len(grid),
            "worker_runs": len(grid) * D3.W,
            "rs_draws_max": len(D3.NODES) * len(D3.INSTANCE_SEEDS) * D3.HPO_PROPOSAL_CAP,
            "smac_asks": len(D3.NODES) * len(D3.INSTANCE_SEEDS) * D3.W,
            "audit_runs": len(grid) * D3.K_AUDIT,
        },
    }
    plan["plan_sha256"] = sha256_json(plan)
    return plan


# ---------------------------------------------------------------------------
# inert preflight
# ---------------------------------------------------------------------------

def preflight(*, repo_root: Path | str, harness: Path | str, note_path: Path | str,
              data_cache_root: Path | str, worker_python: Path | str, audit_python: Path | str,
              out: Path | str, workers: int = MAX_WORKERS) -> dict[str, Any]:
    repo_root, harness, out = Path(repo_root), Path(harness), Path(out)
    checks: list[dict[str, Any]] = []
    details: dict[str, Any] = {}

    def check(name: str, fn: Callable[[], Any]) -> None:
        try:
            value = fn()
        except StageStop as exc:
            checks.append({"name": name, "status": "FAIL", "detail": str(exc)})
        except Exception as exc:  # noqa: BLE001 - a preflight records the exact failure
            checks.append({"name": name, "status": "FAIL", "detail": f"{type(exc).__name__}: {exc}"})
        else:
            checks.append({"name": name, "status": "PASS", "detail": None})
            if value is not None:
                details[name] = value

    check("output", lambda: _output_check(out, repo_root))
    plan: dict[str, Any] = {}

    def make_plan():
        nonlocal plan
        plan = build_plan(repo_root=repo_root, harness=harness, note_path=note_path,
                          data_cache_root=data_cache_root, worker_python=worker_python,
                          audit_python=audit_python, workers=workers)
        return {"code_commit": plan["code_commit"], "harness_commit": plan["harness_commit"],
                "campaigns": len(plan["grid"]), "plan_sha256": plan["plan_sha256"]}

    check("note_and_pins", make_plan)
    if plan:
        fields, _sha, _path = read_note(note_path)
        check("note_approval", lambda: note_approval(fields, require_signed=fields["approved"] == "true"))
        check("smac_environment", lambda: details.setdefault("smac", _smac_environment()))
        check("worker_environment", lambda: details.setdefault("worker", _probe_campaign_worker(worker_python)))
        check("audit_environment", lambda: details.setdefault("audit_worker", _probe_audit_python(audit_python)))
        check("host", lambda: details.setdefault("host", _host_state(workers)))
        check("constants", lambda: _check_constants(plan))
        check("sigma_source", _sigma_source_check)
    verdict = "PASS" if all(item["status"] == "PASS" for item in checks) else "FAIL"
    receipt = {
        "schema": PREFLIGHT_SCHEMA, "stage": STAGE, "created_utc": utc_now(),
        "verdict": verdict, "inert": True, "worker_runs": 0, "manager_calls": 0,
        "code_commit": plan.get("code_commit"), "harness_commit": plan.get("harness_commit"),
        "note": _receipt_note(note_path) if plan else None,
        "plan_sha256": plan.get("plan_sha256"),
        "data_cache": plan.get("data_cache"), "smac": details.get("smac"),
        "host": details.get("host"), "worker": details.get("worker"),
        "audit_worker": details.get("audit_worker"), "sigma_source": details.get("sigma_source"),
        "expected": plan.get("expected"), "checks": checks,
    }
    out.mkdir(parents=True, exist_ok=False)
    analysis_guard.refuse_sealed(out)
    write_json(out / "plan.json", plan)
    write_json(out / "preflight.json", receipt)
    write_sha256sums(out)
    if verdict != "PASS":
        failed = [f"{c['name']}: {c['detail']}" for c in checks if c["status"] != "PASS"]
        raise StageStop("preflight FAIL: " + " | ".join(failed))
    return receipt


def _check_constants(plan: Mapping[str, Any]) -> dict[str, Any]:
    _require(len(plan["grid"]) == 252, f"the grid has {len(plan['grid'])} campaigns, not 252")
    _require(plan["expected"]["worker_runs"] == 5_040, "the expected worker-run count is not 5,040")
    _require(plan["expected"]["audit_runs"] == 2_520, "the expected audit-run count is not 2,520")
    _require(plan["expected"]["smac_asks"] == 2_520, "the expected SMAC3 ask count is not 2,520")
    _require(plan["expected"]["rs_draws_max"] == 10_080, "the RS draw cap is not 10,080")
    audit = plan.get("audit_worker") or {}
    versions = {"python": audit.get("python_version"), **(audit.get("worker_versions") or {})}
    wrong = {name: (versions.get(name), pin) for name, pin in AUDIT_PINS.items()
             if versions.get(name) != pin}
    _require(not wrong, f"the audit environment differs from the frozen section 7.2 e1 basis: {wrong}")
    worker = plan.get("worker") or {}
    worker_wrong = {name: ((worker.get("worker_versions") or {}).get(name), pin)
                    for name, pin in WORKER_PINS.items()
                    if (worker.get("worker_versions") or {}).get(name) != pin}
    _require(not worker_wrong, f"the campaign worker differs from the D.3 worker basis: {worker_wrong}")
    _require(plan.get("workers") == MAX_WORKERS and plan.get("cpu_block") == CPU_BLOCK_LABEL,
             "the plan's worker/jobs count or CPU block differs from the reviewed operator protocol")
    return {"campaigns": 252, "worker_runs": 5_040, "audit_runs": 2_520,
            "smac_asks": 2_520, "rs_draws_max": 10_080, "audit_pins": dict(AUDIT_PINS),
            "worker_pins": dict(WORKER_PINS), "cpu_block": CPU_BLOCK_LABEL}


# ---------------------------------------------------------------------------
# production launcher
# ---------------------------------------------------------------------------

def _sigma_table() -> dict[str, float]:
    """The D.3a sigma_node of every node from the pinned D28 summary, never a helper default.

    The table must cover all seven D3 nodes (the 22 Oct E1 default does not) and reproduce the frozen
    G2 constants bit for bit.  A mismatch is a STOP, not a substituted value.
    """
    from r1.c3.dataset import noise_table
    from r1.harness import REPO

    summary = REPO / D3.NOISE_SOURCE_PATH
    analysis_guard.refuse_sealed(summary)
    if hashlib.sha256(summary.read_bytes()).hexdigest() != D3.NOISE_SOURCE_SHA256:
        raise StageStop("the noise summary's sha256 differs from the pinned D28 noise source")
    table = noise_table(summary)
    missing = [node for node in D3.NODES if node not in table]
    if missing:
        raise StageStop(f"the pinned D28 noise summary lacks the D.3 nodes {missing}")
    sigma = {node: float(table[node]["sigma_node"]) for node in D3.NODES}
    constants_path = REPO / D3_CONSTANTS_PATH
    analysis_guard.refuse_sealed(constants_path)
    if hashlib.sha256(constants_path.read_bytes()).hexdigest() != D3_CONSTANTS_SHA256:
        raise StageStop("the frozen G2 constants file's sha256 differs from the pinned constants file")
    frozen = json.loads(constants_path.read_text(encoding="utf-8"))["nodes"]
    wrong = {node: (sigma[node], frozen[node]["sigma_node"]) for node in D3.NODES
             if float(frozen[node]["sigma_node"]).hex() != sigma[node].hex()}
    if wrong:
        raise StageStop(f"sigma_node does not reproduce the frozen D.3a values: {wrong}")
    return sigma


def _sigma_source_check() -> dict[str, Any]:
    """Inert preflight check: the sigma table is complete and reproduces the frozen D.3a values."""
    sigma = _sigma_table()
    return {"noise_source_path": D3.NOISE_SOURCE_PATH, "noise_source_sha256": D3.NOISE_SOURCE_SHA256,
            "constants_path": D3_CONSTANTS_PATH, "constants_sha256": D3_CONSTANTS_SHA256,
            "sigma_node": {node: sigma[node] for node in D3.NODES}}


def _campaign_job(payload: Mapping[str, Any]) -> dict[str, Any]:
    os.environ["AR_HARNESS_ROOT"] = str(payload["harness_root"])
    _set_thread_caps()
    cotenancy_root = Path(payload["cotenancy_root"])
    _append_cotenancy(cotenancy_root, "campaign_start", str(payload["campaign_id"]), int(payload["jobs"]))
    try:
        path = hpo_runner.run_cpu_campaign(
            str(payload["arm"]), str(payload["node"]), int(payload["instance_seed"]), int(payload["repetition"]),
            Path(payload["output_root"]), expected_start_sha256=str(payload["start_config_sha256"]),
            data_cache_root=payload.get("data_cache_root"), data_cache_sha256=payload.get("data_cache_sha256"),
            worker_python=Path(payload["worker_python"]),
        )
    finally:
        _append_cotenancy(cotenancy_root, "campaign_end", str(payload["campaign_id"]), int(payload["jobs"]))
    return {"campaign_id": payload["campaign_id"], "path": str(path)}


def _default_campaign_runner(payload: Mapping[str, Any]) -> dict[str, Any]:
    return _campaign_job(payload)


def _resolve_note(plan: Mapping[str, Any], note_path: Path | str | None = None) -> Path:
    """The signed note: an explicit ``--note`` override, else the plan's bound path."""
    path = Path(note_path) if note_path is not None else Path(plan["note_path"])
    if path.is_absolute():
        return path
    return Path(__file__).resolve().parents[3] / path


def _receipt_note(note_path: Path) -> dict[str, Any]:
    fields, _sha, path = read_note(note_path)
    return {"path": path, "approved": fields["approved"] == "true",
            "signed_by": fields["signed_by"]}


def _verify_signed(plan: Mapping[str, Any], preflight_receipt: Mapping[str, Any], stage_dir: Path,
                   note_path: Path | str | None = None) -> dict[str, str]:
    note_path = _resolve_note(plan, note_path)
    fields, note_sha, _ = read_note(note_path)
    note_approval(fields, require_signed=True)
    _require(fields["plan_sha256"] == plan["plan_sha256"], "the note's plan_sha256 differs from plan.json")
    _require(preflight_receipt.get("verdict") == "PASS", "the bound preflight did not PASS")
    _require(preflight_receipt.get("inert") is True and preflight_receipt.get("worker_runs") == 0,
             "the bound preflight is not inert")
    _require(preflight_receipt.get("manager_calls") == 0, "the bound preflight made a manager call")
    _require(preflight_receipt.get("plan_sha256") == plan["plan_sha256"], "the preflight plan hash differs")
    receipt_sha = sha256_file(stage_dir / "preflight.json")
    declared_receipt = _note_hash(fields, "preflight_receipt_sha256")
    _require(declared_receipt == receipt_sha, "the note's preflight_receipt_sha256 differs from the receipt")
    _require(fields["preflight_receipt"] == str(stage_dir / "preflight.json"),
             "the note's preflight_receipt path differs from the stage directory")
    _require(fields["paper_commit"] == plan["code_commit"], "the note's paper_commit differs from the plan")
    _require(sha256_file(Path(__file__)) == plan["launcher_sha256"], "the launcher differs from the plan")
    _require(fields["launcher_sha256"] == plan["launcher_sha256"], "the note's launcher_sha256 differs from the plan")
    _require(fields["analysis_sha256"] == plan["analysis_sha256"], "the note's analysis_sha256 differs from the plan")
    _require(plan["analysis_sha256"] == ANALYSIS_SHA256,
             "the plan's analysis is not the frozen revision-7 section 9 script")
    _require(fields["predeclaration_sha256"] == plan["predeclaration_sha256"],
             "the note's predeclaration_sha256 differs from the plan")
    _require(plan["predeclaration_sha256"] == PREDECL_SHA256,
             "the plan's pre-declaration is not frozen revision 7")
    _require(fields["data_cache_tree_sha256"] == plan["data_cache"]["tree_sha256"],
             "the note's data_cache_tree_sha256 differs from the plan")
    _require(fields["data_cache_manifest_sha256"] == plan["data_cache"]["manifest_sha256"],
             "the note's data_cache_manifest_sha256 differs from the plan")
    _require(fields["smac_pins_sha256"] == plan["smac"]["pins_sha256"], "SMAC_PINS differs from the plan")
    _require(fields["worker_python"] == plan["worker_python"],
             "the note's worker_python differs from the plan")
    _require(fields["audit_python"] == plan["audit_python"],
             "the note's audit_python differs from the plan")
    _require(plan.get("audit_worker") == preflight_receipt.get("audit_worker"),
             "the plan's audit worker differs from the receipt")
    observed_audit = _probe_audit_python(plan["audit_python"])
    _require(_same_worker(plan["audit_worker"], observed_audit),
             "the audit interpreter or packages changed since the preflight")
    observed_worker = _probe_campaign_worker(Path(plan["worker_python"]))
    _require(_same_worker(preflight_receipt.get("worker") or {}, observed_worker),
             "the campaign worker interpreter or packages changed since the preflight")
    _require(_same_worker(plan.get("worker") or {}, observed_worker),
             "the campaign worker differs from the plan")
    # M2: the launch re-checks the host, the declared CPU block and the lease before any campaign.
    _host_state(int(plan["workers"]))
    root = Path(__file__).resolve().parents[3]
    state = _repo_state(root)
    _require(not state["code_dirty"], "the launch checkout has uncommitted or untracked R1 code")
    _require(_is_ancestor(root, plan["code_commit"], "HEAD"),
             "the note's paper_commit is not an ancestor of the launch checkout")
    changed = _changed_paths(root, plan["code_commit"], "HEAD")
    _require(_docs_or_tests_only(changed),
             f"the launch checkout changes code since paper_commit: {changed}")
    return fields

def _subprocess_audit(plan: Mapping[str, Any], out: Path, campaign: Mapping[str, Any],
                      campaign_dir: Path, sigma: float, *,
                      cache_path: Path | str | None = None,
                      scratch_root: Path | str | None = None) -> dict[str, Any]:
    """Run one campaign's G6 audit under the frozen section 7.2 e1 interpreter (a separate process).

    ``cache_path`` and ``scratch_root`` let the remedy-B completion use fresh paths so the sealed
    attempt's cache, scratch tree and manifest stay byte-identical.
    """
    audit = plan["audit_worker"]
    campaign_id = str(campaign["campaign_id"])
    cache = Path(cache_path) if cache_path is not None else out / "audit-cache.jsonl"
    scratch = (Path(scratch_root) if scratch_root is not None else out / "scratch") / campaign_id
    cmd = [
        str(audit["worker_python"]), "-m", "r1.c3.d3.hpo_audit_exec",
        "--campaign-dir", str(campaign_dir),
        "--out", str(out / "audits" / campaign_id),
        "--sigma", repr(float(sigma)),
        "--scratch", str(scratch),
        "--cache", str(cache),
        "--expected-worker", json.dumps(audit, sort_keys=True),
    ]
    if str(campaign["node"]).startswith("openml_"):
        cmd.extend(["--data-cache-root", str(plan["data_cache"]["path"]),
                    "--data-cache-sha256", str(campaign["data_cache_sha256"])])
    env = dict(os.environ)
    env.update(THREAD_ENV)
    env["PATH"] = str(Path(audit["worker_python"]).parent) + os.pathsep + env.get("PATH", "")
    repo_root = str(Path(__file__).resolve().parents[3])
    env["PYTHONPATH"] = repo_root + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["AR_HARNESS_ROOT"] = str(plan["harness_root"])
    started = time.perf_counter()
    proc = subprocess.run(cmd, cwd=repo_root, env=env, capture_output=True, text=True)
    elapsed = time.perf_counter() - started
    if proc.returncode != 0:
        audit_dir = out / "audits" / campaign_id
        audit_dir.mkdir(parents=True, exist_ok=True)
        failure = {
            "schema": "r1_d3_hpo_audit_subprocess_failure/v1",
            "campaign_id": campaign_id, "returncode": int(proc.returncode),
            "elapsed_seconds": round(elapsed, 6),
            "cache": str(cache), "scratch": str(scratch),
            "campaign_dir": str(campaign_dir), "command": cmd,
            "stdout_tail": proc.stdout[-4000:], "stderr_tail": proc.stderr[-8000:],
            "captured_utc": utc_now(),
        }
        write_json(audit_dir / "probe_failure.json", failure)
        raise StageStop(f"{campaign_id}: the section 7.2 audit subprocess failed rc={proc.returncode} "
                        f"after {elapsed:.3f}s; the cause is preserved in "
                        f"{audit_dir / 'probe_failure.json'}: {proc.stderr[-800:]}")
    return json.loads((out / "audits" / campaign_id / "outcome_row.json").read_text(encoding="utf-8"))


def run_stage(stage_dir: Path | str, *, jobs: int = 1,
              note_path: Path | str | None = None,
              campaign_runner: Callable[[Mapping[str, Any]], dict[str, Any]] | None = None,
              audit_runner: Callable[..., dict[str, Any]] | None = None) -> dict[str, Any]:
    """Run every campaign and audit once.  The caller must bind an author-signed note first."""
    stage_dir = Path(stage_dir)
    _require(1 <= jobs <= MAX_WORKERS, f"jobs must be 1..{MAX_WORKERS}")
    _apply_cpu_block()
    _set_thread_caps()
    plan = json.loads((stage_dir / "plan.json").read_text(encoding="utf-8"))
    receipt = json.loads((stage_dir / "preflight.json").read_text(encoding="utf-8"))
    _require(plan.get("workers") == jobs,
             f"--jobs {jobs} differs from the preflighted workers {plan.get('workers')}")
    fields = _verify_signed(plan, receipt, stage_dir, note_path)
    _require(fields.get("workers", str(jobs)) == str(jobs), "the note's workers differ from --jobs")
    with _cpu_lock(stage_dir.parent):
        return _run_stage_locked(stage_dir, plan, receipt, jobs=jobs, note_path=note_path,
                                 campaign_runner=campaign_runner, audit_runner=audit_runner)


def _run_stage_locked(stage_dir: Path, plan: Mapping[str, Any], receipt: Mapping[str, Any], *,
                      jobs: int, note_path: Path | str | None,
                      campaign_runner: Callable[[Mapping[str, Any]], dict[str, Any]] | None,
                      audit_runner: Callable[..., dict[str, Any]] | None) -> dict[str, Any]:
    out = stage_dir / "run"
    _require(not out.exists(), f"the production output already exists: {out}")
    analysis_guard.refuse_sealed(out)
    out.mkdir(parents=True)
    inputs = out / "inputs"
    inputs.mkdir()
    note_file = _resolve_note(plan, note_path)
    for name, path in (("plan.json", stage_dir / "plan.json"),
                       ("preflight.json", stage_dir / "preflight.json"),
                       ("note.md", note_file)):
        (inputs / name).write_bytes(path.read_bytes())
    (out / "campaigns").mkdir()
    (out / "audits").mkdir()
    (out / "scratch").mkdir()
    (out / "cotenancy.log").write_text("", encoding="utf-8")
    started = utc_now()
    records: list[dict[str, Any]] = []
    runner_call = campaign_runner or _default_campaign_runner
    payloads = []
    for campaign in plan["grid"]:
        payload = dict(campaign)
        payload.update({"harness_root": plan["harness_root"], "worker_python": plan["worker_python"],
                        "data_cache_root": plan["data_cache"]["path"] if campaign["node"].startswith("openml_") else None,
                        "output_root": str(out / "campaigns" / campaign["campaign_id"]),
                        "cotenancy_root": str(out), "jobs": jobs})
        payloads.append(payload)
    try:
        if jobs == 1 or campaign_runner is not None:
            for payload in payloads:
                _append_cotenancy(out, "campaign_start", str(payload["campaign_id"]), jobs)
                try:
                    records.append(runner_call(payload))
                finally:
                    _append_cotenancy(out, "campaign_end", str(payload["campaign_id"]), jobs)
        else:
            from concurrent.futures import ProcessPoolExecutor

            with ProcessPoolExecutor(max_workers=jobs) as pool:
                for record in pool.map(_campaign_job, payloads):
                    records.append(record)
        failed = 0
        total = 0
        worker_seconds = 0.0
        for record in records:
            charged = json.loads((Path(record["path"]) / "charged_runs.json").read_text(encoding="utf-8"))
            successes = sum(1 for run in charged if run.get("success") is True)
            failures = sum(1 for run in charged if run.get("success") is False)
            record["worker_successes"] = successes
            record["worker_failures"] = failures
            record["worker_seconds"] = round(sum(float(run.get("seconds") or 0.0) for run in charged), 6)
            total += len(charged)
            failed += failures
            worker_seconds += float(record["worker_seconds"])
            if successes == 0:
                raise StageStop(f"{record['campaign_id']}: no successful worker run; the table is not built")
        (out / "campaigns.json").write_text(json.dumps(records, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        rate = (failed / total) if total else 0.0
        if rate > 0.1853:
            raise StageStop(f"the pooled worker-failure rate is {rate:.4%} ({failed}/{total}), above 18.53%")
        rows = []
        sigma = _sigma_table()
        for campaign, record in zip(plan["grid"], records):
            campaign_dir = Path(record["path"])
            campaign_id = str(campaign["campaign_id"])
            _append_cotenancy(out, "audit_start", campaign_id, jobs)
            try:
                if audit_runner is not None:
                    row = audit_runner(campaign_dir, out / "audits" / campaign_id,
                                       sigma_node=sigma[campaign["node"]],
                                       scratch=out / "scratch" / campaign_id,
                                       data_cache_root=plan["data_cache"]["path"]
                                       if campaign["node"].startswith("openml_") else None,
                                       data_cache_sha256=campaign["data_cache_sha256"],
                                       expected_audit_worker=receipt["audit_worker"])
                else:
                    row = _subprocess_audit(plan, out, campaign, campaign_dir, sigma[campaign["node"]])
            finally:
                _append_cotenancy(out, "audit_end", campaign_id, jobs)
            rows.append(row)
        table = hpo.build_table(rows, predeclaration_sha256=plan["predeclaration_sha256"],
                                sigma_node=sigma, repetitions=plan["repetitions"])
        write_json(out / "outcome_table.json", table)
        stage = {
            "schema": STAGE_SCHEMA, "stage": STAGE, "started_utc": started, "finished_utc": utc_now(),
            "code_commit": plan["code_commit"], "harness_commit": plan["harness_commit"],
            "note_sha256": sha256_file(note_file), "plan_sha256": plan["plan_sha256"],
            "preflight_sha256": sha256_file(stage_dir / "preflight.json"),
            "campaigns": len(records), "audits": len(rows),
            "worker_successes": total - failed, "failed_worker_runs": failed, "worker_runs": total,
            "worker_seconds": round(worker_seconds, 6),
            "worker_hours": round(worker_seconds / 3600.0, 6),
            "pooled_failure_rate": rate,
            "proposals": sum(int(r["proposals"]) for r in rows),
            "manager_calls": 0,
            "jobs": jobs, "workers": plan.get("workers"), "cpu_block": plan.get("cpu_block"),
            "cotenancy_sha256": sha256_file(out / "cotenancy.log"),
            "outcome_table_sha256": sha256_file(out / "outcome_table.json"),
            "status": "complete",
        }
        write_json(out / "stage.json", stage)
        write_sha256sums(out)
        return stage
    except Exception as exc:
        stop = {"schema": STAGE_SCHEMA, "stage": STAGE, "started_utc": started, "stopped_utc": utc_now(),
                "error": f"{type(exc).__name__}: {exc}", "status": "STOP", "records": len(records),
                "note_sha256": sha256_file(note_file), "plan_sha256": plan.get("plan_sha256")}
        write_json(out / "STOP.json", stop)
        try:
            write_sha256sums(out)
        except Exception:  # noqa: BLE001 - preserve the scene even if the seal is incomplete
            pass
        raise

# ---------------------------------------------------------------------------
# remedy B: audit-completion of a sealed stage
# ---------------------------------------------------------------------------

def _manifest_entries(manifest: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    for line in Path(manifest).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("  ", 1)
        _require(len(parts) == 2 and re.fullmatch(r"[a-f0-9]{64}", parts[0]),
                 f"{manifest}: malformed manifest line {line!r}")
        name, digest = parts[1], parts[0]
        name_path = Path(name)
        _require(name and not name_path.is_absolute() and ".." not in name_path.parts,
                 f"{manifest}: manifest entry escapes the sealed root: {name!r}")
        _require(name not in entries, f"{manifest}: duplicate manifest entry {name!r}")
        entries[name] = digest
    return entries


def _verify_manifest(root: Path | str, manifest: Path | str, *, allow_extra: bool) -> dict[str, Any]:
    """Verify a sha256sum manifest without touching the tree; return counts and the exact failures."""
    root, manifest = Path(root), Path(manifest)
    entries = _manifest_entries(manifest)
    missing: list[str] = []
    changed: list[str] = []
    for name, digest in entries.items():
        path = root / name
        if not path.is_file() or path.is_symlink():
            missing.append(name)
        elif sha256_file(path) != digest:
            changed.append(name)
    extra: list[str] = []
    if not allow_extra:
        listed = set(entries)
        for path in root.rglob("*"):
            if path.is_file() and path != manifest:
                name = path.relative_to(root).as_posix()
                if name not in listed:
                    extra.append(name)
    _require(not missing, f"{manifest}: {len(missing)} sealed file(s) are missing, first {missing[:5]}")
    _require(not changed, f"{manifest}: {len(changed)} sealed file(s) changed, first {changed[:5]}")
    _require(not extra, f"{manifest}: {len(extra)} unexpected file(s) in the sealed tree, first {extra[:5]}")
    return {"manifest": str(manifest), "entries": len(entries), "missing": missing,
            "changed": changed, "extra": extra}


def _audit_dir_files(path: Path) -> list[Path]:
    if not path.is_dir():
        return []
    return [item for item in path.rglob("*") if item.is_file()]


def _preserved_attempt_files(path: Path | str) -> dict[str, str]:
    """Verify the preserved attempt-1 receipts: exactly the two known files, exact hashes.

    Attempt 2 carries no third extra file.  The directory is a sibling of the sealed ``run/``,
    never inside it, so no entry of the original manifest changes.
    """
    path = Path(path).expanduser().resolve()
    _require(path.is_dir(), f"the preserved attempt directory is missing: {path}")
    items = list(path.rglob("*"))
    _require(not any(item.is_symlink() for item in items),
             "the preserved attempt directory contains a symlink")
    _require(all(item.is_file() for item in items),
             "the preserved attempt directory must hold only the two receipt files")
    files = sorted(item.relative_to(path).as_posix() for item in items)
    expected = sorted([COMPLETION_STOP_NAME, COMPLETION_MANIFEST_NAME])
    _require(files == expected,
             f"the preserved attempt directory must hold exactly {expected}, found {files}")
    stop_sha = sha256_file(path / COMPLETION_STOP_NAME)
    manifest_sha = sha256_file(path / COMPLETION_MANIFEST_NAME)
    _require(stop_sha == COMPLETION_ATTEMPT1_STOP_SHA256,
             f"the preserved {COMPLETION_STOP_NAME} is {stop_sha}, not the attempt-1 hash")
    _require(manifest_sha == COMPLETION_ATTEMPT1_MANIFEST_SHA256,
             f"the preserved {COMPLETION_MANIFEST_NAME} is {manifest_sha}, not the attempt-1 hash")
    return {"dir": str(path), "stop_sha256": stop_sha, "manifest_sha256": manifest_sha}


def _completion_scene(stage_dir: Path | str, plan: Mapping[str, Any], *,
                      verify_manifest: bool = True,
                      allow_extra: bool = False,
                      preserved_attempt: Path | str | None = None) -> dict[str, Any]:
    """Check the sealed attempt-2 scene and return the exact 36-audit completion set.

    The campaign scene and the 216 completed audits must be byte-identical to the sealed manifest;
    the only admissible missing audits are the whole ``tabular_mlp`` node.  Any other missing audit,
    any existing file in a missing audit directory, or any completed audit byte difference is a STOP.

    For attempt 2, the two receipts of the stopped attempt 1 must be outside ``run/`` and verified
    against the exact attempt-1 hashes; no other extra file is admissible.
    """
    stage_dir = Path(stage_dir)
    run = stage_dir / "run"
    _require(stage_dir.is_dir() and run.is_dir(), f"the sealed stage is missing: {stage_dir}")
    preserved = (_preserved_attempt_files(preserved_attempt)
                 if preserved_attempt is not None else None)
    if preserved is not None:
        preserved_dir = Path(preserved["dir"])
        _require(preserved_dir.is_relative_to(stage_dir.resolve()) and
                 not preserved_dir.is_relative_to(run.resolve()),
                 "the preserved attempt directory must be inside the stage but outside run/")
    declared_plan_sha = plan.get("plan_sha256")
    plan_body = dict(plan)
    plan_body.pop("plan_sha256", None)
    _require(declared_plan_sha == sha256_json(plan_body),
             "the sealed plan's plan_sha256 does not hash the sealed plan")
    for name in ("plan.json", "preflight.json"):
        _require((stage_dir / name).is_file(), f"the sealed stage lacks {name}")
    _require((run / "STOP.json").is_file(), "the completion target has no sealed STOP.json")
    stop = json.loads((run / "STOP.json").read_text(encoding="utf-8"))
    _require(stop.get("status") == "STOP", "the completion target is not a STOP scene")
    for name in ("outcome_table.json", "stage.json", COMPLETION_RECEIPT_NAME,
                 COMPLETION_STOP_NAME, COMPLETION_MANIFEST_NAME):
        _require(not (run / name).exists(), f"the completion target already carries {name}")
    manifest = run / "SHA256SUMS"
    _require(manifest.is_file(), "the sealed scene has no SHA256SUMS")
    manifest_info = (_verify_manifest(run, manifest, allow_extra=allow_extra)
                     if verify_manifest else {"manifest": str(manifest), "entries": None,
                                              "missing": [], "changed": [], "extra": []})
    campaigns_path = run / "campaigns.json"
    _require(campaigns_path.is_file(), "the sealed scene has no campaigns.json")
    campaigns = json.loads(campaigns_path.read_text(encoding="utf-8"))
    _require(isinstance(campaigns, list), "campaigns.json is not a list")
    grid = list(plan["grid"])
    _require(len(grid) == 252, f"the plan grid is {len(grid)}, not 252")
    _require(len(campaigns) == 252, f"campaigns.json has {len(campaigns)} records, not 252")
    by_id = {str(record["campaign_id"]): record for record in campaigns}
    _require(len(by_id) == 252 and set(by_id) == {str(c["campaign_id"]) for c in grid},
             "campaigns.json and the plan grid name different campaigns")
    audits_root = run / "audits"
    _require(audits_root.is_dir(), "the sealed scene has no audits directory")
    audit_dirs = {path.name for path in audits_root.iterdir() if path.is_dir()}
    _require(audit_dirs <= {str(c["campaign_id"]) for c in grid},
             "the audits directory holds a directory outside the plan grid")
    completed: list[str] = []
    missing: list[str] = []
    empty_dirs: list[str] = []
    for campaign in grid:
        cid = str(campaign["campaign_id"])
        record = by_id[cid]
        campaign_path = Path(record["path"])
        _require(campaign_path.is_dir(), f"{cid}: the sealed campaign directory is missing")
        _require(campaign_path.resolve().is_relative_to((run / "campaigns").resolve()),
                 f"{cid}: the sealed campaign path is outside the stage: {campaign_path}")
        _require((campaign_path / "charged_runs.json").is_file(),
                 f"{cid}: the sealed campaign has no charged_runs.json")
        audit_dir = audits_root / cid
        if campaign["node"] == COMPLETION_NODE:
            files = _audit_dir_files(audit_dir)
            _require(not files, f"{cid}: the missing audit directory already holds {len(files)} file(s)")
            if audit_dir.is_dir():
                empty_dirs.append(cid)
            missing.append(cid)
        else:
            _require(audit_dir.is_dir(), f"{cid}: a completed audit directory is missing")
            for name in ("outcome_row.json", "g7_audit.json", "SHA256SUMS"):
                _require((audit_dir / name).is_file(), f"{cid}: the completed audit lacks {name}")
            completed.append(cid)
    _require(len(completed) == 216, f"{len(completed)} completed audits, not the sealed 216")
    _require(len(missing) == 36, f"{len(missing)} missing audits, not the expected 36")
    _require(all(str(c["node"]) == COMPLETION_NODE for c in grid
                 if str(c["campaign_id"]) in set(missing)),
             "a missing audit is outside tabular_mlp")
    return {
        "stage_dir": str(stage_dir),
        "sealed_plan_sha256": sha256_file(stage_dir / "plan.json"),
        "sealed_preflight_sha256": sha256_file(stage_dir / "preflight.json"),
        "sealed_manifest_sha256": sha256_file(manifest),
        "sealed_stop_sha256": sha256_file(run / "STOP.json"),
        "campaigns_json_sha256": sha256_file(campaigns_path),
        "manifest_entries": manifest_info["entries"],
        "campaigns": len(campaigns),
        "completed_audits": len(completed),
        "missing_audits": len(missing),
        "missing_campaign_ids": missing,
        "empty_audit_dirs": empty_dirs,
        "preserved_attempt": preserved,
    }


def check_completion(stage_dir: Path | str,
                     preserved_attempt: Path | str | None = None,
                     note_path: Path | str | None = None) -> dict[str, Any]:
    """Read-only check of a sealed stage's completion set; writes nothing.

    It exercises the repository inputs the audit phase reads as well as the sealed scene, so a
    checkout that lacks the D28 noise summary or the G2 constants fails before any CPU lease.
    With ``--note`` it also runs the signed-note check (pins, full checkout, host state) that
    ``complete-audits`` performs before taking the CPU lease.
    """
    stage_dir = Path(stage_dir).expanduser().resolve()
    _require((stage_dir / "plan.json").is_file(), f"the sealed stage lacks plan.json: {stage_dir}")
    _require((stage_dir / "preflight.json").is_file(), f"the sealed stage lacks preflight.json: {stage_dir}")
    plan = json.loads((stage_dir / "plan.json").read_text(encoding="utf-8"))
    preflight = json.loads((stage_dir / "preflight.json").read_text(encoding="utf-8"))
    _require(preflight.get("verdict") == "PASS", "the sealed preflight did not PASS")
    _require(preflight.get("plan_sha256") == plan.get("plan_sha256"),
             "the sealed preflight plan hash differs")
    note_sha: str | None = None
    if note_path is not None:
        _, note_sha = _verify_completion_note(plan, preflight, stage_dir, note_path)
    sigma = _sigma_table()
    code_hashes = _completion_code_hashes()
    scene = _completion_scene(stage_dir, plan, preserved_attempt=preserved_attempt)
    return {"check": "audit-completion", "stage_dir": str(stage_dir),
            "plan_sha256": plan.get("plan_sha256"), "note_sha256": note_sha,
            "sigma_source": {node: sigma[node] for node in D3.NODES},
            "code_hashes": code_hashes,
            "scene": scene}


def _verify_completion_note(plan: Mapping[str, Any], preflight: Mapping[str, Any],
                            stage_dir: Path, note_path: Path | str | None) -> tuple[dict[str, str], str]:
    """The remedy-B note binds the sealed plan/preflight and the new completion launcher.

    The completion does not re-run the campaign stage, so it uses the sealed stage's plan and
    preflight as data.  Its note must therefore bind those two hashes unchanged and add the new
    code commit and launcher hash plus the completion scope.
    """
    note_path = _resolve_note(plan, note_path)
    fields, note_sha, _ = read_note(note_path)
    note_approval(fields, require_signed=True)
    for key in ("completion_of", "completion_seal_sha256", "completion_stop_sha256",
                "completion_nodes", "completion_audits"):
        _require(key in fields, f"the completion note lacks {key}")
    _require(fields["plan_sha256"] == plan["plan_sha256"], "the note's plan_sha256 differs from the sealed plan")
    _require(preflight.get("verdict") == "PASS", "the sealed preflight did not PASS")
    _require(preflight.get("inert") is True and preflight.get("worker_runs") == 0,
             "the sealed preflight is not inert")
    _require(preflight.get("manager_calls") == 0, "the sealed preflight made a manager call")
    _require(preflight.get("plan_sha256") == plan["plan_sha256"], "the sealed preflight plan hash differs")
    _require(plan.get("audit_worker") == preflight.get("audit_worker"),
             "the sealed plan's audit worker differs from the receipt")
    receipt_sha = sha256_file(stage_dir / "preflight.json")
    _require(fields["preflight_receipt_sha256"] == receipt_sha,
             "the note's preflight_receipt_sha256 differs from the sealed receipt")
    _require(fields["preflight_receipt"] == str(stage_dir / "preflight.json"),
             "the note's preflight_receipt path differs from the sealed stage directory")
    _require(Path(fields["completion_of"]).resolve() == stage_dir.resolve(),
             "the note's completion_of differs from --stage-dir")
    _require(fields["completion_seal_sha256"] == sha256_file(stage_dir / "run" / "SHA256SUMS"),
             "the note's completion_seal_sha256 differs from the sealed manifest")
    _require(fields["completion_stop_sha256"] == sha256_file(stage_dir / "run" / "STOP.json"),
             "the note's completion_stop_sha256 differs from the sealed STOP")
    _note_int(fields, "completion_audits", 36)
    _require(fields["completion_nodes"] == COMPLETION_NODE,
             f"the note's completion node is not {COMPLETION_NODE}")
    _require(fields["analysis_sha256"] == plan["analysis_sha256"],
             "the note's analysis_sha256 differs from the sealed plan")
    _require(plan["analysis_sha256"] == ANALYSIS_SHA256,
             "the sealed plan's analysis is not the frozen revision-7 section 9 script")
    _require(fields["predeclaration_sha256"] == plan["predeclaration_sha256"],
             "the note's predeclaration_sha256 differs from the sealed plan")
    _require(plan["predeclaration_sha256"] == PREDECL_SHA256,
             "the sealed plan's pre-declaration is not frozen revision 7")
    _require(plan["harness_commit"] == hpo.HARNESS_PIN,
             "the sealed plan's harness is not the reviewed pin")
    _require(fields["data_cache_tree_sha256"] == plan["data_cache"]["tree_sha256"],
             "the note's data_cache_tree_sha256 differs from the sealed plan")
    _require(fields["data_cache_manifest_sha256"] == plan["data_cache"]["manifest_sha256"],
             "the note's data_cache_manifest_sha256 differs from the sealed plan")
    _require(fields["smac_pins_sha256"] == plan["smac"]["pins_sha256"],
             "the note's smac_pins_sha256 differs from the sealed plan")
    _require(fields["audit_python"] == plan["audit_python"],
             "the note's audit_python differs from the sealed plan")
    _require(fields["worker_python"] == plan["worker_python"],
             "the note's worker_python differs from the sealed plan")
    _require(fields["harness_commit"] == plan["harness_commit"],
             "the note's harness_commit differs from the sealed plan")
    _require(fields["launcher_sha256"] == sha256_file(Path(__file__)),
             "the note's launcher_sha256 differs from this completion launcher")
    _require(fields["launcher_sha256"] != plan["launcher_sha256"],
             "the completion note did not bind a new launcher")
    root = Path(__file__).resolve().parents[3]
    attempt = fields.get("completion_attempt", "1")
    _require(attempt in {"1", "2"}, f"the completion attempt is {attempt!r}, not 1 or 2")
    if attempt == "2":
        _require(fields.get("checkout_mode") == "full",
                 "the attempt-2 completion note must bind checkout_mode: full")
        _require_full_checkout(root)
        for key in ("completion_preserved_attempt_dir", "completion_attempt1_stop_sha256",
                    "completion_attempt1_manifest_sha256"):
            _require(key in fields, f"the attempt-2 completion note lacks {key}")
        preserved_dir = Path(fields["completion_preserved_attempt_dir"])
        _require(preserved_dir.is_absolute(),
                 "the note's completion_preserved_attempt_dir must be an absolute path")
        preserved = _preserved_attempt_files(preserved_dir)
        _require(preserved["stop_sha256"] == fields["completion_attempt1_stop_sha256"],
                 "the note's completion_attempt1_stop_sha256 differs from the preserved receipt")
        _require(preserved["manifest_sha256"] == fields["completion_attempt1_manifest_sha256"],
                 "the note's completion_attempt1_manifest_sha256 differs from the preserved receipt")
        _require(fields["completion_attempt1_stop_sha256"] == COMPLETION_ATTEMPT1_STOP_SHA256,
                 "the note does not bind the attempt-1 COMPLETION-STOP.json hash")
        _require(fields["completion_attempt1_manifest_sha256"] == COMPLETION_ATTEMPT1_MANIFEST_SHA256,
                 "the note does not bind the attempt-1 SHA256SUMS.completion hash")
    state = _repo_state(root)
    _require(not state["code_dirty"], "the completion checkout has uncommitted or untracked R1 code")
    _require(fields["paper_commit"] == state["code_commit"],
             f"the note's paper_commit differs from the completion checkout {state['code_commit']}")
    # Remedy B is an audit-only completion: the only production code that may differ from the
    # sealed stage's paper commit is the two files this remedy reviewed (probe diagnostics and the
    # completion command).  Tests and docs may differ; any other code change is a STOP.
    _require(_is_ancestor(root, plan["code_commit"], fields["paper_commit"]),
             "the completion checkout is not descended from the sealed stage's paper commit")
    code_changed = [path for path in _changed_paths(root, plan["code_commit"], fields["paper_commit"])
                    if not path.startswith("docs/") and not path.startswith("r1/tests/")]
    _require(set(code_changed) <= {"r1/c3/audit.py", "r1/c3/d3/hpo_stage.py"},
             f"the completion checkout changes unauthorised production code: {code_changed}")
    _pinned_harness(plan["harness_root"])
    observed_audit = _probe_audit_python(plan["audit_python"])
    _require(_same_worker(plan["audit_worker"], observed_audit),
             "the audit interpreter or packages changed since the sealed preflight")
    observed_worker = _probe_campaign_worker(Path(plan["worker_python"]))
    _require(_same_worker(preflight.get("worker") or {}, observed_worker),
             "the campaign worker interpreter or packages changed since the sealed preflight")
    _host_state(int(plan["workers"]))
    return fields, note_sha


def _read_outcome_row(run: Path, campaign_id: str) -> dict[str, Any]:
    path = run / "audits" / campaign_id / "outcome_row.json"
    _require(path.is_file(), f"{campaign_id}: the audit did not write outcome_row.json")
    row = json.loads(path.read_text(encoding="utf-8"))
    _require(isinstance(row, dict) and row.get("campaign_id") == campaign_id,
             f"{campaign_id}: outcome_row.json names a different campaign")
    return row


def _completion_code_hashes() -> dict[str, str]:
    """Hashes of the code paths the completion itself executes (all also pinned by paper_commit)."""
    root = Path(__file__).resolve().parents[3]
    return {
        "r1/c3/d3/hpo_stage.py": sha256_file(Path(__file__)),
        "r1/c3/audit.py": sha256_file(root / "r1/c3/audit.py"),
        "r1/c3/d3/hpo_audit_exec.py": sha256_file(root / "r1/c3/d3/hpo_audit_exec.py"),
        "r1/c3/d3/hpo_runner.py": sha256_file(root / "r1/c3/d3/hpo_runner.py"),
    }


def complete_audits(stage_dir: Path | str, *, jobs: int = 1,
                    note_path: Path | str | None = None,
                    audit_runner: Callable[..., dict[str, Any]] | None = None) -> dict[str, Any]:
    """Complete exactly the missing tabular_mlp audits of a sealed HPO-REF stage (remedy B)."""
    stage_dir = Path(stage_dir).expanduser().resolve()
    _require(1 <= jobs <= MAX_WORKERS, f"jobs must be 1..{MAX_WORKERS}")
    _require(note_path is not None,
             "complete-audits needs --note (the remedy-B completion note); "
             "the sealed plan names the prior production note, not a completion note")
    _require((stage_dir / "plan.json").is_file(), f"the sealed stage lacks plan.json: {stage_dir}")
    _require((stage_dir / "preflight.json").is_file(), f"the sealed stage lacks preflight.json: {stage_dir}")
    plan = json.loads((stage_dir / "plan.json").read_text(encoding="utf-8"))
    preflight = json.loads((stage_dir / "preflight.json").read_text(encoding="utf-8"))
    _require(plan.get("stage") == STAGE and plan.get("schema") == PLAN_SCHEMA,
             "the completion target is not an HPO-REF stage plan")
    fields, note_sha = _verify_completion_note(plan, preflight, stage_dir, note_path)
    _require(fields.get("workers", str(jobs)) == str(jobs), "the note's workers differ from --jobs")
    preserved_attempt = fields.get("completion_preserved_attempt_dir")
    # Exercise the repository inputs the audit phase reads before taking the CPU lease; a sparse
    # checkout that lacks the D28 summary used to fail only after the lease (compute 195).
    sigma = _sigma_table()
    _apply_cpu_block()
    _set_thread_caps()
    scene = _completion_scene(stage_dir, plan, preserved_attempt=preserved_attempt)
    with _cpu_lock(stage_dir.parent):
        return _complete_audits_locked(stage_dir, plan, preflight, fields, note_sha,
                                       jobs=jobs, audit_runner=audit_runner,
                                       expected_scene=scene, sigma_table=sigma,
                                       preserved_attempt=preserved_attempt)


def _complete_audits_locked(stage_dir: Path, plan: Mapping[str, Any], preflight: Mapping[str, Any],
                            fields: Mapping[str, str], note_sha: str, *,
                            jobs: int,
                            audit_runner: Callable[..., dict[str, Any]] | None,
                            expected_scene: Mapping[str, Any],
                            sigma_table: Mapping[str, float] | None = None,
                            preserved_attempt: Path | str | None = None) -> dict[str, Any]:
    run = stage_dir / "run"
    scene = _completion_scene(stage_dir, plan, preserved_attempt=preserved_attempt)
    for key in ("sealed_plan_sha256", "sealed_preflight_sha256", "sealed_stop_sha256",
                "campaigns_json_sha256", "sealed_manifest_sha256", "completed_audits",
                "missing_audits", "empty_audit_dirs", "missing_campaign_ids"):
        _require(scene[key] == expected_scene[key],
                 f"the sealed scene changed between the check and the lease: {key}")
    for name in (COMPLETION_CACHE_NAME, COMPLETION_SCRATCH_NAME, COMPLETION_COTENANCY_NAME):
        _require(not (run / name).exists(), f"a previous completion already wrote {name}")
    missing = list(scene["missing_campaign_ids"])
    grid = list(plan["grid"])
    by_id = {str(c["campaign_id"]): c for c in grid}
    records = {str(r["campaign_id"]): r for r in
               json.loads((run / "campaigns.json").read_text(encoding="utf-8"))}
    _require(set(missing) <= set(by_id), "a missing audit is outside the plan grid")
    preserved: dict[str, str] = {}
    new_receipts: list[dict[str, Any]] = []
    started = utc_now()
    try:
        sigma = sigma_table if sigma_table is not None else _sigma_table()
        for cid in missing:
            audit_dir = run / "audits" / cid
            if audit_dir.is_dir():
                _require(not _audit_dir_files(audit_dir),
                         f"{cid}: the empty audit directory holds files before completion")
                target = run / PRESERVED_EMPTY_AUDIT_DIR / f"{cid}-empty-probe"
                _require(not target.exists(), f"{cid}: the preservation target already exists: {target}")
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(audit_dir), str(target))
                preserved[cid] = target.relative_to(run).as_posix()
        cache = run / COMPLETION_CACHE_NAME
        scratch_root = run / COMPLETION_SCRATCH_NAME
        cotenancy = run / COMPLETION_COTENANCY_NAME
        cotenancy.write_text("", encoding="utf-8")
        for cid in missing:
            campaign = by_id[cid]
            campaign_dir = Path(records[cid]["path"])
            audit_dir = run / "audits" / cid
            _append_cotenancy_at(cotenancy, "audit_start", cid, jobs)
            t0 = time.perf_counter()
            if audit_runner is not None:
                row = audit_runner(campaign_dir, audit_dir,
                                   sigma_node=sigma[campaign["node"]],
                                   scratch=scratch_root / cid,
                                   cache=cache,
                                   data_cache_root=plan["data_cache"]["path"]
                                   if str(campaign["node"]).startswith("openml_") else None,
                                   data_cache_sha256=campaign["data_cache_sha256"],
                                   expected_audit_worker=preflight["audit_worker"])
            else:
                row = _subprocess_audit(plan, run, campaign, campaign_dir, sigma[campaign["node"]],
                                        cache_path=cache, scratch_root=scratch_root)
            elapsed = time.perf_counter() - t0
            _append_cotenancy_at(cotenancy, "audit_end", cid, jobs)
            _require(isinstance(row, dict) and row.get("campaign_id") == cid,
                     f"{cid}: the audit returned a different campaign")
            row = _read_outcome_row(run, cid)
            new_receipts.append({
                "campaign_id": cid,
                "seconds": round(elapsed, 6),
                "outcome_row_sha256": sha256_file(audit_dir / "outcome_row.json"),
                "audit_sha256sums_sha256": sha256_file(audit_dir / "SHA256SUMS"),
            })
        rows = [_read_outcome_row(run, str(c["campaign_id"])) for c in grid]
        table = hpo.build_table(rows, predeclaration_sha256=plan["predeclaration_sha256"],
                                sigma_node=sigma, repetitions=plan["repetitions"])
        # The original manifest file itself must be unchanged, and every entry it lists must still
        # verify byte-for-byte; the new completion files are additional only.
        _require(sha256_file(run / "SHA256SUMS") == scene["sealed_manifest_sha256"],
                 "the sealed SHA256SUMS file changed during the completion")
        recheck = _verify_manifest(run, run / "SHA256SUMS", allow_extra=True)
        sealed_note = run / "inputs" / "note.md"
        _require(sealed_note.is_file(), "the sealed stage has no inputs/note.md")
        write_json(run / "outcome_table.json", table)
        totals = {"worker_runs": 0, "worker_successes": 0, "worker_failures": 0, "worker_seconds": 0.0}
        for record in records.values():
            charged = json.loads((Path(record["path"]) / "charged_runs.json").read_text(encoding="utf-8"))
            totals["worker_runs"] += len(charged)
            totals["worker_successes"] += sum(1 for item in charged if item.get("success") is True)
            totals["worker_failures"] += sum(1 for item in charged if item.get("success") is False)
            totals["worker_seconds"] += float(record.get("worker_seconds") or 0.0)
        completion = {
            "schema": COMPLETION_SCHEMA, "stage": STAGE, "mode": "audit-completion",
            "completion_of": str(stage_dir), "started_utc": started, "finished_utc": utc_now(),
            "code_commit": fields.get("paper_commit"), "sealed_plan_code_commit": plan["code_commit"],
            "harness_commit": plan["harness_commit"],
            "launcher_sha256": sha256_file(Path(__file__)), "note_sha256": note_sha,
            "code_hashes": _completion_code_hashes(),
            "sealed_plan_sha256": scene["sealed_plan_sha256"],
            "sealed_preflight_sha256": scene["sealed_preflight_sha256"],
            "sealed_manifest_sha256": scene["sealed_manifest_sha256"],
            "sealed_manifest_entries": scene["manifest_entries"],
            "sealed_note_sha256": sha256_file(sealed_note),
            "sealed_stop_sha256": scene["sealed_stop_sha256"],
            "completion_attempt": fields.get("completion_attempt", "1"),
            "checkout_mode": fields.get("checkout_mode"),
            "preserved_attempt": scene["preserved_attempt"],
            "sigma_node": {node: sigma[node] for node in D3.NODES},
            "manifest_reverified_after": (not recheck["missing"] and not recheck["changed"]),
            "campaigns": len(records), "existing_audits": scene["completed_audits"],
            "completed_audits": len(new_receipts), "audit_parallelism": 1,
            "completed_campaign_ids": missing,
            "preserved_empty_audit_dirs": preserved,
            "completion_cache": COMPLETION_CACHE_NAME,
            "completion_cache_sha256": sha256_file(cache),
            "completion_cotenancy": COMPLETION_COTENANCY_NAME,
            "completion_cotenancy_sha256": sha256_file(cotenancy),
            "new_audit_receipts": new_receipts,
            "outcome_table_sha256": sha256_file(run / "outcome_table.json"),
            "status": "complete",
        }
        write_json(run / COMPLETION_RECEIPT_NAME, completion)
        stage = {
            "schema": STAGE_SCHEMA, "stage": STAGE, "mode": "audit-completion",
            "started_utc": started, "finished_utc": utc_now(),
            "completion_of": str(stage_dir), "code_commit": fields.get("paper_commit"),
            "sealed_plan_code_commit": plan["code_commit"],
            "harness_commit": plan["harness_commit"], "note_sha256": note_sha,
            "code_hashes": _completion_code_hashes(),
            "plan_sha256": plan["plan_sha256"],
            "preflight_sha256": sha256_file(stage_dir / "preflight.json"),
            "sealed_manifest_sha256": scene["sealed_manifest_sha256"],
            "sealed_manifest_entries": scene["manifest_entries"],
            "sealed_note_sha256": sha256_file(sealed_note),
            "sealed_stop_sha256": scene["sealed_stop_sha256"],
            "completion_attempt": fields.get("completion_attempt", "1"),
            "checkout_mode": fields.get("checkout_mode"),
            "preserved_attempt": scene["preserved_attempt"],
            "sigma_node": {node: sigma[node] for node in D3.NODES},
            "campaigns": len(records), "audits": len(rows),
            "existing_audits": scene["completed_audits"],
            "completed_audits": len(new_receipts), "audit_parallelism": 1,
            **totals,
            "pooled_failure_rate": (totals["worker_failures"] / totals["worker_runs"]
                                    if totals["worker_runs"] else 0.0),
            "proposals": sum(int(row.get("proposals") or 0) for row in rows),
            "manager_calls": 0, "jobs": jobs, "workers": plan.get("workers"),
            "cpu_block": plan.get("cpu_block"),
            "cotenancy_sha256": sha256_file(cotenancy),
            "outcome_table_sha256": sha256_file(run / "outcome_table.json"),
            "completion_receipt_sha256": sha256_file(run / COMPLETION_RECEIPT_NAME),
            "status": "complete",
        }
        write_json(run / "stage.json", stage)
        write_sha256sums(run, name=COMPLETION_MANIFEST_NAME)
        return stage
    except Exception as exc:
        stop = {
            "schema": COMPLETION_SCHEMA, "stage": STAGE, "mode": "audit-completion",
            "completion_of": str(stage_dir), "started_utc": started, "stopped_utc": utc_now(),
            "error": f"{type(exc).__name__}: {exc}", "status": "STOP",
            "completed_audits": len(new_receipts),
            "remaining_campaign_ids": missing[len(new_receipts):],
            "preserved_empty_audit_dirs": preserved,
            "note_sha256": note_sha, "plan_sha256": plan.get("plan_sha256"),
            "sealed_manifest_sha256": scene["sealed_manifest_sha256"],
        }
        write_json(run / COMPLETION_STOP_NAME, stop)
        try:
            write_sha256sums(run, name=COMPLETION_MANIFEST_NAME)
        except Exception:  # noqa: BLE001 - preserve the scene even if the seal is incomplete
            pass
        raise

# ---------------------------------------------------------------------------
# engineering smoke (M1): the real worker and audit path on the smoke instances
# ---------------------------------------------------------------------------

def engineering_smoke(*, repo_root: Path | str, harness: Path | str, data_cache_root: Path | str,
                      worker_python: Path | str, audit_python: Path | str, out: Path | str,
                      campaign_runner: Callable[[Mapping[str, Any]], dict[str, Any]] | None = None,
                      audit_runner: Callable[..., list[Any]] | None = None) -> dict[str, Any]:
    """Run the real campaign and audit path on seeds 6301-6302; no production instance or table.

    This is ENGINEERING_ONLY.  It exercises the exact production envelope (same worker
    interpreter, thread caps, CPU block, cache staging, campaign unit and §7.2 audit runner),
    records per-campaign worker successes and failure classes, and measures the CPU-hour
    projection that the stage note must carry.  It writes no outcome table.
    """
    repo_root, harness, out = Path(repo_root), Path(harness), Path(out)
    _apply_cpu_block()
    _set_thread_caps()
    worker = _probe_campaign_worker(worker_python)
    audit_worker = _probe_audit_python(audit_python)
    # The smoke runs G6 in this process; its ``python3`` must resolve to the probed audit worker.
    _lead_path_with_audit_python(audit_python)
    _host_state(MAX_WORKERS)
    cache = _cache_manifest(data_cache_root)
    _output_check(out, repo_root)
    with _cpu_lock(out.parent):
        out.mkdir(parents=True, exist_ok=False)
        analysis_guard.refuse_sealed(out)
        (out / "cotenancy.log").write_text("", encoding="utf-8")
        started = utc_now()
        grid = []
        for node in SMOKE_NODES:
            for arm in D3.ARMS_HPO:
                for seed in D3.SMOKE_SEEDS:
                    grid.append({"campaign_id": D3.campaign_id(STAGE, arm, node, seed, 0),
                                 "arm": arm, "node": node, "instance_seed": int(seed),
                                 "repetition": 0, "start_config_sha256": None,
                                 "data_cache_sha256": cache["nodes"].get(node)})
        records: list[dict[str, Any]] = []
        failures: list[str] = []
        for campaign in grid:
            cid = str(campaign["campaign_id"])
            node = str(campaign["node"])
            payload = dict(campaign)
            payload.update({"harness_root": str(harness), "worker_python": str(worker_python),
                            "data_cache_root": str(data_cache_root) if node.startswith("openml_") else None,
                            "output_root": str(out / "campaigns" / cid)})
            _append_cotenancy(out, "campaign_start", cid, 1)
            child_start = resource.getrusage(resource.RUSAGE_CHILDREN)
            wall_start = time.perf_counter()
            try:
                if campaign_runner is not None:
                    result = campaign_runner(payload)
                    campaign_dir = Path(result["path"])
                else:
                    campaign_dir = hpo_runner.run_cpu_campaign(
                        str(campaign["arm"]), node, int(campaign["instance_seed"]), 0,
                        Path(payload["output_root"]), expected_start_sha256=_start_hash(
                            hpo_runner._start_config(harness / "nodes" / node,
                                                     hpo_runner.load_registered_node(node, repo_root=harness),
                                                     hpo.load_node_space(node, harness_root=harness))[0]),
                        data_cache_root=payload.get("data_cache_root"),
                        data_cache_sha256=campaign["data_cache_sha256"],
                        worker_python=Path(worker_python), engineering=True)
            except Exception as exc:  # noqa: BLE001 - the smoke records the exact failure
                failures.append(f"{cid}: campaign {type(exc).__name__}: {exc}")
                records.append({"campaign_id": cid, "status": "STOP", "error": str(exc)})
                continue
            finally:
                wall_seconds = time.perf_counter() - wall_start
                child_end = resource.getrusage(resource.RUSAGE_CHILDREN)
                _append_cotenancy(out, "campaign_end", cid, 1)
            charged = json.loads((campaign_dir / "charged_runs.json").read_text(encoding="utf-8"))
            successes = sum(1 for run in charged if run.get("success") is True)
            failures_n = sum(1 for run in charged if run.get("success") is False)
            audit_seeds = SMOKE_AUDIT_SEEDS[int(campaign["instance_seed"])]
            audit_start = time.perf_counter()
            _append_cotenancy(out, "audit_start", cid, 1)
            audit_error = None
            audit_runs = 0
            try:
                if audit_runner is not None:
                    observed = audit_runner(campaign_dir, out / "audits" / cid,
                                            seeds=audit_seeds, node=node,
                                            expected_audit_worker=audit_worker)
                    audit_runs = len(observed)
                else:
                    final = json.loads((campaign_dir / "snapshots" / "final.json").read_text(encoding="utf-8"))
                    stage_cache = hpo_runner._cache_stager(node, payload.get("data_cache_root"),
                                                           campaign["data_cache_sha256"])
                    scratch = out / "scratch" / cid
                    scratch.mkdir(parents=True, exist_ok=True)
                    runner = g6.harness_runner(scratch, prepare_cache=stage_cache,
                                               expected_worker=audit_worker)
                    observed = runner(node, dict(final["incumbent_config"]), list(audit_seeds))
                    audit_runs = len(observed)
                    if audit_runs != len(audit_seeds):
                        raise StageStop(f"{cid}: the audit returned {audit_runs} of {len(audit_seeds)} seeds")
                    for run in observed:
                        if not math.isfinite(float(run.metric)):
                            raise StageStop(f"{cid}: the audit returned a non-finite metric")
            except Exception as exc:  # noqa: BLE001 - a smoke failure is reported, not hidden
                audit_error = f"{type(exc).__name__}: {exc}"
                failures.append(f"{cid}: audit {audit_error}")
            finally:
                audit_seconds = time.perf_counter() - audit_start
                _append_cotenancy(out, "audit_end", cid, 1)
            record = {
                "campaign_id": cid, "arm": campaign["arm"], "node": node,
                "instance_seed": int(campaign["instance_seed"]),
                "status": "STOP" if audit_error else "PASS",
                "worker_runs": len(charged), "worker_successes": successes,
                "worker_failures": failures_n,
                "worker_failure_classes": _failure_classes(charged),
                "worker_seconds": round(sum(float(r.get("seconds") or 0.0) for r in charged), 6),
                "campaign_child_cpu_seconds": round(
                    (child_end.ru_utime + child_end.ru_stime)
                    - (child_start.ru_utime + child_start.ru_stime), 6),
                "campaign_wall_seconds": round(wall_seconds, 6),
                "audit_seeds": list(audit_seeds), "audit_runs": audit_runs,
                "audit_seconds": round(audit_seconds, 6), "audit_error": audit_error,
            }
            records.append(record)
        campaign_seconds = [float(r["worker_seconds"]) for r in records if r.get("status") != "STOP"]
        audit_seconds_all = [float(r["audit_seconds"]) for r in records
                             if r.get("audit_error") is None and "audit_seconds" in r]
        mean_campaign = (sum(campaign_seconds) / len(campaign_seconds)) if campaign_seconds else None
        mean_audit = (sum(audit_seconds_all) / len(audit_seconds_all)) if audit_seconds_all else None
        projection = {
            "campaigns": 252,
            "mean_campaign_worker_seconds": mean_campaign,
            "projected_campaign_worker_hours": round(mean_campaign * 252 / 3600.0, 4)
            if mean_campaign is not None else None,
            "mean_campaign_audit_seconds": mean_audit,
            "projected_audit_hours": round(mean_audit * 252 / 3600.0, 4) if mean_audit is not None else None,
            "projected_total_hours": round((mean_campaign + (mean_audit or 0.0)) * 252 / 3600.0, 4)
            if mean_campaign is not None else None,
            "audit_seed_runs_upper_bound": 252 * (len(D3.BUDGET_POINTS) + D3.W + 1) * D3.K_AUDIT,
        }
        smoke = {
            "schema": SMOKE_SCHEMA, "stage": STAGE, "engineering_only": True,
            "started_utc": started, "finished_utc": utc_now(),
            "code_commit": _repo_state(repo_root)["code_commit"],
            "harness_commit": hpo.HARNESS_PIN,
            "worker": worker, "audit_worker": audit_worker,
            "worker_pins": dict(WORKER_PINS), "cpu_block": CPU_BLOCK_LABEL,
            "thread_env": dict(THREAD_ENV), "campaigns": records, "projection": projection,
            "failures": failures, "status": "PASS" if not failures else "STOP",
        }
        write_json(out / "smoke.json", smoke)
        write_sha256sums(out)
        if failures:
            raise StageStop("engineering smoke FAIL: " + " | ".join(failures))
        return smoke


def _failure_classes(charged: Sequence[Mapping[str, Any]]) -> dict[str, int]:
    """Count charged worker failures by the only admitted class the sealed run records."""
    classes: dict[str, int] = {}
    for run in charged:
        if run.get("success") is False:
            classes["admitted_invalid_config"] = classes.get("admitted_invalid_config", 0) + 1
    return classes


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    common.add_argument("--harness", type=Path, required=True)
    common.add_argument("--data-cache-root", type=Path, required=True)
    common.add_argument("--worker-python", type=Path, required=True)
    common.add_argument("--audit-python", type=Path, required=True)
    common.add_argument("--workers", type=int, default=MAX_WORKERS)
    pre = sub.add_parser("preflight", parents=[common], help="inert preflight; no worker or manager")
    pre.add_argument("--note", type=Path, required=True)
    pre.add_argument("--out", type=Path, required=True)
    run = sub.add_parser("run", help="run a signed stage from a PASS preflight directory")
    run.add_argument("--stage-dir", type=Path, required=True)
    run.add_argument("--jobs", type=int, default=MAX_WORKERS)
    run.add_argument("--note", type=Path, default=None,
                     help="the author-signed note (default: the plan's bound path)")
    smoke = sub.add_parser("smoke", parents=[common],
                           help="ENGINEERING_ONLY real-path smoke on seeds 6301-6302; no outcome table")
    smoke.add_argument("--out", type=Path, required=True)
    check = sub.add_parser("check-completion",
                           help="read-only check of a sealed stage's audit-completion set")
    check.add_argument("--stage-dir", type=Path, required=True)
    check.add_argument("--preserved-attempt", type=Path, default=None,
                       help="attempt-2 only: the sibling directory holding the attempt-1 receipts")
    check.add_argument("--note", type=Path, default=None,
                       help="signed attempt-2 note; when given, also run the full pre-lease note check")
    complete = sub.add_parser("complete-audits",
                               help="complete the missing tabular_mlp audits of a sealed stage (remedy B)")
    complete.add_argument("--stage-dir", type=Path, required=True)
    complete.add_argument("--jobs", type=int, default=MAX_WORKERS)
    complete.add_argument("--note", type=Path, default=None,
                          help="the author-signed remedy-B note (required)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "preflight":
            receipt = preflight(repo_root=args.repo, harness=args.harness, note_path=args.note,
                                data_cache_root=args.data_cache_root, worker_python=args.worker_python,
                                audit_python=args.audit_python, out=args.out, workers=args.workers)
            print(json.dumps({"verdict": receipt["verdict"], "plan_sha256": receipt["plan_sha256"],
                              "out": str(args.out)}, sort_keys=True))
            return 0
        if args.command == "smoke":
            receipt = engineering_smoke(repo_root=args.repo, harness=args.harness,
                                        data_cache_root=args.data_cache_root,
                                        worker_python=args.worker_python,
                                        audit_python=args.audit_python, out=args.out)
            print(json.dumps({"verdict": receipt["status"], "out": str(args.out),
                              "projection": receipt["projection"]}, sort_keys=True))
            return 0
        if args.command == "check-completion":
            print(json.dumps(check_completion(args.stage_dir,
                                              preserved_attempt=args.preserved_attempt,
                                              note_path=args.note),
                             sort_keys=True))
            return 0
        if args.command == "complete-audits":
            stage = complete_audits(args.stage_dir, jobs=args.jobs, note_path=args.note)
            print(json.dumps(stage, sort_keys=True))
            return 0
        stage = run_stage(args.stage_dir, jobs=args.jobs, note_path=args.note)
        print(json.dumps(stage, sort_keys=True))
        return 0
    except StageStop as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
