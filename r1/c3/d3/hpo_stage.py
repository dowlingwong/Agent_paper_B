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
import getpass
import hashlib
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, distributions, version
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from r1.c3 import analysis_guard, d3_analysis as D3, d3_hpo_ref as hpo
from r1.c3.d3 import audit as g6, hpo_runner
from r1.harness import harness_commit, import_harness
from r1.noise.screen_measure import read_data_cache, tree_sha256

STAGE = hpo.STAGE
PLAN_SCHEMA = "r1_d3_hpo_stage_plan/v1"
PREFLIGHT_SCHEMA = "r1_d3_hpo_stage_preflight/v1"
STAGE_SCHEMA = "r1_d3_hpo_stage/v1"
MAX_WORKERS = 16
MIN_FREE_CPUS = 10
OPENML_NODES = tuple(n for n in D3.NODES if n.startswith("openml_"))
# Frozen sources: the note may restate these, but a restated value never overrides the frozen constant.
PREDECL_SHA256 = "259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af"
ANALYSIS_SHA256 = "e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb"
# Revision 7 section 7.2 e1 audit basis on deepthought ("a difference is a STOP").
AUDIT_PINS = {"python": "3.13.15", "numpy": "2.4.4", "pandas": "3.0.3", "scipy": "1.17.1",
              "scikit-learn": "1.8.0"}
