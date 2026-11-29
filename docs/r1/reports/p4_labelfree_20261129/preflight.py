#!/usr/bin/env python3
"""Label-free P.4 phase-1 production-path preflight on Ada (ENGINEERING_ONLY).

Task compute/20261129-03, R1-P4-GUARD-FIX (3).  Runs the reviewed P.4 launch path from the
fixed code commit up to, not including, any label read:

  identity -> clone -> Ada venv -> env3 freeze -> configs -> harness -> table -> release
  metadata -> weights/tokenizer staging -> published-authority check -> mutated-authority refusal

It never calls `p4_lib.inputs` (which parses the label block), `data_build`, `sft-dev`, or any
SFT/evaluation step.  The release files are hashed and their receipt metadata is inspected;
their contents are never parsed.  It takes the per-card lease, records the card's processes and
writes one JSON record and a SHA256SUMS seal.

Run on Ada as zli538 from the fixed code checkout:

    P4_VENV_PYTHON=/data1/zli538/paperb_p4_20261127/venv/bin/python \
    python3 preflight.py --repo-root <fixed checkout> --spec <p4 spec> \
        --job-dir <fresh job dir> --gpu-index 4 --gpu-uuid GPU-... \
        --stage-inputs <previous attempt dir> --out preflight_record.json
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path


def utc(t: float | None = None) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sh(argv: list[str], *, cwd: Path | None = None, timeout: int | None = 3600) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=str(cwd) if cwd else None, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True, timeout=timeout)


def nvidia_compute_apps() -> list[dict]:
    res = sh(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader"], timeout=120)
    if res.returncode != 0:
        return []
    rows = []
    for line in res.stdout.splitlines():
        parts = [x.strip() for x in line.split(",")]
        if len(parts) >= 3:
            rows.append({"gpu_uuid": parts[0], "pid": parts[1], "used_memory": parts[2]})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", required=True, help="fixed-code paper checkout")
    ap.add_argument("--spec", required=True, help="P.4 phase-1 spec (Ada)")
    ap.add_argument("--job-dir", required=True, help="fresh job directory")
    ap.add_argument("--gpu-index", required=True, type=int)
    ap.add_argument("--gpu-uuid", required=True)
    ap.add_argument("--stage-inputs", required=True, help="previous attempt dir holding table/ and release/")
    ap.add_argument("--out", default="preflight_record.json")
    args = ap.parse_args()

    repo = Path(args.repo_root).resolve()
    spec_path = Path(args.spec).resolve()
    job = Path(args.job_dir).resolve()
    stage_inputs = Path(args.stage_inputs).resolve()
    out_path = job / args.out
    if job.exists():
        raise SystemExit(f"STOP: job dir already exists: {job}")
    job.mkdir(parents=True)
    os.umask(0o077)

    sys.path.insert(0, str(repo))
    sys.path.insert(0, str(repo / "r1" / "scripts" / "htcondor" / "trackp_p4"))
    import p4_lib  # noqa: E402
    from r1.c3 import dataset as fixed_dataset  # noqa: E402  (fixed code, imported before the clone path is added)

    spec = p4_lib.load_spec(spec_path)
    loaded = p4_lib.validate_spec(spec, launch=True)
    host = p4_lib.host_class_of(spec, "ada_rtx6000", launch="direct")
    host_config = repo / host["host_config"]["path"]
    if sha(host_config) != host["host_config"]["sha256"]:
        raise SystemExit("STOP: fixed-checkout Ada host config differs from the spec")
    hcfg = json.loads(host_config.read_text())
    direct = hcfg["direct"]
    venv_python = direct["venv"]["python"]
    os.environ["P4_VENV_PYTHON"] = venv_python
    os.environ["P4_LEASED_GPU_UUID"] = args.gpu_uuid
    os.environ["CUDA_VISIBLE_DEVICES"] = args.gpu_uuid

    started = time.time()
    record: dict = {
        "schema": "r1_p4_labelfree_preflight/1",
        "task": "compute/20261129-03",
        "label": "ENGINEERING_ONLY",
        "started_utc": utc(started),
        "fixed_code": {"repo": str(repo), "commit": sh(["git", "-C", str(repo), "rev-parse", "HEAD"]).stdout.strip()},
        "spec": {"path": str(spec_path), "sha256": sha(spec_path)},
        "host_config": {"path": host["host_config"]["path"], "sha256": host["host_config"]["sha256"]},
        "host": {"hostname": os.uname().nodename, "uid": os.getuid(), "python": sys.executable},
        "gpu": {"index": args.gpu_index, "uuid": args.gpu_uuid},
        "label_read": False,
        "sft_step": False,
        "gpu_training": False,
        "steps": [],
    }

    # 0. Empty card, then the per-card lease.  A busy lock is a refusal; a foreign process on the
    # card is a refusal for this empty-card preflight.
    apps = nvidia_compute_apps()
    on_card = [a for a in apps if a["gpu_uuid"] == args.gpu_uuid]
    record["card_processes_start"] = on_card
    if on_card:
        raise SystemExit(f"STOP: card {args.gpu_uuid} already has compute processes: {on_card}")
    lock_path = Path(direct["lock_dir"]) / f"gpu{args.gpu_index}.lock"
    lock_fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR, 0o664)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit(f"STOP: card lease busy: {lock_path}")
    os.set_inheritable(lock_fd, True)
    os.environ["P4_VENV_LEASE_FD"] = str(lock_fd)
    record["lease"] = {"path": str(lock_path), "fd": lock_fd, "acquired_utc": utc()}
    record["steps"].append("lease")

    clone = job / "paper"
    with p4_lib._job_host("ada_rtx6000"):
        record["identity"] = {
            "host": p4_lib.host_identity(),
            "gpu": p4_lib.gpu_identity(),
            "lease_binding": p4_lib.lease_binding(record["gpu"]),
            "card_processes_start": on_card,
        }
        record["steps"].append("identity")
        record["clone"] = p4_lib.clone_full(spec["paper"]["commit"], clone)
        record["steps"].append("clone")
        record["venv"] = p4_lib.verify_ada_venv(spec, clone)
        record["env3_freeze"] = p4_lib.env3_freeze(spec, clone)
        p4_lib.check_venv_gpu(record["identity"]["gpu"])
        record["steps"].append("env3_freeze")
        record["configs"] = p4_lib.configs(spec, clone)
        record["steps"].append("configs")
        harness = job / "autoresearch_harness"
        record["harness"] = p4_lib.stage_harness(spec["harness_commit"], harness)
        record["steps"].append("harness")

        # Table and release inputs: copy the transferred bytes, then hash them.  No label file
        # content is parsed here; p4_lib.inputs (which parses labels) is deliberately not called.
        table_src = stage_inputs / "table"
        rel_src = stage_inputs / "release" / "sweep1" / "traindev"
        for name in ("proposals.jsonl", "configs.json", "build.json"):
            shutil.copy2(table_src / name, job / name)
        record["table"] = p4_lib.table_inputs(clone, job)
        part = job / "release" / "sweep1" / "traindev"
        part.mkdir(parents=True)
        for name in ("label_block.traindev.jsonl", "RECEIPT.json"):
            shutil.copy2(rel_src / name, job / name)
        label_sha = sha(job / "label_block.traindev.jsonl")
        receipt_sha = sha(job / "RECEIPT.json")
        if label_sha != spec["labels"]["partition_sha256"]:
            raise SystemExit(f"STOP: label block sha256 {label_sha} != {spec['labels']['partition_sha256']}")
        if receipt_sha != spec["labels"]["receipt_sha256"]:
            raise SystemExit(f"STOP: receipt sha256 {receipt_sha} != {spec['labels']['receipt_sha256']}")
        freeze = spec["labels"]["freeze_record"]
        freeze_path = clone / freeze["path"]
        if sha(freeze_path) != freeze["sha256"]:
            raise SystemExit("STOP: signed label freeze is not in the clone at its pin")
        freeze_text = freeze_path.read_text(encoding="utf-8")
        if "\napproved: true\n" not in "\n" + freeze_text + "\n" or p4_lib.SOURCE_BLOCK_SHA256 not in freeze_text:
            raise SystemExit("STOP: label freeze is not signed or does not name the source block")
        receipt = json.loads((job / "RECEIPT.json").read_text())
        if receipt.get("inputs", {}).get("label_block_sha256") != p4_lib.SOURCE_BLOCK_SHA256:
            raise SystemExit("STOP: receipt source-block digest differs from the frozen block")
        shutil.move(str(job / "label_block.traindev.jsonl"), str(part / "label_block.traindev.jsonl"))
        shutil.move(str(job / "RECEIPT.json"), str(part / "RECEIPT.json"))
        record["release_metadata"] = {
            "partition_path": str(part / "label_block.traindev.jsonl"),
            "partition_sha256": label_sha,
            "receipt_path": str(part / "RECEIPT.json"),
            "receipt_sha256": receipt_sha,
            "freeze_record": {"path": freeze["path"], "sha256": freeze["sha256"], "approved": True},
            "source_block_sha256": p4_lib.SOURCE_BLOCK_SHA256,
            "content_parsed": False,
        }
        record["steps"].append("release_metadata")

        record["staging"] = p4_lib.stage(spec, "kev-0.8b", clone, job)
        record["steps"].append("staging")

    # Published authority, fixed code, current published main.  The clone is at the signed old
    # pin, so this exercises the additions-only PLAN rule; the other three authority paths must
    # still be byte-identical.
    authority_paths = ["docs/r1/PLAN.md", "docs/r1/authorizations/c3_sweep1_20261027.md",
                       p4_lib.SWEEP_INDEX, p4_lib.CLASSIFICATION]
    authority = None
    last_error = None
    for attempt in range(1, 4):
        fetch = sh(["git", "-C", str(clone), "fetch", "--quiet", "origin",
                    "+refs/heads/main:refs/remotes/origin/main"], timeout=600)
        if fetch.returncode != 0:
            raise SystemExit(f"STOP: cannot fetch origin/main into the clone: {fetch.stderr.strip()[:300]}")
        main_sha = sh(["git", "-C", str(clone), "rev-parse", "origin/main"]).stdout.strip()
        try:
            fixed_dataset._verify_published(clone, authority_paths, p4_plan_additions=True)
            authority = {"attempt": attempt, "main_sha": main_sha, "paths": authority_paths,
                         "p4_plan_additions": True, "result": "PASS"}
            break
        except ValueError as exc:
            last_error = str(exc)
            if "stale or missing" not in last_error:
                raise SystemExit(f"STOP: published-authority check refused: {last_error}")
    if authority is None:
        raise SystemExit(f"STOP: published-authority check did not settle: {last_error}")
    record["authority"] = authority
    record["steps"].append("published_authority")

    # Refusal on a scratch copy: a mutated non-PLAN authority file must still be refused.
    scratch = job / "scratch_mutated"
    shutil.copytree(clone, scratch, symlinks=True)
    mutated = scratch / p4_lib.CLASSIFICATION
    data = bytearray(mutated.read_bytes())
    if not data:
        raise SystemExit("STOP: classification sidecar is empty")
    data[0] ^= 1
    mutated.write_bytes(bytes(data))
    try:
        fixed_dataset._verify_published(scratch, authority_paths, p4_plan_additions=True)
    except ValueError as exc:
        record["refusal"] = {"path": p4_lib.CLASSIFICATION, "result": "REFUSED", "error": str(exc)}
    else:
        raise SystemExit("STOP: a mutated classification sidecar was accepted")
    record["steps"].append("mutated_authority_refusal")

    record["card_processes_end"] = [a for a in nvidia_compute_apps() if a["gpu_uuid"] == args.gpu_uuid]
    record["finished_utc"] = utc()
    record["wall_clock_s"] = round(time.time() - started, 1)
    record["result"] = "PASS"
    out_path.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (job / "SHA256SUMS").write_text(
        "\n".join(f"{sha(path)}  {path.name}" for path in (out_path,)) + "\n", encoding="utf-8")
    print(f"PASS: label-free P.4 preflight; fixed code {record['fixed_code']['commit']}; "
          f"main {authority['main_sha']}; clone {record['clone']['commit']}; "
          f"table {record['table']['table_sha256']['proposals.jsonl']}; "
          f"staging {len(record['staging']['weights'])} weight files; "
          f"authority PU+refusal PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
