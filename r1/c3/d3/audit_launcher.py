"""Stage and execute the production D.3a terminal audit (local/20261130-21)."""
from __future__ import annotations

import argparse
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from dataclasses import dataclass
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import time

from r1.c3 import d3_analysis as design
from r1.c3.analysis_guard import refuse_sealed
from r1.c3.d3 import audit as g6
from r1.c3.d3.campaign_chunk import CHUNK_SCHEMA
from r1.c3.d3.evidence_accounting import check_retry_ledger
from r1.c3.d3.snapshots import config_sha256, sha256_json
from r1.c3.d3.summary import COMPLETE_ENDED_ON
from r1.harness import REPO

RUN_ID = "d3a-prod-20261128-a"
CAMPAIGN_PAPER = "421559da246170f3dcc53a815f5151b58821d6fb"
CAMPAIGN_NOTE = "docs/r1/authorizations/d3a_20261129.md"
CAMPAIGN_NOTE_SHA = "80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a"
PREDECL = "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md"
PREDECL_SHA = "259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af"
MANIFEST = "docs/r1/reports/d3a_launch_binding_20261129/manifest.json"
MANIFEST_SHA = "2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577"
ADDENDUM = "docs/r1/authorizations/d3a_audit_20261130.md"
ADDENDUM_ROW = "R1-D3A-TERMINAL-AUDIT"
P11_PINS = {
    "r1/c3/d3_analysis.py": "e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb",
    "r1/tests/test_d3_analysis.py": "704b599d17fa7241e75324f4a179cf09aae5ec280fcdda4f39dc7746c43f5229",
}
REVIEW = "docs/r1/reviews/D3A_G6_AUDIT_LAUNCHER_REVIEW_20261130.md"
HOST, CPUS, WORKERS, FREE_CPUS = "deepthought", 40, 16, 10
THREAD_VARS = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS")
AGGREGATES = ("Y_final.jsonl", "Y_w.jsonl", "Y_keep.jsonl", "g7_rows.jsonl")
SEAL = "SHA256SUMS"
STAGE_RECORD = "STAGED.json"
ADMISSION = "a02_admission.json"
SNAPSHOT_NAMES = {"final.json", "w20_pre.json", *(f"w{w}.json" for w in g6.W_POINTS)}
SHA = re.compile(r"[0-9a-f]{64}")


class CapacityUnavailable(RuntimeError):
    """The signed CPU window is unavailable."""


@dataclass(frozen=True)
class Case:
    stage: str
    arm: str
    node: str
    repetition: int
    instance: str
    seed: int
    source: Path
    worker_runs: int


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _check(condition, message):
    if not condition:
        raise g6.AuditStop(message)


def _write(path, document):
    with path.open("x", encoding="utf-8") as out:
        json.dump(document, out, sort_keys=True, indent=2, allow_nan=False)
        out.write("\n")


def _path(root, relative):
    path = root / relative
    refuse_sealed(path)
    _check(path.resolve() == root / relative, f"{path}: symlink or aliased artifact")
    return path


def _bytes(root, relative):
    path = _path(root, relative)
    _check(path.is_file(), f"{path}: missing regular file")
    return path.read_bytes()


def _manifest_bytes(root):
    data = _bytes(root, MANIFEST)
    _check(_sha(data) == MANIFEST_SHA, "campaign manifest pin differs")
    return data


def _entries(data, *, allow_dot_prefix=False):
    entries = {}
    for line in data.decode("utf-8").splitlines():
        digest, separator, name = line.partition("  ")
        if allow_dot_prefix:
            name = name.removeprefix("./")
        path = Path(name)
        _check(bool(separator and SHA.fullmatch(digest) and path.parts and not path.is_absolute()
                    and ".." not in path.parts and path.as_posix() == name and name not in entries),
               f"invalid or repeated source seal entry: {name!r}")
        entries[name] = digest
    return entries


