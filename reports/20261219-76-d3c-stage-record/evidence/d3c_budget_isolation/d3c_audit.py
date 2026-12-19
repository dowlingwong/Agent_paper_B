"""D.3c C6: the Y audit adapter (ENGINEERING code).

The unit is the G6 analogue for the T1 code-diff loop.  For one sealed C5
campaign it audits the start tree and the final tree on the instance's ten
joint C9 audit seeds and writes the exact C7 ``r1_d3c_y_audit/v1`` row.  The
runner is injected: the core logic is tested with a deterministic synthetic
runner, and :class:`HarnessTreeRunner` binds the reviewed harness runner for a
real host without changing the outcome contract.  Its audit run directory is
keyed by node, tree digest, the tree's campaign-specific path and seed, so two
campaigns that share a start code tree never reuse each other's run ids.

Cache key: ``(node, code_state_sha256, audit_seed)``.  Before any run the
campaign ``SHA256SUMS`` is verified (campaign.json, run.json and every sealed
file), the snapshot tree digest is re-verified, and the harness code-state hash
is recomputed from the audited tree and compared to the sealed snapshot.  A
cache row without a run sha256 is refused.  A missing or non-finite metric is a
STOP: the audit never writes a partial row.  The module opens no label, test or
evaluation value, guards every tree entry against the sealed-path rule and
refuses the engineering smoke block (C9 raises for it).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_tree as T
from r1.c3.analysis_guard import refuse_sealed

SCHEMA = O.AUDIT_SCHEMA
ROW_SCHEMA = O.AUDIT_SCHEMA
SEAL = "SHA256SUMS"
AUDIT_K = O.AUDIT_K
_HEX = "0123456789abcdef"


class D3CAuditError(ValueError):
    """A fail-closed audit refusal."""


class AuditStop(RuntimeError):
    """A STOP after the scene exists; the partial scene is preserved."""


@dataclass(frozen=True)
class Run:
    seed: int
    metric: float
    run_sha256: str
    seconds: float = 0.0
    cached: bool = False


Runner = Callable[[str, Path, Sequence[int]], Iterable[Run]]


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_json(path: Path) -> Any:
    path = Path(path)
    try:
        refuse_sealed(path)
    except RuntimeError as exc:
        raise D3CAuditError("D.3c audit refuses an r1_sealed input") from exc
    if not path.is_file() or path.is_symlink():
        raise D3CAuditError(f"D.3c audit input is absent or not a regular file: {path}")
    if path.stat().st_size > 64 * 1024 * 1024:
        raise D3CAuditError("D.3c audit input is too large")
    try:
        return json.loads(path.read_text())
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise D3CAuditError(f"cannot read D.3c audit input {path}") from exc


def _metric(value: Any, what: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        raise AuditStop(f"{what}: a non-finite or missing metric is a STOP")
    return float(value)


def _hex64(value: Any, what: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or any(c not in _HEX for c in value):
        raise D3CAuditError(f"{what} must be a lowercase sha256")
    return value


def _check_key(node: str, seed: Any) -> None:
    if node not in N.NODES:
        raise D3CAuditError(f"D.3c audit node {node!r} is outside the declared nodes")
    if type(seed) is not int or type(seed) is bool:
        raise D3CAuditError("D.3c audit seed must be an integer")
    low, high = N.INSTANCE_BLOCKS[node]
    allowed = {N.audit_seed(instance, k) for instance in range(low, high + 1) for k in range(AUDIT_K)}
    if seed not in allowed:
        raise D3CAuditError(f"D.3c audit seed {seed} is outside the C9 block for {node}")


class Cache:
    """Append-only JSONL cache keyed by ``(node, code_state_sha256, seed)``."""

    def __init__(self, path: str | Path | None = None, *, isolation_guard: Any | None = None) -> None:
        self.path = Path(path) if path is not None else None
        self.isolation_guard = isolation_guard
        if self.path is not None:
            if self.isolation_guard is not None:
                if self.path.exists():
                    self.isolation_guard.check_read(self.path)
                self.isolation_guard.check_write(self.path)
            try:
                refuse_sealed(self.path)
            except RuntimeError as exc:
                raise D3CAuditError("D.3c audit cache refuses an r1_sealed path") from exc
            if self.path.exists() and (not self.path.is_file() or self.path.is_symlink()):
                raise D3CAuditError("D.3c audit cache must be a regular file")
        self.rows: dict[tuple[str, str, int], Run] = {}
        if self.path is not None and self.path.is_file():
            try:
                lines = self.path.read_text(encoding="utf-8").splitlines()
            except OSError as exc:
                raise D3CAuditError(f"cannot read D.3c audit cache {self.path}") from exc
            for line in lines:
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise D3CAuditError("D.3c audit cache has a malformed line") from exc
                seed = row.get("seed")
                node = row.get("node")
                if type(seed) is not int or not isinstance(node, str) or node not in N.NODES:
                    raise D3CAuditError("D.3c audit cache row is malformed")
                sha = _hex64(row.get("code_state_sha256"), "cache code_state_sha256")
                run_sha = _hex64(row.get("run_sha256"), "cache run_sha256")
                seconds = row.get("seconds", 0.0)
                if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or \
                        not math.isfinite(float(seconds)) or float(seconds) < 0:
                    raise D3CAuditError("D.3c audit cache seconds is malformed")
                run = Run(seed=seed, metric=_metric(row.get("metric"), "cache"), run_sha256=run_sha,
                          seconds=float(seconds), cached=True)
                key = (node, sha, seed)
                if key in self.rows and self.rows[key].run_sha256 != run.run_sha256:
                    raise D3CAuditError(f"cache key {key} has two different run_sha256 values")
                self.rows[key] = run

    def get(self, node: str, code_state: str, seed: int) -> Run | None:
        _check_key(node, seed)
        row = self.rows.get((node, code_state, int(seed)))
        if row is None:
            return None
        return Run(seed=row.seed, metric=row.metric, run_sha256=row.run_sha256, seconds=row.seconds, cached=True)

    def put(self, node: str, code_state: str, run: Run) -> Run:
        _hex64(run.run_sha256, "run_sha256")
        _check_key(node, run.seed)
        key = (node, code_state, int(run.seed))
        if key in self.rows and (self.rows[key].run_sha256 != run.run_sha256 or
                                 self.rows[key].metric != run.metric):
            raise D3CAuditError(f"cache key {key} already carries a different run")
        self.rows[key] = run
        if self.path is not None:
            if self.isolation_guard is not None:
                self.isolation_guard.check_write(self.path)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps({"node": node, "code_state_sha256": code_state, "seed": run.seed,
                                         "metric": run.metric, "run_sha256": run.run_sha256,
                                         "seconds": run.seconds}, sort_keys=True) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
        return run


def audit_tree(node: str, tree: str | Path, code_state_sha256: str, seeds: Sequence[int], runner: Runner,
               cache: Cache | None = None) -> dict[int, Run]:
    """Audit one tree on exactly *seeds*, using the cache for every hit."""
    _hex64(code_state_sha256, "code_state_sha256")
    if any(type(seed) is not int or type(seed) is bool for seed in seeds):
        raise D3CAuditError("D.3c audit seeds must be integers")
    wanted = [int(seed) for seed in seeds]
    if len(wanted) != AUDIT_K or len(set(wanted)) != AUDIT_K:
        raise D3CAuditError(f"D.3c audit needs exactly {AUDIT_K} distinct seeds")
    if not Path(tree).is_dir():
        raise D3CAuditError(f"D.3c audit tree is absent: {tree}")
    out: dict[int, Run] = {}
    missing: list[int] = []
    for seed in wanted:
        hit = cache.get(node, code_state_sha256, seed) if cache is not None else None
        if hit is not None:
            out[seed] = hit
        else:
            missing.append(seed)
    if missing:
        rows = [row for row in runner(node, Path(tree), missing)]
        by_seed = {int(row.seed): row for row in rows}
        if len(rows) != len(missing) or sorted(by_seed) != sorted(missing):
            raise AuditStop(f"the runner returned {sorted(by_seed)} for the requested seeds {sorted(missing)}")
        for seed in missing:
            row = by_seed[seed]
            metric = _metric(row.metric, f"{node} seed {seed}")
            _hex64(row.run_sha256, f"{node} seed {seed} run_sha256")
            seconds = row.seconds if row.seconds is not None else 0.0
            if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or \
                    not math.isfinite(float(seconds)) or float(seconds) < 0:
                raise AuditStop(f"D.3c audit {node} seed {seed} has malformed seconds")
            value = Run(seed=seed, metric=metric, run_sha256=row.run_sha256,
                        seconds=float(seconds), cached=False)
            out[seed] = cache.put(node, code_state_sha256, value) if cache is not None else value
    return out


def _load_campaign(campaign_dir: Path) -> dict[str, Any]:
    path = campaign_dir / "campaign.json"
    campaign = _read_json(path)
    if not isinstance(campaign, dict) or campaign.get("schema") != O.CAMPAIGN_SCHEMA:
        raise D3CAuditError(f"{path} is not a C5/C7 campaign record")
    for key in ("arm", "node", "instance_seed", "start_config_hash", "final_config_hash", "gpu_model"):
        if key not in campaign:
            raise D3CAuditError(f"{path} misses {key}")
    _hex64(campaign["start_config_hash"], "start_config_hash")
    _hex64(campaign["final_config_hash"], "final_config_hash")
    return campaign


def _snapshot(campaign_dir: Path, role: str) -> dict[str, Any]:
    path = campaign_dir / "snapshots" / f"{role}.json"
    row = _read_json(path)
    if not isinstance(row, dict) or row.get("schema") != "r1_d3c_snapshot/v1" or row.get("role") != role:
        raise D3CAuditError(f"{path} is not a D.3c {role} snapshot")
    rel = row.get("path")
    if not isinstance(rel, str) or rel.startswith("/") or ".." in Path(rel).parts:
        raise D3CAuditError(f"{path} has an unsafe tree path")
    tree = campaign_dir / "snapshots" / rel
    if not tree.is_dir() or tree.is_symlink():
        raise D3CAuditError(f"{path} tree is absent")
    T.verify(tree, _hex64(row.get("tree_sha256"), f"{role} tree_sha256"))
    _hex64(row.get("code_state_sha256"), f"{role} code_state_sha256")
    if row.get("tree_role") != "pre_run_code":
        raise D3CAuditError(f"{path} is not a pre-run code snapshot")
    return {**row, "tree": tree}


def audit_campaign(campaign_dir: str | Path, out_dir: str | Path, *, runner: Runner,
                   code_state_hasher: Callable[[str, Path], str],
                   expected_gpu_model: str,
                   cache: Cache | None = None,
                   isolation_guard: Any | None = None) -> dict[str, Any]:
    """Audit one sealed campaign and write its C7 Y-audit row once."""
    cdir = Path(campaign_dir)
    out = Path(out_dir)
    if isolation_guard is not None:
        isolation_guard.check_read(cdir)
        isolation_guard.check_write(out)
        if cache is not None and cache.path is not None:
            if cache.path.exists():
                isolation_guard.check_read(cache.path)
            isolation_guard.check_write(cache.path)
    try:
        refuse_sealed(cdir)
    except RuntimeError as exc:
        raise D3CAuditError("D.3c audit refuses an r1_sealed campaign path") from exc
    T.verify_seal(cdir, required=("campaign.json", "run.json"))
    campaign = _load_campaign(cdir)
    node, seed = str(campaign["node"]), int(campaign["instance_seed"])
    if campaign["arm"] not in O.ARMS:
        raise D3CAuditError("D.3c campaign arm is outside A0/A2/A3/A5")
    if node not in N.NODES:
        raise D3CAuditError("D.3c campaign node is outside the declared nodes")
    start, final = _snapshot(cdir, "start"), _snapshot(cdir, "final")
    if start["code_state_sha256"] != campaign["start_config_hash"]:
        raise AuditStop("the start snapshot code state differs from the campaign start hash")
    if final["code_state_sha256"] != campaign["final_config_hash"]:
        raise AuditStop("the final snapshot code state differs from the campaign final hash")
    for role, snapshot in (("start", start), ("final", final)):
        try:
            got = code_state_hasher(node, snapshot["tree"])
        except Exception as exc:
            raise AuditStop(f"the {role} tree code-state re-hash failed: {exc}") from exc
        if got != snapshot["code_state_sha256"]:
            raise AuditStop(f"the {role} tree code-state hash differs from the sealed snapshot")
    if not isinstance(expected_gpu_model, str) or not expected_gpu_model.strip():
        raise D3CAuditError("the audit device GPU model is required")
    if campaign["gpu_model"] != expected_gpu_model:
        raise AuditStop(f"campaign GPU model {campaign['gpu_model']!r} differs from the audit device "
                        f"{expected_gpu_model!r}")
    seeds = [N.audit_seed(seed, k) for k in range(AUDIT_K)]
    try:
        refuse_sealed(out)
    except RuntimeError as exc:
        raise D3CAuditError("D.3c audit refuses an r1_sealed output path") from exc
    if out.exists() or out.is_symlink():
        raise AuditStop(f"D.3c audit output exists (no resume): {out}")
    out.mkdir(parents=True, exist_ok=False)
    try:
        if start["code_state_sha256"] == final["code_state_sha256"]:
            runs = audit_tree(node, start["tree"], start["code_state_sha256"], seeds, runner, cache)
            start_runs = final_runs = runs
            rule = "incumbent equals start"
        else:
            start_runs = audit_tree(node, start["tree"], start["code_state_sha256"], seeds, runner, cache)
            final_runs = audit_tree(node, final["tree"], final["code_state_sha256"], seeds, runner, cache)
            rule = None
        row = {
            "schema": SCHEMA, "campaign_id": O.campaign_id(str(campaign["arm"]), node, seed),
            "start_config_hash": campaign["start_config_hash"],
            "final_config_hash": campaign["final_config_hash"],
            "audit_seeds": seeds,
            "start_metrics": [start_runs[s].metric for s in seeds],
            "final_metrics": [final_runs[s].metric for s in seeds],
            "worker_seconds": math.fsum(float(start_runs[s].seconds) + float(final_runs[s].seconds) for s in seeds)
            if rule is None else math.fsum(float(start_runs[s].seconds) for s in seeds),
            "gpu_model": str(campaign["gpu_model"]),
        }
        T.write_json_once(out / "audit.json", row)
        if rule is not None:
            T.write_json_once(out / "meta.json", {"schema": "r1_d3c_audit_meta/v1", "rule": rule})
        T.seal(out, sums_name=SEAL)
        return row
    except BaseException as exc:
        stop = {"schema": "r1_d3c_audit_stop/v1", "campaign": str(cdir), "error": f"{type(exc).__name__}: {exc}"[:2000]}
        try:
            T.write_json_once(out / "STOP.json", stop)
            T.seal(out, sums_name=SEAL)
        except Exception:
            pass
        if isinstance(exc, (AuditStop, D3CAuditError)):
            raise
        raise AuditStop(f"{type(exc).__name__}: {exc}") from exc


def campaign_dirs(root: str | Path) -> list[Path]:
    """Every C5 campaign directory below *root*, in deterministic order."""
    root = Path(root)
    return sorted(path.parent for path in root.glob("*/*/*/campaign.json"))


def audit_all(campaigns_root: str | Path, out_root: str | Path, *, runner: Runner,
              code_state_hasher: Callable[[str, Path], str],
              expected_gpu_model: str,
              cache: Cache | None = None,
              isolation_guard: Any | None = None) -> list[dict[str, Any]]:
    """Audit every campaign under *root* into an absent output root (no resume)."""
    root = Path(campaigns_root)
    T.verify_seal(root, required=("launch.json",))
    out = Path(out_root)
    try:
        refuse_sealed(out)
    except RuntimeError as exc:
        raise D3CAuditError("D.3c audit refuses an r1_sealed output root") from exc
    if out.exists() or out.is_symlink():
        raise AuditStop(f"D.3c audit output root exists (no resume): {out}")
    out.mkdir(parents=True, exist_ok=False)
    rows: list[dict[str, Any]] = []
    try:
        for cdir in campaign_dirs(root):
            campaign = _load_campaign(cdir)
            target = out / str(campaign["arm"]) / str(campaign["node"]) / \
                O.instance_id(str(campaign["node"]), int(campaign["instance_seed"]))
            rows.append(audit_campaign(cdir, target, runner=runner, code_state_hasher=code_state_hasher,
                                       cache=cache, expected_gpu_model=expected_gpu_model,
                                       isolation_guard=isolation_guard))
        T.seal(out, sums_name=SEAL)
        return rows
    except BaseException as exc:
        stop = {"schema": "r1_d3c_audit_stop/v1", "campaigns_done": len(rows),
                "error": f"{type(exc).__name__}: {exc}"[:2000]}
        try:
            T.write_json_once(out / "STOP.json", stop)
            T.seal(out, sums_name=SEAL)
        except Exception:
            pass
        if isinstance(exc, (AuditStop, D3CAuditError)):
            raise
        raise AuditStop(f"{type(exc).__name__}: {exc}") from exc


@dataclass
class HarnessTreeRunner:
    """Bind the reviewed harness ``WorkingCopyRunner`` to one code tree and seed.

    ``runner_factory(spec, tree, runs_root, frozen_pin)`` and ``spec_loader``
    are injectable so the adapter is testable without the harness package.
    """

    spec_loader: Callable[[Path], Any]
    runner_factory: Callable[..., Any]
    limits: Any
    runs_root: Path
    interpreter: str = "python3"
    frozen_pin: Mapping[str, str] | None = None
    node_spec_path: Path | None = None

    def __call__(self, node: str, tree: Path, seeds: Sequence[int]) -> list[Run]:
        if self.node_spec_path is None:
            raise D3CAuditError("HarnessTreeRunner needs a node spec path")
        spec = self.spec_loader(self.node_spec_path)
        if getattr(spec, "name", None) != node:
            raise D3CAuditError(f"node spec names {getattr(spec, 'name', None)!r}, the campaign names {node!r}")
        rows: list[Run] = []
        tree_digest = T.digest(Path(tree))[0][:16]
        # Two campaigns can start from the same code tree.  The tree path is the
        # campaign-specific identity (its snapshot lives under that campaign), so
        # keying the run directory by it keeps the runs of different campaigns apart.
        tree_key = _sha(str(Path(tree).resolve()).encode())[:12]
        for seed in seeds:
            run_id = f"d3c_audit_{node}_{tree_digest}_{tree_key}_s{int(seed)}"
            run_dir = Path(self.runs_root) / run_id
            if run_dir.exists():
                raise AuditStop(f"audit run directory exists (no reuse): {run_dir}")
            pin = None if self.frozen_pin is None else dict(self.frozen_pin)
            runner = self.runner_factory(spec, Path(tree), run_dir.parent, pin)
            result = runner.run(run_id, self.limits, train_seed=int(seed), split_seed=int(seed),
                                keep_code_snapshot=False, interpreter=self.interpreter)
            outcome = getattr(result, "outcome", None)
            if outcome is None or getattr(outcome, "kind", None) != "ok":
                raise AuditStop(f"D.3c audit {node} seed {seed} did not return an ok outcome")
            value = getattr(outcome, "value", None)
            record = Path(getattr(result, "run_dir", run_dir)) / "run_record.json"
            if not record.is_file():
                raise AuditStop(f"D.3c audit {node} seed {seed} has no run_record.json")
            rows.append(Run(seed=int(seed), metric=_metric(value, f"{node} seed {seed}"),
                            run_sha256=_sha(record.read_bytes()),
                            seconds=float(getattr(result, "elapsed", 0.0) or 0.0)))
        return rows
