#!/usr/bin/env python3
"""P.4 phase-2 label-free preflight and guard matrix (compute/20261206-10).

Runs the formal ``r1.c3.train.p4_phase2 sft-data`` entry point in ``--preflight``
mode on a leased RTX 6000 Ada card, on a clean checkout of published ``CODE``.
The empty-source spec contains no paths to train/dev data.  The guard matrix
then uses fresh clones of the same ``CODE`` and an isolated throwaway Git
origin seeded from published ``CODE`` to exercise the live published-main
guard, additions-only PLAN growth, each protected-authority refusal, a failed
fetch, a checkout mismatch, metadata-only receipt probes, and the evidence
command refusal before the signed phase-2 launch row.

No label value, partition, evaluation file, model or tokenizer is opened.  The
driver records host, GPU, lease, runtime, per-case rc/stdout/stderr and hashes.

Run on Ada as ``zli538`` under tmux:

    python3 preflight_final.py --code <published-main-sha> --cap <fresh-cap-dir> \
        --python /data1/zli538/paperb_p4_20261127/venv/bin/python \
        --harness /data1/zli538/paperb_p4_20261127/harness \
        --gpu-index 2 --gpu-uuid GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO_URL = "https://github.com/dowlingwong/Agent_paper_B.git"
PARTITION = "label_block.traindev.jsonl"
SOURCE_TIER = {"sweep1": "T0", "sweep2": "T0", "g5": "T1"}
HEX64 = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"[0-9a-f]{40}")
HARNESS_PIN = "897d83c8efa364ec2fdd37288241cc42e01d7274"
ENV3_FREEZE = "50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08"
SOURCE_BLOCK = "docs/r1/reports/b2_audit_20261119/label_block.jsonl"
SOURCE_BLOB = "8f517f7abc66df04253f08f90d7459943dec737c"
GPU_MODEL = "NVIDIA RTX 6000 Ada Generation"


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def run(argv, *, cwd: Path | None = None, env: dict | None = None,
        timeout: int = 900) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=str(cwd) if cwd else None, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True, timeout=timeout)


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    res = run(["git", "-C", str(repo), *args])
    if check and res.returncode:
        raise SystemExit(f"STOP: git {' '.join(args)} failed: {res.stderr.strip()[:400]}")
    return res


def rev(repo: Path, ref: str = "HEAD") -> str:
    return git(repo, "rev-parse", ref).stdout.strip()


def gpu_inventory(index: int) -> dict:
    q = run(["nvidia-smi", "-i", str(index),
             "--query-gpu=index,uuid,name,memory.total,memory.used,utilization.gpu,driver_version",
             "--format=csv,noheader"], timeout=120)
    if q.returncode:
        raise SystemExit(f"STOP: nvidia-smi query failed: {q.stderr.strip()[:300]}")
    parts = [x.strip() for x in q.stdout.strip().split(",")]
    if len(parts) < 7:
        raise SystemExit(f"STOP: unexpected nvidia-smi row: {q.stdout.strip()!r}")
    return {"index": int(parts[0]), "uuid": parts[1], "name": parts[2],
            "memory_total_mib": int(parts[3].split()[0]),
            "memory_used_mib": int(parts[4].split()[0]),
            "utilization_pct": parts[5], "driver": parts[6]}


def compute_apps() -> list[dict]:
    q = run(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory",
             "--format=csv,noheader"], timeout=120)
    if q.returncode:
        raise SystemExit(f"STOP: nvidia-smi compute-apps query failed: {q.stderr.strip()[:300]}")
    rows = []
    for line in q.stdout.splitlines():
        cells = [x.strip() for x in line.split(",")]
        if len(cells) >= 3 and cells[0]:
            rows.append({"gpu_uuid": cells[0], "pid": cells[1], "used_memory": cells[2]})
    return rows


def write_json(path: Path, value) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return sha(path)


def write_text(path: Path, text: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return sha(path)


def flip_byte(work: Path, rel: str) -> None:
    path = work / rel
    data = bytearray(path.read_bytes())
    if not data:
        raise SystemExit(f"STOP: authority fixture file is empty: {rel}")
    data[0] ^= 1
    path.write_bytes(bytes(data))


def synthetic_label_entry(work: Path) -> None:
    """Point the original label tree entry at a synthetic blob without reading the raw block."""
    res = subprocess.run(["git", "-C", str(work), "hash-object", "-w", "--stdin"],
                         input=b"synthetic P.4 tree-entry fixture\n",
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode:
        raise SystemExit(f"STOP: cannot write synthetic tree-entry blob: {res.stderr.decode()[:300]}")
    blob = res.stdout.decode().strip()
    git(work, "update-index", "--add", "--cacheinfo", f"100644,{blob},{SOURCE_BLOCK}")


def append_plan(work: Path) -> None:
    with (work / "docs/r1/PLAN.md").open("a", encoding="utf-8") as fh:
        fh.write("<!-- p4 phase-2 preflight: additions-only published PLAN growth -->\n")


def change_plan_line(work: Path) -> None:
    path = work / "docs/r1/PLAN.md"
    text = path.read_text(encoding="utf-8")
    old = "## 10. Open decisions"
    if text.count(old) != 1:
        raise SystemExit("STOP: pinned PLAN heading not unique in the fixture")
    path.write_text(text.replace(old, old + " (fixture change)", 1), encoding="utf-8")


class Preflight:
    def __init__(self, args) -> None:
        self.args = args
        self.code = args.code
        self.cap = Path(args.cap).resolve()
        # Keep the venv shim path: resolving its symlink would bypass the venv.
        self.python = Path(args.python)
        self.harness = Path(args.harness).resolve()
        self.gpu_index = args.gpu_index
        self.gpu_uuid = args.gpu_uuid
        self.lock_path = Path(args.lock)
        self.lease_fd: int | None = None
        self.real: Path | None = None
        self.fixture_bare: Path | None = None
        self.fixture_work: Path | None = None
        self.cases: list[dict] = []
        self.record: dict = {}

    # -- environment -------------------------------------------------------
    def guard_environment(self) -> dict:
        env = os.environ.copy()
        env.update({
            "AR_HARNESS_ROOT": str(self.harness),
            "CUDA_VISIBLE_DEVICES": self.gpu_uuid,
            "PYTHONDONTWRITEBYTECODE": "1",
        })
        env.pop("PYTHONPATH", None)
        return env

    def preflight_cmd(self, spec: Path, *, evidence: bool = False,
                      out: Path | None = None, receipt: Path | None = None) -> list[str]:
        base = [str(self.python), "-B", "-m", "r1.c3.train.p4_phase2", "sft-data",
                "--spec", str(spec)]
        if evidence:
            base += ["--variant", "pooled", "--out", str(out),
                     "--preflight-receipt", str(receipt)]
        else:
            base += ["--preflight"]
        return ["taskset", "-c", self.args.cpus] + base

    def call(self, name: str, paper: Path, spec: Path, *, evidence: bool = False,
             out: Path | None = None, receipt: Path | None = None) -> dict:
        case = self.cap / "cases" / name
        case.mkdir(parents=True, exist_ok=False)
        cmd = self.preflight_cmd(spec, evidence=evidence, out=out, receipt=receipt)
        started = time.time()
        res = run(cmd, cwd=paper, env=self.guard_environment())
        elapsed = round(time.time() - started, 2)
        (case / "stdout.json").write_text(res.stdout, encoding="utf-8")
        (case / "stderr.txt").write_text(res.stderr, encoding="utf-8")
        payload = None
        if res.returncode == 0:
            try:
                payload = json.loads(res.stdout)
            except json.JSONDecodeError:
                payload = None
        result = {
            "case": name,
            "command": cmd,
            "paper_checkout": str(paper),
            "head": rev(paper),
            "tracking_main": git(paper, "rev-parse", "refs/remotes/origin/main", check=False).stdout.strip(),
            "spec": str(spec),
            "spec_sha256": sha(spec),
            "rc": res.returncode,
            "elapsed_s": elapsed,
            "stdout_sha256": sha(case / "stdout.json"),
            "stderr_sha256": sha(case / "stderr.txt"),
            "stderr_tail": "\n".join(res.stderr.strip().splitlines()[-6:]),
            "stdout_keys": sorted(payload) if isinstance(payload, dict) else None,
        }
        if isinstance(payload, dict):
            (case / "receipt.json").write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n",
                                               encoding="utf-8")
            result["receipt_sha256"] = sha(case / "receipt.json")
            result["published_main"] = payload.get("published_main")
            result["pinned_plan_sha256"] = payload.get("pinned_plan_sha256")
            result["published_plan_sha256"] = payload.get("published_plan_sha256")
            result["opened_label_files"] = payload.get("opened_label_files")
            result["t1_release_published"] = payload.get("t1_release_published")
            result["t1_release_committed"] = payload.get("t1_release_committed")
        self.cases.append(result)
        write_json(case / "case.json", result)
        return {**result, "_payload": payload}

    def expect(self, result: dict, rc: int, needle: str | None = None) -> None:
        if result["rc"] != rc:
            raise SystemExit(f"STOP: case {result['case']} rc {result['rc']} != expected {rc}: "
                             f"{result['stderr_tail']}")
        if needle and needle not in result["stderr_tail"]:
            raise SystemExit(f"STOP: case {result['case']} refused for the wrong reason "
                             f"(wanted {needle!r}): {result['stderr_tail']}")

    # -- fixture -----------------------------------------------------------
    def seed_fixture(self) -> None:
        self.fixture_bare = self.cap / "fixture.git"
        init = run(["git", "init", "--quiet", "--bare", str(self.fixture_bare)])
        if init.returncode:
            raise SystemExit(f"STOP: cannot create fixture origin: {init.stderr.strip()[:300]}")
        push = git(self.real, "push", "--quiet", str(self.fixture_bare),
                   f"{self.code}:refs/heads/main")
        work = self.cap / "fixture_work"
        clone = run(["git", "clone", "--quiet", "-b", "main", str(self.fixture_bare), str(work)])
        if clone.returncode:
            raise SystemExit(f"STOP: cannot clone fixture origin: {clone.stderr.strip()[:300]}")
        for key, value in (("user.email", "preflight@r1.invalid"),
                           ("user.name", "P4 phase-2 preflight")):
            git(work, "config", key, value)
        self.fixture_work = work

    def isolated_case(self, name: str, mutate, message: str, *,
                      add_all: bool = True) -> tuple[Path, Path]:
        """Fresh clone of CODE whose isolated origin advances after the clone."""
        workdir = self.cap / "fixture_cases" / name
        workdir.mkdir(parents=True, exist_ok=False)
        git(self.fixture_bare, "update-ref", "refs/heads/main", self.code)
        paper = workdir / "paper"
        clone = run(["git", "clone", "--quiet", "-b", "main", str(self.fixture_bare), str(paper)])
        if clone.returncode:
            raise SystemExit(f"STOP: cannot clone case {name}: {clone.stderr.strip()[:300]}")
        if rev(paper) != self.code:
            raise SystemExit(f"STOP: case {name} clone is not CODE")
        git(paper, "checkout", "--quiet", "--detach", self.code)
        git(self.fixture_work, "reset", "--quiet", "--hard", self.code)
        mutate(self.fixture_work)
        if add_all:
            git(self.fixture_work, "add", "-A")
        git(self.fixture_work, "commit", "--quiet", "-m", message)
        mutant = rev(self.fixture_work)
        git(self.fixture_work, "push", "--quiet", "origin", "HEAD:refs/heads/main")
        if rev(paper, "refs/remotes/origin/main") != self.code:
            raise SystemExit(f"STOP: case {name} tracking ref moved before the call")
        return paper, mutant

    # -- synthetic release metadata ---------------------------------------
    def synthetic_world(self, name: str, *, stage: str = "traindev",
                        extra_output: bool = False) -> tuple[Path, Path]:
        root = self.cap / "synthetic" / name
        root.mkdir(parents=True, exist_ok=False)
        sources = {}
        for source, tier in SOURCE_TIER.items():
            receipt_dir = root / "release" / source / "traindev"
            receipt_dir.mkdir(parents=True)
            partition_sha = hashlib.sha256(f"absent {source} partition".encode()).hexdigest()
            outputs = {PARTITION: partition_sha}
            if extra_output:
                outputs["label_block.test.jsonl"] = hashlib.sha256(b"absent test").hexdigest()
            receipt = {
                "schema": "r1_c3_release_receipt/v2",
                "source": source,
                "tier": tier,
                "stage": stage,
                "outputs": outputs,
                "counts": {"evaluation_rows": 0},
            }
            receipt_path = receipt_dir / "RECEIPT.json"
            receipt_path.write_text(json.dumps(receipt, sort_keys=True) + "\n", encoding="utf-8")
            table = root / "absent_tables" / source
            source_spec = {
                "table": str(table),
                "table_sha256": {
                    "proposals.jsonl": hashlib.sha256(b"absent proposals").hexdigest(),
                    "build.json": hashlib.sha256(b"absent build").hexdigest(),
                    **({} if source == "g5" else
                       {"configs.json": hashlib.sha256(b"absent configs").hexdigest()}),
                },
                "release_root": str(root / "release"),
                "receipt_sha256": sha(receipt_path),
            }
            if source == "sweep2":
                source_spec["index"] = str(root / "absent_tables" / "sweep2" / "index.json")
                source_spec["index_sha256"] = hashlib.sha256(b"absent index").hexdigest()
            sources[source] = source_spec
        spec = {"schema": "trackp_p4_phase2_data/v1",
                "paper_commit": self.code, "sources": sources}
        spec_path = root / "spec.json"
        spec_path.write_text(json.dumps(spec, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        return root, spec_path

    # -- main --------------------------------------------------------------
    def run(self) -> int:
        if self.cap.exists():
            raise SystemExit(f"STOP: capture directory already exists: {self.cap}")
        self.cap.mkdir(parents=True)
        os.umask(0o077)
        started = time.time()

        if not COMMIT.fullmatch(self.code):
            raise SystemExit("STOP: --code must be a 40-hex commit")
        harness_head = rev(self.harness)
        if harness_head != HARNESS_PIN:
            raise SystemExit(f"STOP: harness HEAD {harness_head} != phase-2 pin {HARNESS_PIN}")
        if git(self.harness, "status", "--porcelain", "--untracked-files=no").stdout.strip():
            raise SystemExit("STOP: harness checkout is dirty")
        freeze = self.harness.parent / "freeze.txt"
        if not freeze.is_file() or sha(freeze) != ENV3_FREEZE:
            raise SystemExit("STOP: Ada env3 freeze does not match the accepted phase-1 receipt")

        if os.uname().nodename != "ucrtasl":
            raise SystemExit("STOP: this preflight is bound to host ucrtasl")
        import pwd
        if pwd.getpwuid(os.getuid()).pw_name != "zli538":
            raise SystemExit("STOP: this preflight is bound to the zli538 account")
        gpu = gpu_inventory(self.gpu_index)
        if gpu["uuid"] != self.gpu_uuid:
            raise SystemExit(f"STOP: card {self.gpu_index} UUID {gpu['uuid']} != {self.gpu_uuid}")
        if gpu["name"] != GPU_MODEL:
            raise SystemExit(f"STOP: card {self.gpu_index} model {gpu['name']} != {GPU_MODEL}")
        if gpu["memory_used_mib"] > 1024:
            raise SystemExit(f"STOP: card {self.gpu_index} is not empty: {gpu['memory_used_mib']} MiB used")
        apps = compute_apps()
        on_card = [a for a in apps if a["gpu_uuid"] == self.gpu_uuid]
        if on_card:
            raise SystemExit(f"STOP: card {self.gpu_uuid} already has compute processes: {on_card}")

        self.lease_fd = os.open(str(self.lock_path), os.O_CREAT | os.O_RDWR, 0o664)
        try:
            fcntl.flock(self.lease_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(f"STOP: card lease busy: {self.lock_path}")

        probe_env = {key: value for key, value in os.environ.items()
                     if not key.startswith("PYTHON") and key not in {"VIRTUAL_ENV", "CONDA_PREFIX"}}
        py_version = run([str(self.python), "-c",
                          "import sys, numpy, torch, transformers; "
                          "print(sys.version.split()[0]); "
                          "print(numpy.__version__, torch.__version__, transformers.__version__)"],
                         env=probe_env)
        if py_version.returncode:
            raise SystemExit(f"STOP: runtime probe failed: {py_version.stderr.strip()[:300]}")
        versions = py_version.stdout.strip().splitlines()

        self.record = {
            "schema": "r1_p4_phase2_labelfree_preflight/1",
            "task": "compute/20261206-10",
            "label": "ENGINEERING_ONLY",
            "started_utc": utc(),
            "host": {"hostname": os.uname().nodename, "uid": os.getuid(), "user": os.environ.get("USER"),
                     "nproc": os.cpu_count(), "loadavg": Path("/proc/loadavg").read_text().strip(),
                     "python_executable": str(self.python),
                     "python_sha256": sha(self.python), "python_version": versions[0],
                     "versions": versions[1] if len(versions) > 1 else None,
                     "env3_freeze_sha256": sha(freeze)},
            "gpu": {**gpu, "compute_processes_start": on_card},
            "lease": {"path": str(self.lock_path), "fd": self.lease_fd, "acquired_utc": utc()},
            "harness": {"root": str(self.harness), "commit": harness_head,
                        "clean": True, "pin": HARNESS_PIN},
            "code": self.code,
            "cpuset": self.args.cpus,
            "label_read": False,
            "partition_open": False,
            "sft_step": False,
            "gpu_training": False,
        }
        write_json(self.cap / "host_receipt.json", self.record)
        print(f"HOST {self.record['host']['hostname']} card {self.gpu_index} {self.gpu_uuid} "
              f"python {versions[0]}", flush=True)

        # Real published origin, clean checkout of CODE.
        self.real = self.cap / "paper_real"
        clone = run(["git", "clone", "--quiet", str(REPO_URL), str(self.real)], timeout=1800)
        if clone.returncode:
            raise SystemExit(f"STOP: cannot clone published repository: {clone.stderr.strip()[:400]}")
        git(self.real, "checkout", "--quiet", "--detach", self.code)
        if rev(self.real) != self.code:
            raise SystemExit("STOP: real clone is not at CODE")
        if git(self.real, "status", "--porcelain", "--untracked-files=no").stdout.strip():
            raise SystemExit("STOP: real clone has tracked modifications")
        write_json(self.cap / "real_clone.json", {
            "path": str(self.real), "commit": rev(self.real),
            "tracking_main": rev(self.real, "refs/remotes/origin/main"),
            "origin": git(self.real, "remote", "get-url", "origin").stdout.strip(),
        })

        specs = self.cap / "specs"
        specs.mkdir()
        empty_spec = specs / "empty.json"
        empty_spec.write_text(json.dumps({"schema": "trackp_p4_phase2_data/v1",
                                          "paper_commit": self.code, "sources": {}},
                                         indent=1, sort_keys=True) + "\n", encoding="utf-8")

        # 1. Real published origin, exact code, fresh attempt.
        real = self.call("published_origin", self.real, empty_spec)
        self.expect(real, 0)
        payload = real["_payload"] or {}
        if (payload.get("schema") != "trackp_p4_phase2_guard_preflight/v1"
                or payload.get("label") != "ENGINEERING_ONLY"
                or payload.get("paper_commit") != self.code
                or payload.get("opened_label_files") != 0
                or not HEX64.fullmatch(str(payload.get("spec_sha256")))
                or not COMMIT.fullmatch(str(payload.get("published_main")))
                or not isinstance(payload.get("protected_sha256"), dict)
                or not payload["protected_sha256"]
                or not source_ok(payload.get("source_label_tree_entry"))):
            raise SystemExit(f"STOP: published-origin receipt is incomplete: {payload}")
        if not git(self.real, "merge-base", "--is-ancestor", self.code,
                   payload["published_main"], check=False).returncode == 0:
            raise SystemExit("STOP: published main is not a descendant of CODE")
        print(f"PASS published_origin published_main={payload['published_main']} "
              f"tracking={payload['tracking_main']}", flush=True)

        # 2. Isolated throwaway origin for the guard matrix.
        self.seed_fixture()

        paper, mutant = self.isolated_case(
            "plan_append", append_plan, "fixture: additions-only PLAN growth")
        got = self.call("plan_append", paper, empty_spec)
        self.expect(got, 0)
        got_payload = got["_payload"] or {}
        if (got_payload.get("published_main") != mutant
                or got_payload.get("tracking_main") != self.code
                or got_payload.get("pinned_plan_sha256") == got_payload.get("published_plan_sha256")):
            raise SystemExit(f"STOP: additions-only PLAN case did not advance exactly the published side: {got_payload}")
        print(f"PASS plan_append published={mutant} tracking={self.code}", flush=True)

        for name, mutate, message, needle, add_all in (
            ("plan_changed", change_plan_line, "fixture: changed pinned PLAN line",
             "removed or changed a pinned P.4 PLAN line", True),
            ("classification_changed",
             lambda w: flip_byte(w, "results/r1/evidence/C3_sweep_classification_20261028.json"),
             "fixture: changed classification authority",
             "differs from evidence authority: results/r1/evidence/C3_sweep_classification_20261028.json", True),
            ("freeze_changed",
             lambda w: flip_byte(w, "docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md"),
             "fixture: changed signed freeze record",
             "differs from evidence authority: docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md", True),
            ("split_changed", lambda w: flip_byte(w, "r1/c3/splits/c3_p3_split_v2.json"),
             "fixture: changed split authority",
             "differs from evidence authority: r1/c3/splits/c3_p3_split_v2.json", True),
            ("source_label_changed", synthetic_label_entry,
             "fixture: original source label tree entry points at a synthetic object",
             "source label block differs", False),
        ):
            paper, mutant = self.isolated_case(name, mutate, message, add_all=add_all)
            got = self.call(name, paper, empty_spec)
            self.expect(got, 2, needle)
            print(f"REFUSED {name} rc={got['rc']}", flush=True)

        # 3. Failed fetch and checkout mismatch.
        paper, _ = self.isolated_case(
            "unreachable_origin",
            lambda w: (w / "fixture_marker.txt").write_text("noop\n", encoding="utf-8"),
            "fixture: marker for unreachable-origin case")
        git(paper, "remote", "set-url", "origin", str(self.cap / "unreachable.git"), check=False)
        got = self.call("unreachable_origin", paper, empty_spec)
        self.expect(got, 2, "could not fetch published origin/main")
        print("REFUSED unreachable_origin", flush=True)

        parent = rev(self.real, f"{self.code}^")
        mismatch_spec = specs / "checkout_mismatch.json"
        mismatch_spec.write_text(json.dumps({"schema": "trackp_p4_phase2_data/v1",
                                             "paper_commit": parent, "sources": {}},
                                            indent=1, sort_keys=True) + "\n", encoding="utf-8")
        got = self.call("checkout_mismatch", self.real, mismatch_spec)
        self.expect(got, 2, "phase-2 checkout differs from the pinned commit")
        print("REFUSED checkout_mismatch", flush=True)

        # 4. Metadata-only receipt probes: positive with absent partition bodies.
        root, syn_spec = self.synthetic_world("positive")
        got = self.call("synthetic_receipts", self.real, syn_spec)
        self.expect(got, 0)
        payload = got["_payload"] or {}
        probes = payload.get("metadata_receipt_probes") or {}
        if set(probes) != set(SOURCE_TIER) or payload.get("opened_label_files") != 0:
            raise SystemExit(f"STOP: metadata receipt probes incomplete: {payload}")
        for source in SOURCE_TIER:
            if not HEX64.fullmatch(str(probes[source].get("partition_sha256"))):
                raise SystemExit(f"STOP: probe {source} has no partition digest")
            absent = root / "release" / source / "traindev" / PARTITION
            if absent.exists():
                raise SystemExit(f"STOP: synthetic partition body exists: {absent}")
        print(f"PASS synthetic_receipts probes={sorted(probes)}", flush=True)

        # 5. Changed receipt bytes, wrong stage, wrong output roster.
        for name, mutate_receipt in (
            ("receipt_bytes_changed", "bytes"),
            ("receipt_wrong_stage", "stage"),
            ("receipt_wrong_outputs", "outputs"),
        ):
            if name == "receipt_bytes_changed":
                root, spec = self.synthetic_world(name)
                path = root / "release" / "sweep1" / "traindev" / "RECEIPT.json"
                path.write_text(path.read_text(encoding="utf-8") + " ", encoding="utf-8")
            elif name == "receipt_wrong_stage":
                root, spec = self.synthetic_world(name, stage="test")
            else:
                root, spec = self.synthetic_world(name, extra_output=True)
            got = self.call(name, self.real, spec)
            self.expect(got, 2, "altered or out-of-scope train/dev receipt")
            print(f"REFUSED {name}", flush=True)

        # 6. Evidence command with synthetic authorities and no signed phase-2 launch row.
        _, evidence_spec = self.synthetic_world("evidence_unsigned_launch")
        absent = self.cap / "cases" / "evidence_unsigned_launch" / "out_absent"
        got = self.call("evidence_unsigned_launch", self.real, evidence_spec, evidence=True,
                        out=absent, receipt=self.cap / "cases" / "published_origin" / "receipt.json")
        self.expect(got, 2, "exact signed P.4 phase-2 launch row is missing")
        if absent.exists():
            raise SystemExit("STOP: evidence command created its output before the signed phase-2 launch row")
        print("REFUSED evidence_unsigned_launch (no output created)", flush=True)

        # 7. Verdict and captures.
        expected_rc = {"published_origin": 0, "plan_append": 0, "synthetic_receipts": 0}
        refused = {"plan_changed", "classification_changed", "freeze_changed", "split_changed",
                   "source_label_changed", "unreachable_origin", "checkout_mismatch",
                   "receipt_bytes_changed", "receipt_wrong_stage", "receipt_wrong_outputs",
                   "evidence_unsigned_launch"}
        for case in self.cases:
            want = expected_rc.get(case["case"], 2)
            if case["rc"] != want:
                raise SystemExit(f"STOP: final verdict sees {case['case']} rc {case['rc']} != {want}")
        if {c["case"] for c in self.cases if c["rc"] == 2} != refused:
            raise SystemExit("STOP: refused-case set differs from the declared matrix")

        gpu_end = gpu_inventory(self.gpu_index)
        end_apps = [a for a in compute_apps() if a["gpu_uuid"] == self.gpu_uuid]
        self.record.update({
            "finished_utc": utc(),
            "wall_clock_s": round(time.time() - started, 1),
            "gpu_end": {**gpu_end, "compute_processes_end": end_apps},
            "real_preflight_receipt": str(self.cap / "cases" / "published_origin" / "receipt.json"),
            "real_preflight_receipt_sha256": sha(self.cap / "cases" / "published_origin" / "receipt.json"),
            "cases": self.cases,
            "result": "PASS",
            "empty_source_spec": {"path": str(empty_spec), "sha256": sha(empty_spec),
                                  "keys": ["paper_commit", "schema", "sources"]},
        })
        write_json(self.cap / "preflight_record.json", self.record)
        # Seal only the captures, not the cloned repositories or fixture worktrees.
        files: list[Path] = []
        for root in (self.cap / "cases", self.cap / "specs", self.cap / "synthetic",
                     self.cap / "host_receipt.json", self.cap / "real_clone.json",
                     self.cap / "preflight_record.json"):
            if root.is_file():
                files.append(root)
            elif root.is_dir():
                files.extend(path for path in root.rglob("*") if path.is_file())
        sums = [f"{sha(path)}  {path.relative_to(self.cap)}"
                for path in sorted(files) if path.name != "SHA256SUMS.txt"]
        (self.cap / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
        print(f"RESULT PASS cases={len(self.cases)} receipt={self.record['real_preflight_receipt_sha256']} "
              f"wall={self.record['wall_clock_s']}s", flush=True)
        return 0


def source_ok(tree_entry: str | None) -> bool:
    expected = f"100644 blob {SOURCE_BLOB}\t{SOURCE_BLOCK}"
    return isinstance(tree_entry, str) and tree_entry.strip() == expected


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True)
    ap.add_argument("--cap", required=True)
    ap.add_argument("--python", required=True)
    ap.add_argument("--harness", required=True)
    ap.add_argument("--gpu-index", required=True, type=int)
    ap.add_argument("--gpu-uuid", required=True)
    ap.add_argument("--lock", default="/data1/zli538/r1_locks/gpu2.lock")
    ap.add_argument("--cpus", default="0-7")
    args = ap.parse_args(argv)
    return Preflight(args).run()


if __name__ == "__main__":
    raise SystemExit(main())