def _point_artifacts(sums, instance):
    prefix = f"campaigns/{instance}"
    for name in sorted(sums):
        path = Path(name)
        if not name.startswith(f"{prefix}/"):
            continue
        category = path.parent.as_posix()
        if ((category == f"{prefix}/snapshots" and path.name in SNAPSHOT_NAMES)
                or (category == f"{prefix}/keeps" and re.fullmatch(r"keep-[1-9][0-9]*\.json", path.name))):
            yield name


def _chunk_files(seal, arm, node, repetition, manifest, *, stage="a", manifest_sha=MANIFEST_SHA):
    sums = _entries(seal, allow_dot_prefix=stage == "b")
    instances = [f"{node}__s{seed}" for seed in design.INSTANCE_SEEDS]
    identity = {"stage": stage, "arm": arm, "node": node, "repetition": repetition}
    required = ["chunk.json", "retry_ledger.json"]
    for instance in instances:
        _check(f"campaigns/{instance}/snapshots/final.json" in sums,
               f"{arm}/{instance}: no sealed final snapshot")
        required.extend(_point_artifacts(sums, instance))
        if stage == "b":
            required.extend(f"campaigns/{instance}/{name}" for name in ("summary.json", "events.jsonl"))
    for name in required:
        _check(name in sums, f"source seal has no {name}")
    document = json.loads(manifest)
    campaign_manifest = {
        "campaign_model": document["campaign_model"],
        "proposer_model": document["proposer"]["model"],
        "campaign_model_source_sha256": sha256_json(document["campaign_model_source"]),
        "harness_commit": document["harness_commit"],
        "constants_sha256": document["constants"]["sha256"],
        "noise_sha256": document["noise"]["sha256"],
        "predeclaration_sha256": document["predeclaration"]["sha256"],
    }
    expected_chunk = {**identity, "schema": CHUNK_SCHEMA, "status": "complete",
                      "instances": instances, "W": design.W, "llm_cap": design.LLM_CALL_CAP,
                      "campaign_manifest_sha256": sha256_json(campaign_manifest),
                      "gpu_model": document["campaign_model"]}
    launch = {**identity, "instance_seeds": list(design.INSTANCE_SEEDS),
              "manifest": {"sha256": manifest_sha}}
    return sums, required, expected_chunk, launch


def _chunk(root, arm, node, repetition, manifest, copy_to=None, *,
           stage="a", run_id=RUN_ID, manifest_sha=MANIFEST_SHA, seal_pin=None):
    label = f"{arm}__{node}__r{repetition}"
    directory = _path(root, label)
    seal = _bytes(directory, SEAL)
    seal_sha = _sha(seal)
    _check(seal_pin is None or seal_sha == seal_pin, f"{label}: seal differs from reviewed admission")
    sums, required, expected, launch = _chunk_files(
        seal, arm, node, repetition, manifest, stage=stage, manifest_sha=manifest_sha,
    )
    selected = {}
    for relative in required:
        data = _bytes(directory, relative)
        _check(_sha(data) == sums[relative], f"{label}/{relative}: source seal differs")
        selected[relative] = data
    chunk = json.loads(selected["chunk.json"])
    _check(all(chunk.get(key) == value for key, value in expected.items()),
           f"{label}: chunk differs from the signed complete roster or pins")
    launch["retry_ledger"] = json.loads(selected["retry_ledger.json"])
    ledger = check_retry_ledger(launch)
    _check(ledger["run_id"] == run_id and ledger["chunk"]["gpu_model"] == expected["gpu_model"],
           f"{label}: retry ledger belongs to another run or GPU model")
    cases = []
    for seed, instance in zip(design.INSTANCE_SEEDS, expected["instances"], strict=True):
        source = directory / "campaigns" / instance
        final = json.loads(selected[f"campaigns/{instance}/snapshots/final.json"])
        case = Case(stage, arm, node, repetition, instance, seed, source, final["w"])
        _validate_case(case, selected)
        if stage == "b":
            summary = json.loads(selected[f"campaigns/{instance}/summary.json"])
            _check(summary["worker_runs"] == case.worker_runs
                   and summary["start_config_hash"] == config_sha256(final["start_config"])
                   and summary["final_config_hash"] == final["config_sha256"]
                   and summary["infra_attempts"] == len(ledger["attempts"]),
                   f"{label}/{instance}: summary differs from the terminal snapshot or retry ledger")
        cases.append(case)
    if copy_to is not None:
        for relative, data in {**selected, SEAL: seal}.items():
            path = copy_to / label / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    return cases, {f"{label}/{name}": sums[name] for name in selected} | {f"{label}/{SEAL}": seal_sha}