NOTE_REQUIRED = (
    "stage", "label", "phase", "approved", "signed_by", "predeclaration",
    "predeclaration_sha256", "paper_commit", "harness_commit", "analysis_sha256",
    "launcher_sha256", "data_cache_root", "data_cache_manifest_sha256",
    "data_cache_tree_sha256", "smac_pins_sha256", "preflight_receipt",
    "preflight_receipt_sha256", "audit_python", "worker_python", "arms", "nodes",
    "instances", "W", "proposal_cap", "repetitions", "audit", "host", "workers",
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


def write_sha256sums(root: Path) -> Path:
    root = Path(root)
    manifest = root / "SHA256SUMS"
    entries = {}
    for path in sorted(root.rglob("*")):
        analysis_guard.refuse_sealed(path)
        if path.is_symlink():
            raise StageStop(f"{path}: a sealed stage cannot contain a symlink")
        if path.is_file() and path != manifest:
            entries[path.relative_to(root).as_posix()] = sha256_file(path)
    manifest.write_text("".join(f"{sha}  {name}\n" for name, sha in sorted(entries.items())), encoding="utf-8")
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


def _host_state(workers: int) -> dict[str, Any]:
    _require(type(workers) is int and 1 <= workers <= MAX_WORKERS,
             f"workers must be 1..{MAX_WORKERS}, not {workers!r}")
    _require(socket.gethostname() == "deepthought",
             f"the HPO-REF stage runs on deepthought, not {socket.gethostname()!r}")
    _require(getpass.getuser() == "dwong",
             f"the HPO-REF stage runs as dwong, not {getpass.getuser()!r}")
    cpu = os.cpu_count() or 1
    _require(cpu - workers >= MIN_FREE_CPUS,
             f"{workers} workers leave {cpu - workers} CPUs, less than the {MIN_FREE_CPUS} the host keeps free")
    load = os.getloadavg()[0]
    mem = os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    return {"hostname": socket.gethostname(), "platform": platform.platform(),
            "cpu_count": cpu, "load1": float(load), "memory_available_bytes": int(mem),
            "workers": workers, "free_cpus_after_workers": cpu - workers}


def _output_check(out: Path, repo_root: Path) -> dict[str, Any]:
    out = Path(out)
    _require(out.is_absolute(), f"the output directory must be absolute: {out}")
    analysis_guard.refuse_sealed(out)
    _require(not out.is_relative_to(repo_root.resolve()), f"the output directory is inside the checkout: {out}")
    _require(not out.exists(), f"the output directory already exists: {out}")
    _require(out.parent.is_dir(), f"the output parent does not exist: {out.parent}")
    _require(os.access(out.parent, os.W_OK), f"the output parent is not writable: {out.parent}")
    return {"path": str(out), "parent": str(out.parent)}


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
        "worker_python": str(Path(worker_python)), "workers": workers,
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
        check("worker_environment", lambda: details.setdefault("worker", _probe_worker_runtime(worker_python)))
        check("audit_environment", lambda: details.setdefault("audit_worker", _probe_audit_python(audit_python)))
        check("host", lambda: details.setdefault("host", _host_state(workers)))
        check("constants", lambda: _check_constants(plan))
    verdict = "PASS" if all(item["status"] == "PASS" for item in checks) else "FAIL"
    receipt = {
        "schema": PREFLIGHT_SCHEMA, "stage": STAGE, "created_utc": utc_now(),
        "verdict": verdict, "inert": True, "worker_runs": 0, "manager_calls": 0,
        "code_commit": plan.get("code_commit"), "harness_commit": plan.get("harness_commit"),
        "note": _receipt_note(note_path) if plan else None,
        "plan_sha256": plan.get("plan_sha256"),
        "data_cache": plan.get("data_cache"), "smac": details.get("smac"),
        "host": details.get("host"), "worker": details.get("worker"),
        "audit_worker": details.get("audit_worker"),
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
    return {"campaigns": 252, "worker_runs": 5_040, "audit_runs": 2_520,
            "smac_asks": 2_520, "rs_draws_max": 10_080, "audit_pins": dict(AUDIT_PINS)}


# ---------------------------------------------------------------------------
# production launcher
# ---------------------------------------------------------------------------

def _sigma_table() -> dict[str, float]:
    from r1.c3.dataset import noise_table

    table = noise_table()
    return {node: float(table[node]["sigma_node"]) for node in D3.NODES}


def _campaign_job(payload: Mapping[str, Any]) -> dict[str, Any]:
    os.environ["AR_HARNESS_ROOT"] = str(payload["harness_root"])
    path = hpo_runner.run_cpu_campaign(
        str(payload["arm"]), str(payload["node"]), int(payload["instance_seed"]), int(payload["repetition"]),
        Path(payload["output_root"]), expected_start_sha256=str(payload["start_config_sha256"]),
        data_cache_root=payload.get("data_cache_root"), data_cache_sha256=payload.get("data_cache_sha256"),
        worker_python=Path(payload["worker_python"]),
    )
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
    observed_worker = _probe_worker_runtime(Path(plan["worker_python"]))
    _require(_same_worker(preflight_receipt.get("worker") or {}, observed_worker),
             "the campaign worker interpreter or packages changed since the preflight")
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
                      campaign_dir: Path, sigma: float) -> dict[str, Any]:
    """Run one campaign's G6 audit under the frozen section 7.2 e1 interpreter (a separate process)."""
    audit = plan["audit_worker"]
    campaign_id = str(campaign["campaign_id"])
    cmd = [
        str(audit["worker_python"]), "-m", "r1.c3.d3.hpo_audit_exec",
        "--campaign-dir", str(campaign_dir),
        "--out", str(out / "audits" / campaign_id),
        "--sigma", repr(float(sigma)),
        "--scratch", str(out / "scratch" / campaign_id),
        "--cache", str(out / "audit-cache.jsonl"),
        "--expected-worker", json.dumps(audit, sort_keys=True),
    ]
    if str(campaign["node"]).startswith("openml_"):
        cmd.extend(["--data-cache-root", str(plan["data_cache"]["path"]),
                    "--data-cache-sha256", str(campaign["data_cache_sha256"])])
    env = dict(os.environ)
    env["PATH"] = str(Path(audit["worker_python"]).parent) + os.pathsep + env.get("PATH", "")
    repo_root = str(Path(__file__).resolve().parents[3])
    env["PYTHONPATH"] = repo_root + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["AR_HARNESS_ROOT"] = str(plan["harness_root"])
    proc = subprocess.run(cmd, cwd=repo_root, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        raise StageStop(f"{campaign_id}: the section 7.2 audit subprocess failed rc={proc.returncode}: "
                        f"{proc.stderr[-800:]}")
    return json.loads((out / "audits" / campaign_id / "outcome_row.json").read_text(encoding="utf-8"))


def run_stage(stage_dir: Path | str, *, jobs: int = 1,
              note_path: Path | str | None = None,
              campaign_runner: Callable[[Mapping[str, Any]], dict[str, Any]] | None = None,
              audit_runner: Callable[..., dict[str, Any]] | None = None) -> dict[str, Any]:
    """Run every campaign and audit once.  The caller must bind an author-signed note first."""
    stage_dir = Path(stage_dir)
    plan = json.loads((stage_dir / "plan.json").read_text(encoding="utf-8"))
    receipt = json.loads((stage_dir / "preflight.json").read_text(encoding="utf-8"))
    fields = _verify_signed(plan, receipt, stage_dir, note_path)
    _require(1 <= jobs <= MAX_WORKERS, f"jobs must be 1..{MAX_WORKERS}")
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
    started = utc_now()
    records: list[dict[str, Any]] = []
    runner_call = campaign_runner or _default_campaign_runner
    payloads = []
    for campaign in plan["grid"]:
        payload = dict(campaign)
        payload.update({"harness_root": plan["harness_root"], "worker_python": plan["worker_python"],
                        "data_cache_root": plan["data_cache"]["path"] if campaign["node"].startswith("openml_") else None,
                        "output_root": str(out / "campaigns" / campaign["campaign_id"])})
        payloads.append(payload)
    try:
        if jobs == 1 or campaign_runner is not None:
            for payload in payloads:
                records.append(runner_call(payload))
        else:
            from concurrent.futures import ProcessPoolExecutor

            with ProcessPoolExecutor(max_workers=jobs) as pool:
                for record in pool.map(_campaign_job, payloads):
                    records.append(record)
        (out / "campaigns.json").write_text(json.dumps(records, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        failed = 0
        total = 0
        for record in records:
            charged = json.loads((Path(record["path"]) / "charged_runs.json").read_text(encoding="utf-8"))
            total += len(charged)
            failed += sum(1 for run in charged if run.get("success") is False)
        rate = (failed / total) if total else 0.0
        if rate > 0.1853:
            raise StageStop(f"the pooled worker-failure rate is {rate:.4%} ({failed}/{total}), above 18.53%")
        rows = []
        sigma = _sigma_table()
        for campaign, record in zip(plan["grid"], records):
            campaign_dir = Path(record["path"])
            if audit_runner is not None:
                row = audit_runner(campaign_dir, out / "audits" / campaign["campaign_id"],
                                   sigma_node=sigma[campaign["node"]],
                                   scratch=out / "scratch" / campaign["campaign_id"],
                                   data_cache_root=plan["data_cache"]["path"]
                                   if campaign["node"].startswith("openml_") else None,
                                   data_cache_sha256=campaign["data_cache_sha256"],
                                   expected_audit_worker=receipt["audit_worker"])
            else:
                row = _subprocess_audit(plan, out, campaign, campaign_dir, sigma[campaign["node"]])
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
            "failed_worker_runs": failed, "worker_runs": sum(int(r["worker_runs"]) for r in rows),
            "pooled_failure_rate": rate,
            "proposals": sum(int(r["proposals"]) for r in rows),
            "manager_calls": 0,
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
    run.add_argument("--jobs", type=int, default=1)
    run.add_argument("--note", type=Path, default=None,
                     help="the author-signed note (default: the plan's bound path)")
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
        stage = run_stage(args.stage_dir, jobs=args.jobs, note_path=args.note)
        print(json.dumps(stage, sort_keys=True))
        return 0
    except StageStop as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
