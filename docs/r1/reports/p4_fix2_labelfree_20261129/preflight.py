#!/usr/bin/env python3
"""Label-free P.4 phase-1 production-path preflight for the second data-authority guard.

Task compute/20261129-15, R1-P4-GUARD-FIX-2 (3).  Runs the reviewed P.4 launch path from the
fixed code commit up to, not including, any label read:

  identity -> clone -> Ada venv -> env3 freeze -> configs -> harness -> table -> release
  metadata -> weights/tokenizer staging -> sft-data authority calls -> refusals

The authority calls go through the real ``trackp.py sft-data`` command.  ``sft_data.load_table``
is replaced in-process with a sentinel, so each call stops immediately after the published-
authority guard and before the table or label file is opened.  Both production argument forms
(the real sweep-1 train/dev route and the synthetic route) are exercised.

The "main moved after the clone" property is simulated with a local bare publisher built from
the job's own clone.  The clone keeps its clone-time tracking ref; the publisher's main advances
with an additions-only PLAN commit, then with changed authority files.  No real remote is
written, and no label content is read.

Run on Ada as zli538 from the fixed code checkout:

    P4_VENV_PYTHON=/data1/zli538/paperb_p4_20261127/venv/bin/python \
    python3 preflight.py --repo-root <fixed checkout at the candidate commit> --spec <p4 spec> \
        --job-dir <fresh job dir> --gpu-index 4 --gpu-uuid GPU-... \
        --stage-inputs <previous attempt dir> --out preflight_record.json
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import io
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
        # Fail closed: an unreadable card census must not be read as "card empty".
        raise SystemExit(f"STOP: nvidia-smi compute-apps query failed rc={res.returncode}: "
                         f"{res.stderr.strip()[:300]}")
    rows = []
    for line in res.stdout.splitlines():
        parts = [x.strip() for x in line.split(",")]
        if len(parts) >= 3:
            rows.append({"gpu_uuid": parts[0], "pid": parts[1], "used_memory": parts[2]})
    return rows


def git_pub(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return sh(["git", "-C", str(repo), *args])


def publisher_commit(pub_work: Path, message: str, mutate, from_commit: str | None = None) -> str:
    """Apply ``mutate`` to the publisher worktree, commit, push main, and return the new commit.

    ``from_commit`` rewinds the *local synthetic* publisher (both the worktree and the bare
    fixture's main ref) to that commit first, so each refusal case branches from the same
    additions-only base and the fixture push stays fast-forward.  This is not a force push to
    the real repository: the fixture is a bare repository inside the job directory.
    """
    if from_commit is not None:
        bare = pub_work.parent / "publisher.git"
        reset_work = git_pub(pub_work, "reset", "--quiet", "--hard", from_commit)
        reset_bare = sh(["git", "-C", str(bare), "update-ref", "refs/heads/main", from_commit])
        for name, res in (("worktree", reset_work), ("bare ref", reset_bare)):
            if res.returncode:
                raise SystemExit(f"STOP: publisher fixture reset of {name} failed: "
                                 f"{res.stderr.strip()[:300]}")
    mutate(pub_work)
    add = git_pub(pub_work, "add", "-A")
    if add.returncode:
        raise SystemExit(f"STOP: publisher git add failed: {add.stderr.strip()[:300]}")
    commit = git_pub(pub_work, "commit", "--quiet", "-m", message)
    if commit.returncode:
        raise SystemExit(f"STOP: publisher git commit failed: {commit.stderr.strip()[:300]}")
    head = git_pub(pub_work, "rev-parse", "HEAD").stdout.strip()
    push = git_pub(pub_work, "push", "--quiet", "origin", "HEAD:refs/heads/main")
    if push.returncode:
        raise SystemExit(f"STOP: publisher git push failed: {push.stderr.strip()[:300]}")
    return head


def append_plan_line(work: Path) -> None:
    plan = work / "docs/r1/PLAN.md"
    with plan.open("a", encoding="utf-8") as fh:
        fh.write("<!-- preflight simulation: published main moved after the clone -->\n")


def flip_authority_byte(work: Path, rel: str) -> None:
    path = work / rel
    data = bytearray(path.read_bytes())
    if not data:
        raise SystemExit(f"STOP: authority file is empty: {rel}")
    data[0] ^= 1
    path.write_bytes(bytes(data))


def delete_plan_line(work: Path) -> None:
    plan = work / "docs/r1/PLAN.md"
    lines = plan.read_text(encoding="utf-8").splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.strip():
            del lines[i]
            break
    else:
        raise SystemExit("STOP: PLAN.md has no non-empty line to delete")
    plan.write_text("".join(lines), encoding="utf-8")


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
    from r1.scripts import trackp as trackp_mod  # noqa: E402  (fixed code)
    from r1.c3 import dataset as fixed_dataset  # noqa: E402
    from r1.c3.train import sft_data as SD  # noqa: E402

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
        "schema": "r1_p4_labelfree_preflight/2",
        "task": "compute/20261129-15",
        "guard_row": "R1-P4-GUARD-FIX-2 (3)",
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
        "table_loaded": False,
        "source_block_content_read": False,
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
        clone_main = git_pub(clone, "rev-parse", "refs/remotes/origin/main").stdout.strip()
        record["clone"]["tracking_main_at_clone"] = clone_main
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

    # The exact fixed-code guard entry points, by hash, so the record names the code under test.
    record["guard_code"] = {
        "dataset.py": sha(repo / "r1" / "c3" / "dataset.py"),
        "trackp.py": sha(repo / "r1" / "scripts" / "trackp.py"),
        "p4_lib.py": sha(repo / "r1" / "scripts" / "htcondor" / "trackp_p4" / "p4_lib.py"),
    }

    def sft_data_call(route: str) -> dict:
        """Run the real sft-data entry with load_table stubbed; return the guard outcome."""
        run = job / "out" / ("sft_data_synthetic" if route == "synthetic" else "sft_data")
        labels = "synthetic" if route == "synthetic" else str(
            part / "label_block.traindev.jsonl")
        argv = ["--config", str(clone / "r1/scripts/configs/trackp_ada_v1.json"),
                "sft-data", "--sft-config", str(clone / "r1/scripts/configs/trackp_sft.json"),
                "--table", record["table"]["table_dir"], "--table-pin", p4_lib.TABLE_PIN,
                "--sweep", str(clone / p4_lib.SWEEP_INDEX), "--paper-root", str(clone),
                "--classification", str(clone / p4_lib.CLASSIFICATION),
                "--labels", labels, "--label-sweep", "sweep1", "--run-dir", str(run),
                "--p4-phase1", "--label-freeze", str(clone / freeze["path"])]

        def label_boundary(*_a, **_k):
            raise RuntimeError("STOP: LABEL_BOUNDARY reached the table/label step")

        saved = SD.load_table
        SD.load_table = label_boundary
        saved_env = {key: os.environ.get(key) for key in
                     ("AR_HARNESS_ROOT", "HF_HOME", "HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE",
                      "PYTHONDONTWRITEBYTECODE", "PYTORCH_CUDA_ALLOC_CONF")}
        saved_cwd = os.getcwd()
        stderr = io.StringIO()
        stdout = io.StringIO()
        try:
            os.environ.update(p4_lib.offline_env(job, harness))
            os.chdir(job)
            with contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(stdout):
                rc = trackp_mod.main(argv)
        except SystemExit as exc:
            rc = exc.code if isinstance(exc.code, int) else 2
        finally:
            SD.load_table = saved
            os.chdir(saved_cwd)
            for key, value in saved_env.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value
        text = stderr.getvalue()
        return {
            "route": route,
            "argv": argv,
            "rc": rc,
            "label_boundary": "LABEL_BOUNDARY" in text,
            "stderr": "\n".join(text.strip().splitlines()[-4:]),
            "stdout": "\n".join(stdout.getvalue().strip().splitlines()[-2:]),
        }

    def authority_case(name: str, route: str, publisher_main: str | None,
                       expect: str) -> dict:
        got = sft_data_call(route)
        got["case"] = name
        got["expected"] = expect
        got["clone_tracking_main"] = git_pub(clone, "rev-parse", "refs/remotes/origin/main").stdout.strip()
        got["publisher_main"] = publisher_main or ""
        got["passed_to_label_boundary"] = got["label_boundary"]
        # Assert the refusal *reason*, not merely that the call did not reach the boundary: an
        # earlier version let a PLAN refusal stand in for a freeze refusal.
        if expect == "LABEL_BOUNDARY":
            if not got["label_boundary"]:
                raise SystemExit(f"STOP: {name} did not reach the label boundary: {got['stderr']}")
        elif got["label_boundary"] or expect not in got["stderr"]:
            raise SystemExit(f"STOP: {name} refused for the wrong reason (wanted {expect!r}): "
                             f"{got['stderr']}")
        return got

    # 1. Baseline: the true published main is still the clone-time tracking ref.
    clone_origin = git_pub(clone, "remote", "get-url", "origin").stdout.strip()
    m1 = git_pub(clone, "rev-parse", "refs/remotes/origin/main").stdout.strip()
    record["authority_cases"] = [
        authority_case("published_main_at_call", "synthetic", m1, "LABEL_BOUNDARY"),
        authority_case("published_main_at_call_real_route", "real", m1, "LABEL_BOUNDARY")]

    # 2. Build a local publisher whose main is M1, then move it.  The clone keeps its stale
    #    tracking ref; every sft-data call fetches the advertised main itself.
    pub = job / "publisher.git"
    init = sh(["git", "init", "--quiet", "--bare", str(pub)])
    if init.returncode:
        raise SystemExit(f"STOP: cannot create publisher: {init.stderr.strip()[:300]}")
    push = git_pub(clone, "push", "--quiet", str(pub), f"{m1}:refs/heads/main")
    if push.returncode:
        raise SystemExit(f"STOP: cannot seed publisher: {push.stderr.strip()[:300]}")
    pub_work = job / "publisher_work"
    clone_pub = sh(["git", "clone", "--quiet", "-b", "main", str(pub), str(pub_work)])
    if clone_pub.returncode:
        raise SystemExit(f"STOP: cannot clone publisher: {clone_pub.stderr.strip()[:300]}")
    if not (pub_work / "docs/r1/PLAN.md").is_file():
        raise SystemExit("STOP: publisher worktree has no PLAN.md")
    for key, value in (("user.email", "preflight@r1.invalid"), ("user.name", "P4 preflight")):
        git_pub(pub_work, "config", key, value)
    git_pub(clone, "remote", "set-url", "origin", str(pub))

    m2 = publisher_commit(pub_work, "preflight: additions-only PLAN growth", append_plan_line)
    record["authority_cases"].append(
        authority_case("main_moved_additions_only", "synthetic", m2, "LABEL_BOUNDARY"))
    record["authority_cases"].append(
        authority_case("main_moved_additions_only_real_route", "real", m2, "LABEL_BOUNDARY"))

    m3 = publisher_commit(pub_work, "preflight: change classification authority",
                          lambda w: flip_authority_byte(w, p4_lib.CLASSIFICATION))
    record["authority_cases"].append(authority_case(
        "changed_classification", "synthetic", m3,
        "differs from evidence authority: results/r1/evidence/C3_sweep_classification_20261028.json"))

    m4 = publisher_commit(pub_work, "preflight: delete a pinned PLAN line", delete_plan_line,
                          from_commit=m2)
    record["authority_cases"].append(authority_case(
        "deleted_plan_line", "synthetic", m4, "removed or changed a pinned P.4 PLAN line"))

    m5 = publisher_commit(pub_work, "preflight: change the signed freeze record",
                          lambda w: flip_authority_byte(w, freeze["path"]), from_commit=m2)
    record["authority_cases"].append(authority_case(
        "changed_freeze_record", "synthetic", m5,
        "differs from evidence authority: " + freeze["path"]))

    git_pub(clone, "remote", "set-url", "origin", str(job / "unreachable.git"))
    record["authority_cases"].append(authority_case(
        "unreachable_origin", "synthetic", None, "could not fetch published origin/main"))

    git_pub(clone, "remote", "set-url", "origin", clone_origin)
    record["publisher"] = {"path": str(pub), "seeded_from": clone_main, "seed_main": m1,
                           "moved_additions_only": m2, "changed_classification": m3,
                           "deleted_plan_line": m4, "changed_freeze_record": m5}

    # 3. The cases must show: both routes reach the label boundary before any move and after an
    #    additions-only move; every changed-authority case is refused at the guard.
    passed = [c for c in record["authority_cases"] if c["passed_to_label_boundary"]]
    refused = [c for c in record["authority_cases"] if not c["passed_to_label_boundary"]]
    expected_pass = {"published_main_at_call", "published_main_at_call_real_route",
                     "main_moved_additions_only", "main_moved_additions_only_real_route"}
    expected_refused = {"changed_classification", "deleted_plan_line", "changed_freeze_record",
                        "unreachable_origin"}
    if {c["case"] for c in passed} != expected_pass:
        raise SystemExit(f"STOP: guard did not pass exactly the expected cases: "
                         f"{sorted(c['case'] for c in passed)}")
    if {c["case"] for c in refused} != expected_refused:
        raise SystemExit(f"STOP: guard did not refuse exactly the expected cases: "
                         f"{sorted(c['case'] for c in refused)}")
    if any(c["clone_tracking_main"] != m1 for c in record["authority_cases"]):
        raise SystemExit("STOP: the clone tracking ref moved; the stale-clone property was not held")
    record["stale_clone"] = {
        "tracking_main": m1,
        "published_main_after_move": m2,
        "tracking_ref_unchanged": True,
        "property": "additions-only main growth accepted from a stale clone-time tracking ref",
    }
    record["steps"].append("sft_data_authority_cases")
    record["steps"].append("changed_authority_refusals")

    record["card_processes_end"] = [a for a in nvidia_compute_apps() if a["gpu_uuid"] == args.gpu_uuid]
    record["finished_utc"] = utc()
    record["wall_clock_s"] = round(time.time() - started, 1)
    record["result"] = "PASS"
    out_path.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (job / "SHA256SUMS").write_text(
        "\n".join(f"{sha(path)}  {path.name}" for path in (out_path,)) + "\n", encoding="utf-8")
    print(f"PASS: label-free P.4 second-guard preflight; fixed code {record['fixed_code']['commit']}; "
          f"clone {record['clone']['commit']}; tracking main {m1}; moved main {m2}; "
          f"table {record['table']['table_sha256']['proposals.jsonl']}; "
          f"staging {len(record['staging']['weights'])} weight files; "
          f"authority {len(passed)} PASS + {len(refused)} REFUSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