def _validate_case(case, selected):
    prefix = f"campaigns/{case.instance}/"
    snap_prefix = f"{prefix}snapshots/"
    identity = {"stage": case.stage, "arm": case.arm, "node": case.node,
                "repetition": case.repetition, "instance_id": case.instance}

    def snapshot(name):
        snap = g6.load_snapshot(case.source / "snapshots" / name, **identity)
        _check(_sha(_bytes(case.source, f"snapshots/{name}")) == _sha(selected[snap_prefix + name]),
               f"{case.instance}/{name}: snapshot changed during validation")
        return snap

    final = snapshot("final.json")
    final_w = final["w"]
    _check(type(final_w) is int and 0 <= final_w <= design.W
           and final["ended_on"] in COMPLETE_ENDED_ON and final["final"] is True,
           f"{case.instance}: invalid terminal snapshot")
    start = config_sha256(final["start_config"])
    puts = {}
    for w in g6.W_POINTS:
        name = f"w{w}.json"
        _check((snap_prefix + name in selected) == (w <= final_w),
               f"{case.instance}: w{w} presence disagrees with terminal worker count")
        if w <= final_w:
            snap = snapshot(name)
            _check(snap["w"] == w and config_sha256(snap["start_config"]) == start,
                   f"{case.instance}: inconsistent w{w} snapshot")
            if w == design.W:
                _check(snap["config_sha256"] == final["config_sha256"],
                       f"{case.instance}: at-W snapshot differs from terminal configuration")
    for name, data in selected.items():
        if name.startswith(f"{prefix}keeps/"):
            keep = json.loads(data)
            run = int(Path(name).stem.split("-")[1])
            _check(type(keep["keep_run"]) is int and keep["keep_run"] == run and run <= final_w
                   and config_sha256(keep["files"]) == keep["config_sha256"],
                   f"{case.instance}: invalid keep at worker run {run}")
            puts[run] = keep["config_sha256"]
    end = puts[max(puts)] if puts else start
    _check(end == final["config_sha256"], f"{case.instance}: keeps disagree with terminal configuration")


def _roster(root, manifest, copy_to=None):
    groups = {}
    seals, transfer = {}, {}
    for arm in design.ARMS_D3A:
        group = []
        for node in design.NODES:
            cases, files = _chunk(root, arm, node, 0, manifest, copy_to)
            group.extend(cases)
            name = f"{arm}__{node}__r0"
            seals[name] = files[f"{name}/{SEAL}"]
            transfer.update(files)
        groups[("a", arm, 0)] = sorted(group, key=lambda case: case.instance)
    return groups, seals, transfer


def _seal(root):
    records = {}
    for path in sorted(root.rglob("*")):
        _check(not path.is_symlink(), f"{path}: symlink in audit artifacts")
        if path.is_file() and path != root / SEAL:
            with path.open("rb") as handle:
                records[path.relative_to(root).as_posix()] = hashlib.file_digest(handle, "sha256").hexdigest()
    data = "".join(f"{digest}  {name}\n" for name, digest in records.items()).encode()
    temporary = root / f"{SEAL}.tmp"
    with temporary.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    temporary.rename(root / SEAL)
    return _sha(data)


def _admission(data, digest, groups, seals):
    _check(SHA.fullmatch(digest) is not None and _sha(data) == digest,
           "stage admission digest differs from the independent-review handoff")
    receipt = json.loads(data)
    expected = {"schema": "r1_d3a_audit_admission/v1", "run_id": RUN_ID, "attempt": "a02",
                "predeclaration_sha256": PREDECL_SHA, "section_10_verdict": "PASS"}
    _check(all(receipt.get(key) == value for key, value in expected.items()),
           "a02 admission does not affirm the frozen §10 campaign gates")
    by_chunk = receipt["chunks"]
    _check(set(by_chunk) == set(seals), "stage admission has a different chunk roster")
    charged = dict.fromkeys(seals, 0)
    for cases in groups.values():
        for case in cases:
            charged[f"{case.arm}__{case.node}__r{case.repetition}"] += case.worker_runs
    failed = 0
    for chunk, seal in seals.items():
        row = by_chunk[chunk]
        _check(row["seal_sha256"] == seal and type(row["charged_runs"]) is int
               and row["charged_runs"] == charged[chunk]
               and type(row["worker_failures"]) is int and 0 <= row["worker_failures"] <= charged[chunk],
               f"{chunk}: stage admission counts or original seal do not match")
        failed += row["worker_failures"]
    total = sum(charged.values())
    _check(10000 * failed <= 1853 * total,
           f"a02 stage worker-failure STOP: {failed}/{total} exceeds 18.53%")
    return {"sha256": digest, "charged_runs": total, "worker_failures": failed}


def _stage_record(groups, seals, completion, admission, admission_digest):
    return {"run_id": RUN_ID, "manifest_sha256": MANIFEST_SHA, "chunks": seals,
            "a02_completion": completion, "a02_admission": _admission(admission, admission_digest, groups, seals)}


def _inputs(path, manifest, admission_digest):
    record_data = _bytes(path, STAGE_RECORD)
    record = json.loads(record_data)
    completion = _completion(path / "a02")
    groups, seals, transfer = _roster(path, manifest)
    expected = _stage_record(groups, seals, completion, _bytes(path, ADMISSION), admission_digest)
    _check(record == expected, "the staging receipt does not bind the complete snapshot roster")
    transfer.update({f"a02/{name}": digest for name, digest in completion.items()})
    transfer.update({STAGE_RECORD: _sha(record_data), ADMISSION: admission_digest})
    _check_transfer(path, transfer)
    return groups, record


def _completion(capture, copy_to=None):
    files = {name: _bytes(capture, name) for name in ("launch.status", "DRIVER_EXIT")}
    launch = dict(line.split("=", 1) for line in files["launch.status"].decode().splitlines())
    expected = {"attempt": "a02", "host": "ucrtasl", "checkout": CAMPAIGN_PAPER,
                "manifest_sha256": MANIFEST_SHA, "note_sha256": CAMPAIGN_NOTE_SHA,
                "chunks": str(len(design.ARMS_D3A) * len(design.NODES)), "production_run_id": RUN_ID,
                "driver_rc": "0"}
    _check(files["DRIVER_EXIT"].strip() == b"0" and bool(launch.get("ended_utc"))
           and all(launch.get(key) == val for key, val in expected.items()),
           "the a02 driver has no matching successful completion")
    status_name = "status.log" if copy_to is not None else "chunk-exits.txt"
    status_bytes = _bytes(capture, status_name)
    exits = [line[line.index("chunk_rc="):] for line in status_bytes.decode().splitlines()
             if " chunk_rc=" in line or line.startswith("chunk_rc=")]
    _check(exits == [f"chunk_rc=0 tag={i:02d}" for i in range(1, int(expected["chunks"]) + 1)],
           "a02 did not report all successful chunk exits in order")
    files["chunk-exits.txt"] = ("\n".join(exits) + "\n").encode()
    if copy_to is not None:
        copy_to.mkdir()
        for name, data in files.items():
            (copy_to / name).write_bytes(data)
    else:
        _check(status_bytes == files["chunk-exits.txt"], "staged chunk exit bytes differ from the projection")
    return {name: _sha(data) for name, data in files.items()}


def _staging(source, capture, out, manifest, admission, admission_digest):
    out.mkdir()
    try:
        completion = _completion(capture, out / "a02")
        groups, seals, _ = _roster(source, manifest, copy_to=out)
        record = _stage_record(groups, seals, completion, admission, admission_digest)
        (out / ADMISSION).write_bytes(admission)
        _write(out / STAGE_RECORD, record)
    except Exception as exc:
        _write(out / "STOP.json", {"error": str(exc), "run_id": RUN_ID})
        _seal(out)
        raise
    return _seal(out)


def _check_transfer(root, expected):
    sums = _entries(_bytes(root, SEAL))
    _check(sums == expected, "transfer seal differs from the exact G1 and admission artifact roster")
    actual = set()
    for path in root.rglob("*"):
        _check(not path.is_symlink(), f"{path}: symlink in staged roster")
        if not path.is_dir() and path != root / SEAL:
            actual.add(path.relative_to(root).as_posix())
    _check(actual == set(expected), "staged tree contains missing or unsealed files")


def _cache_stager(node, basis):
    from r1.scripts.c3_env_replay import tree_digest

    if not node.startswith("openml_"):
        return None
    root = Path(basis["harness_path"]).resolve()
    relative = f"nodes/{node}/data_cache"
    source = _path(root, relative)
    digest = basis["data_caches_sha256"][node]

    def check(path):
        refuse_sealed(path)
        _check(path.is_dir() and not path.is_symlink()
               and not any(item.is_symlink() for item in path.rglob("*"))
               and tree_digest(path) == digest, f"{node}: e1 OpenML data cache differs")

    def stage(node_dir):
        target = node_dir / "data_cache"
        check(source)
        if target.exists():
            target.rename(node_dir.parent / "harness_data_cache")
        shutil.copytree(source, target)
        check(target)
        return lambda: check(target)

    return stage


def _factory(case, scratch, runtime):
    return g6.harness_runner(scratch, prepare_cache=_cache_stager(case.node, runtime["basis"]),
                             expected_worker=runtime["worker"])


def _work_init(active, stopped):
    global _ACTIVE, _STOPPED
    _ACTIVE, _STOPPED = active, stopped


def _audit_one(case, out, scratch, sigma, initial_cache, runner_factory, runtime):
    out.mkdir(parents=True)
    scratch.mkdir(parents=True)
    cache = g6.Cache(out / "cache_additions.jsonl")
    cache.rows.update(initial_cache)
    runner = runner_factory(case, scratch, runtime)

    def checked_runner(node, files, seeds):
        if _STOPPED.is_set():
            raise CapacityUnavailable("audit dispatch stopped")
        with _ACTIVE.get_lock():
            _ACTIVE.value += 1
        try:
            return runner(node, files, seeds)
        finally:
            with _ACTIVE.get_lock():
                _ACTIVE.value -= 1

    g6.audit_campaign(case.source, out, sigma_node=sigma, runner=checked_runner, cache=cache)
    return {key: run for key, run in cache.rows.items() if key not in initial_cache}


def _sample(out, phase, active):
    load = os.getloadavg()[0]
    free = CPUS - max(0, load - active)
    ok = math.isfinite(load) and load >= 0 and free >= FREE_CPUS
    with (out / "cotenancy.log").open("a", encoding="utf-8") as log:
        log.write(json.dumps({"utc": datetime.now(timezone.utc).isoformat(), "phase": phase,
                              "load1": load, "cpus": CPUS, "our_workers": active,
                              "free_for_others": free, "ok": ok}, allow_nan=False) + "\n")
    if not ok:
        message = f"{phase}: {free:.2f} free CPUs, require at least {FREE_CPUS}"
        if phase == "prelaunch":
            raise CapacityUnavailable(message)
        raise g6.AuditStop(f"co-tenancy breach: {message}")


def _merge(out, parts, stage):
    for part in parts:
        for record in part.glob(f"{stage}/**/*.json"):
            target = out / record.relative_to(part)
            target.parent.mkdir(parents=True, exist_ok=True)
            with record.open("rb") as source, target.open("xb") as destination:
                shutil.copyfileobj(source, destination)
    for name in AGGREGATES:
        temporary = out / f"{name}.tmp"
        with temporary.open("xb") as merged:
            for part in parts:
                with (part / name).open("rb") as rows:
                    shutil.copyfileobj(rows, merged)
        temporary.rename(out / name)


def _run_groups(groups, out, scratch, sigmas, runtime, *, workers=WORKERS,
                runner_factory=_factory, sample=_sample):
    """Run one arm/repetition group at a time with disjoint node/instance seed blocks."""
    context = mp.get_context("spawn")
    active, stopped = context.Value("i", 0), context.Event()
    cache = g6.Cache(out / "cache.jsonl")
    sample(out, "prelaunch", 0)
    parts = []
    next_sample = time.monotonic() + 5
    with ProcessPoolExecutor(workers, mp_context=context, initializer=_work_init,
                             initargs=(active, stopped)) as pool:
        for group, cases in groups.items():
            blocks = {(case.node, case.seed) for case in cases}
            _check(len(blocks) == len(cases), f"{group}: duplicate node/seed block")
            cached = {block: {} for block in blocks}
            for key, run in cache.rows.items():
                node, _, seed = key
                block = (node, 6201 + (seed - g6.AUDIT_SEED_BASE - 1) // g6.K)
                if block in cached:
                    cached[block][key] = run
            pending = {}
            results = {}
            remaining = iter(cases)
            try:
                while True:
                    while len(pending) < workers:
                        case = next(remaining, None)
                        if case is None:
                            break
                        part = out / "parts" / case.arm / f"r{case.repetition}" / case.instance
                        work = scratch / case.arm / f"r{case.repetition}" / case.instance
                        future = pool.submit(_audit_one, case, part, work, sigmas[case.node],
                                             cached[case.node, case.seed], runner_factory, runtime)
                        pending[future] = case, part
                    if not pending:
                        break
                    done, _ = wait(pending, timeout=max(0, next_sample - time.monotonic()),
                                   return_when=FIRST_COMPLETED)
                    for future in done:
                        case, part = pending.pop(future)
                        results[case] = part, future.result()
                    if time.monotonic() >= next_sample:
                        sample(out, "during", active.value)
                        next_sample = time.monotonic() + 5
            except BaseException:
                stopped.set()
                for future in pending:
                    future.cancel()
                raise
            for case in cases:
                part, additions = results[case]
                for (node, sha, seed), run in additions.items():
                    _check(cache.get(node, sha, seed) is None, "overlapping audit cache additions")
                    cache.put(node, sha, run)
                parts.append(part)
    _merge(out, parts, next(iter(groups), ("a",))[0])
    return len(parts)


def _git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def _authority(root):
    from r1.c3 import audit as sweep_audit

    main = _git(root, "rev-parse", "refs/remotes/origin/main").decode().strip()
    files = {}
    for name in ("docs/r1/PLAN.md", CAMPAIGN_NOTE, PREDECL, ADDENDUM):
        data = _bytes(root, name)
        _check(_git(root, "show", f"{main}:{name}") == data, f"{name}: differs from published main")
        files[name] = data
    _check(_sha(files[CAMPAIGN_NOTE]) == CAMPAIGN_NOTE_SHA and _sha(files[PREDECL]) == PREDECL_SHA,
           "campaign note or frozen pre-declaration pin mismatch")
    match = re.search(r"^\x60\x60\x60text\n(.*?)^\x60\x60\x60$", files[ADDENDUM].decode(), re.MULTILINE | re.DOTALL)
    _check(match is not None, "published audit addendum lacks the key block")
    pairs = [line.split(": ", 1) for line in match[1].splitlines()]
    fields = dict(pairs)
    _check(len(fields) == len(pairs), "duplicate audit authority key")
    code = fields.get("audit_code_commit", "")
    _check(re.fullmatch(r"[0-9a-f]{40}", code) is not None, "audit code pin is not a commit SHA")
    expected = {"approved": "true", "label": "EVIDENCE", "phase": "d3a_terminal_audit",
                "run_id": RUN_ID, "campaign_paper_commit": CAMPAIGN_PAPER,
                "campaign_note_sha256": CAMPAIGN_NOTE_SHA, "predeclaration_sha256": PREDECL_SHA,
                "review_path": REVIEW}
    signed_by = fields.get("signed_by", "").strip()
    _check(all(fields.get(key) == value for key, value in expected.items())
           and bool(signed_by) and not signed_by.startswith("<"),
           "audit addendum is unapproved, unsigned or misbound")
    plan = files["docs/r1/PLAN.md"].decode().split("\n## 10. ", 1)[1].split("\n## 11. ", 1)[0]
    rows = [line for line in plan.splitlines() if line.startswith(f"| {ADDENDUM_ROW} | ")]
    _check(len(rows) == 1 and all(f"`{pin}`" in rows[0] for pin in (ADDENDUM, _sha(files[ADDENDUM]), code)),
           "published PLAN §10 does not bind the signed audit addendum and code")
    _git(root, "merge-base", "--is-ancestor", CAMPAIGN_PAPER, code)
    provenance = sweep_audit.evidence_paper_provenance(root, code, REVIEW)
    _check(provenance["published_main"] == main, "published main changed during authority checks")
    _check(fields.get("audit_review_sha256") == provenance["review_sha256"], "audit review digest differs")
    for name, digest in P11_PINS.items():
        _check(_sha(_bytes(root, name)) == digest, f"{name}: frozen P11 pin differs")
    return {**provenance, "authority_sha256": {name: _sha(data) for name, data in files.items()}}


def _runtime(root, manifest):
    from r1.c3 import audit as sweep_audit
    from r1.harness import harness_root, import_harness
    from r1.scripts.c3_env_replay import check_environment

    _check(platform.node().split(".")[0] == HOST and os.cpu_count() == CPUS
           and len(os.sched_getaffinity(0)) >= WORKERS, "audit needs deepthought and its 40-CPU layout")
    _check(all(os.environ.get(key) == "1" for key in THREAD_VARS), "worker thread caps must each be one")
    basis = sweep_audit.replay_environment_basis(root)
    replay_harness = Path(basis["harness_path"])
    current = check_environment(Path(sweep_audit.E1_REPLAY_BATCH), replay_harness)
    interpreter = basis["interpreter"]
    expected = {k: interpreter[k] for k in ("build", "prefix", "wrapper_target", "newest_dist_info_mtime_utc")}
    expected["current_package_list_sha256"] = interpreter["package_list_sha256"]
    _check(all(current[k] == value for k, value in expected.items()) and sys.version == expected["build"]
           and Path(sys.prefix).resolve() == Path(expected["prefix"]).resolve(),
           "current interpreter differs from the e1 environment basis")
    harness = harness_root()
    pin = manifest["harness_commit"]
    _check(_git(harness, "rev-parse", "HEAD").decode().strip() == pin
           and not _git(harness, "status", "--porcelain", "--untracked-files=all")
           and not _git(harness, "ls-files", "--others", "--ignored", "--exclude-standard", "--",
                        "src", "nodes", "configs")
           and _sha(_bytes(harness, "uv.lock")) == current["uv_lock_sha256"],
           "audit harness sources or lock differ from the signed clean harness")
    import_harness()
    from autoresearch.nodes.registry import load_registered_node

    packages = {}
    for distribution in sweep_audit.import_metadata.distributions():
        name = (distribution.metadata.get("Name") or "").lower().replace("_", "-")
        _check(name and name not in packages, "missing or duplicate audited package name")
        packages[name] = distribution.version
    versions = {name: packages[name] for name in current["versions"]}
    _check(versions == current["versions"], "audited numerical packages differ from e1")
    worker = {"worker_python": sys.executable, "worker_prefix": sys.prefix, "worker_versions": versions,
              "package_list_sha256": sweep_audit._package_list_hash(packages)}
    for node in design.NODES:
        spec = load_registered_node(node, repo_root=harness)
        sweep_audit.worker_runtime(worker, spec.run_command, os.environ)
    return {"harness": str(harness), "harness_commit": pin, "worker": worker, "basis": basis,
            "runtime": current, "python_versions": {"audit": "3.13.15", "campaign": "3.11.12"}}


def _execute(staged, out, scratch, admission_digest):
    out.mkdir()
    try:
        authority = _authority(REPO)
        data = _manifest_bytes(REPO)
        manifest = json.loads(data)
        constants_pin = manifest["constants"]
        constants = _bytes(REPO, constants_pin["path"])
        _check(_sha(constants) == constants_pin["sha256"], "G2 constants digest differs from the signed pin")
        nodes = json.loads(constants)["nodes"]
        sigmas = {node: nodes[node]["sigma_node"] for node in design.NODES}
        _check(all(type(sigma) in (int, float) and math.isfinite(sigma) and sigma > 0 for sigma in sigmas.values()),
               "G2 sigma_node is invalid")
        groups, stage_record = _inputs(staged, data, admission_digest)
        runtime = _runtime(REPO, manifest)
        scratch.mkdir()
        _write(out / "PREFLIGHT.json", {"run_id": RUN_ID, "manifest_sha256": MANIFEST_SHA, "authority": authority,
                                       "runtime": runtime, "staged": stage_record, "sigma_node": sigmas,
                                       "scratch": str(scratch), "workers": WORKERS,
                                       "staging_seal_sha256": _sha(_bytes(staged, SEAL))})
        count = _run_groups(groups, out, scratch, sigmas, runtime)
        _write(out / "COMPLETE.json", {"run_id": RUN_ID, "campaigns": count, "groups": len(groups),
                                       "status": "complete"})
    except CapacityUnavailable as exc:
        _write(out / "CAPACITY.json", {"run_id": RUN_ID, "status": "capacity_unavailable", "error": str(exc)})
        _seal(out)
        raise
    except Exception as exc:
        _write(out / "STOP.json", {"run_id": RUN_ID, "status": "stopped", "error": str(exc)})
        _seal(out)
        raise
    return _seal(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    stage = sub.add_parser("stage", help="project the successful a02 campaign seals into a transfer tree")
    stage.add_argument("--campaigns", type=Path, required=True)
    stage.add_argument("--a02-capture", type=Path, required=True)
    stage.add_argument("--admission", type=Path, required=True)
    stage.add_argument("--admission-sha256", required=True)
    stage.add_argument("--out", type=Path, required=True)
    audit = sub.add_parser("run", help="verify and audit the staged snapshots on deepthought")
    audit.add_argument("--staged", type=Path, required=True)
    audit.add_argument("--admission-sha256", required=True)
    audit.add_argument("--out", type=Path, required=True)
    audit.add_argument("--scratch", type=Path, required=True)
    args = parser.parse_args(argv)

    try:
        paths = [path.absolute() for path in vars(args).values() if isinstance(path, Path)]
        for path in paths:
            refuse_sealed(path)
            _check(path == path.resolve(), f"{path}: aliased or symlink path")
        _check(not any(a.is_relative_to(b) or b.is_relative_to(a) for i, a in enumerate(paths)
                       for b in paths[i + 1:]), "input, output and scratch must be disjoint")
        if args.command == "stage":
            digest = _staging(args.campaigns.absolute(), args.a02_capture.absolute(),
                              args.out.absolute(), _manifest_bytes(REPO),
                              args.admission.read_bytes(), args.admission_sha256)
        else:
            lock = Path("/work/dwong/d3a_audit_20261130/audit.lock")
            with lock.open("a") as handle:
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError as exc:
                    raise CapacityUnavailable("D.3a audit lease is already held") from exc
                digest = _execute(args.staged.absolute(), args.out.absolute(), args.scratch.absolute(),
                                  args.admission_sha256)
    except CapacityUnavailable as exc:
        print(f"WAIT: {exc}", file=sys.stderr)
        return 3
    except Exception as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"out": str(args.out), "sha256sums": digest}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
