"""Authority and same-job checks for the D.3b A3/A5 campaign entry."""
from __future__ import annotations

import hashlib
from http.client import HTTPConnection, HTTPException
from importlib.metadata import PackageNotFoundError, version
import json
import math
import os
from pathlib import Path
import pwd
import re
import subprocess
import sys
from urllib.parse import urlsplit

from r1.c3.analysis_guard import refuse_sealed
from r1.c3.arms_freeze import refuse_input_path
from r1.c3.d3 import job_gpu
from r1.c3.d3.endpoint_guard import HostProbe, server_route, verify_endpoint
from r1.c3.d3.launch import LaunchStop
from r1.c3.serve import sha256_file

ROOT = Path(__file__).resolve().parents[3]
PLAN = "docs/r1/PLAN.md"
NOTE = re.compile(r"docs/r1/authorizations/d3b_[0-9]{8}\.md")
LAUNCH_ROW = "R1-D3B-LAUNCH"
ENV_ROW = "R1-D3B-ENV"
ADA_MODEL = "NVIDIA RTX 6000 Ada Generation"


def require(condition, message):
    if not condition:
        raise LaunchStop(message)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def published_main(root):
    remote = git(root, "ls-remote", "origin", "refs/heads/main").decode().split()
    require(len(remote) == 2 and remote[1] == "refs/heads/main", "cannot resolve published origin/main")
    require(git(root, "rev-parse", "refs/remotes/origin/main").decode().strip() == remote[0],
            "refresh origin/main before checking D.3b authority")
    return remote[0]


def published_bytes(root, commit, relative, directory):
    path = Path(relative)
    require(not path.is_absolute() and ".." not in path.parts and path.is_relative_to(directory),
            f"D.3b authority file must be under {directory}")
    refuse_sealed(path)
    refuse_input_path(path)
    return git(root, "show", f"{commit}:{path.as_posix()}")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def note_fields(raw):
    blocks = re.findall(r"^\x60\x60\x60text\n(.*?)^\x60\x60\x60$", raw.decode(), re.M | re.S)
    require(len(blocks) == 1, "the D.3b note must carry one text key block")
    pairs = [line.split(": ", 1) for line in blocks[0].splitlines()]
    fields = dict(pairs)
    require(len(fields) == len(pairs), "duplicate D.3b note key")
    expected = {"approved": "true", "label": "EVIDENCE", "phase": "d3b_closed_loop",
                "a6_entered": "false", "sidecar_decision": "R1-D3B-SIDECAR",
                "sidecar_route": "ada_direct_p4_venv_same_job"}
    require(all(fields.get(key) == value for key, value in expected.items()),
            "D.3b needs the signed two-arm Ada note")
    require(fields.get("signed_by") == "author", "the published D.3b note lacks the author's signature")
    return fields


def plan_row(plan, key, *pins):
    from r1.scripts.plan_row_check import plan_rows

    rows = [line for line in plan_rows(plan.decode()) if line.startswith(f"| {key} | ")]
    require(len(rows) == 1 and all(f"`{pin}`" in rows[0] for pin in pins),
            f"published PLAN §10 does not bind {key} to the exact inputs")


def read_pinned(path, sha, what):
    path = Path(path)
    refuse_sealed(path)
    refuse_input_path(path)
    raw = path.read_bytes()
    require(digest(raw) == sha, f"{what} differs from its signed SHA-256")
    return raw


def verify_checkout(root, main, fields):
    code = fields["paper_commit"]
    require(re.fullmatch(r"[a-f0-9]{40}", code), "D.3b needs a full paper commit")
    require(git(root, "rev-parse", "HEAD").decode().strip() == code, "D.3b checkout is not the signed paper pin")
    git(root, "merge-base", "--is-ancestor", code, main)
    require(not git(root, "status", "--porcelain", "--untracked-files=all", "--", "r1").strip(),
            "D.3b executing code differs from the signed checkout")
    ignored = git(root, "ls-files", "--others", "--ignored", "--exclude-standard", "--", "r1")
    require(not any(Path(name).suffix in {".py", ".so", ".pyd", ".dylib"}
                    for name in ignored.decode().splitlines()),
            "ignored executable files can shadow reviewed D.3b imports")
    review = published_bytes(root, main, fields["review_path"], "docs/r1/reviews")
    require(digest(review) == fields["review_sha256"], "D.3b published review differs from the signed note")
    lines = set(review.decode().splitlines())
    require(f"Code-Commit: {code}" in lines and bool(lines & {"Verdict: ACCEPTED", "Verdict: ACCEPTED WITH MINORS"}),
            "published independent review does not accept the exact D.3b code")


def verify_environment_receipt(env, manifest, deployment):
    route = manifest.raw["route"]
    extension = route["environment"]["extension_proposal"]
    lock = extension["lock"]["sha256"]
    a3_receipt = extension["a3_train_dev_reproduction"]["sha256"]
    max_diff = env.get("a3_max_abs_diff")
    require(env.get("schema") == "r1_d3b_campaign_environment/v1"
            and env.get("lock_sha256") == lock
            and env.get("a3_reproduction_receipt_sha256") == a3_receipt
            and env.get("a3_booster_sha256") == deployment["a3"]["checkpoint"]["sha256"]
            and env.get("a3_calibration_sha256") == deployment["a3"]["calibration"]["sha256"]
            and env.get("a3_train_dev_only") is True
            and env.get("a3_deterministic") is True
            and type(max_diff) in (float, int) and math.isfinite(max_diff) and 0 <= max_diff <= 1e-12,
            "D.3b needs the approved overlay and deterministic A3 train/dev receipt")


def verify_receipts(env, smoke, fields, manifest, deployment):
    verify_environment_receipt(env, manifest, deployment)
    route = manifest.raw["route"]
    require(smoke.get("schema") == "r1_d3b_same_job_smoke/v1" and smoke.get("status") == "PASS"
            and smoke.get("cases_passed") == list(range(1, 10))
            and smoke.get("arms_frozen_sha256") == fields["arms_frozen_record_sha256"]
            and smoke.get("campaign_environment_receipt_sha256") == fields["campaign_environment_receipt_sha256"]
            and smoke.get("paper_commit") == fields["paper_commit"]
            and smoke.get("harness_commit") == manifest.harness_commit
            and smoke.get("sidecar_runtime") == route["sidecar_runtime"],
            "D.3b needs the nine-case same-job smoke on the frozen code and environment")
    usage = smoke.get("manager_usage", {})
    require(all(type(usage.get(key)) is int and usage[key] > 0
                for key in ("prompt_tokens", "completion_tokens")),
            "D.3b smoke lacks positive manager event token usage")


def read_authority(args, manifest, launch, *, root=ROOT):
    require(args.d3b_note and NOTE.fullmatch(args.d3b_note), "stage b requires a canonical signed D.3b note path")
    require(all((args.d3b_deployment, args.d3b_roster, args.d3b_record, args.d3b_artifacts)),
            "stage b requires the bound deployment, roster, frozen record and artifacts")
    require(launch["launcher"] == "ssh" and launch["host"] == "ucrtasl"
            and manifest.stage == "b" and tuple(manifest.arms) == ("A3", "A5")
            and manifest.campaign_model == ADA_MODEL, "stage b is the signed two-arm direct Ada deployment")
    main = published_main(root)
    note = published_bytes(root, main, args.d3b_note, "docs/r1/authorizations")
    fields = note_fields(note)
    plan = published_bytes(root, main, PLAN, "docs/r1")
    plan_row(plan, LAUNCH_ROW, args.d3b_note, digest(note), fields["paper_commit"])
    route_env = manifest.raw["route"]["environment"]
    extension = route_env["extension_proposal"]
    lock_sha = extension["lock"]["sha256"]
    m6 = extension["a3_train_dev_reproduction"]
    plan_row(plan, ENV_ROW, lock_sha)
    require(fields["a3_environment_reproduction_sha256"] == m6["sha256"]
            and digest(published_bytes(root, main, m6["path"], "docs/r1/reports")) == m6["sha256"],
            "published A3 environment comparison does not match the signed D.3b binding")
    require(fields["run_id"] == launch["retry_ledger"]["run_id"]
            and fields["harness_commit"] == manifest.harness_commit
            and fields["constants_file_sha256"] == manifest.constants.sha256
            and fields["predeclaration_sha256"] == manifest.predeclaration.sha256,
            "run, harness, constants or rev 7 pin differs from the signed D.3b note")
    verify_checkout(root, main, fields)
    deployment = json.loads(read_pinned(args.d3b_deployment, fields["deployment_manifest_sha256"], "deployment"))
    require(deployment["production_run_id"] == fields["run_id"] and deployment["a6_entered"] is False
            and deployment["arms_frozen_sha256"] == fields["arms_frozen_record_sha256"]
            and deployment["campaign_manifest"]["sha256"] == launch["manifest"]["sha256"],
            "D.3b deployment is unfinalized or differs from the signed binding")
    require(deployment["constants"]["sha256"] == manifest.constants.sha256
            and deployment["predeclaration"]["sha256"] == manifest.predeclaration.sha256
            and deployment["frozen_analysis"]["sha256"] == fields["analysis_sha256"]
            and deployment["frozen_analysis_tests"]["sha256"] == fields["analysis_tests_sha256"],
            "D.3b frozen constants, pre-declaration or analysis differ from the launch note")
    a3, a5, pairing = deployment["a3"], deployment["a5"], deployment["pairing"]
    comparisons = {
        "a3_model_calibration_sha256s": (a3["checkpoint"]["sha256"], a3["calibration"]["sha256"]),
        "a5_adapter_head_calibration_sha256s": (
            a5["adapter_file_sha256"], a5["heads_file_sha256"], a5["calibration"]["sha256"],
        ),
        "d3a_sealed_table_analysis_sha256s": (pairing["D3a_outcome"]["sha256"], pairing["D3a_analysis"]["sha256"]),
    }
    require(all(fields[key].split() == list(pins) for key, pins in comparisons.items())
            and fields["d3a_run_id"] == deployment["d3a_run_id"],
            "D.3b prior or D.3a pairing pins differ from the signed note")
    roster = json.loads(read_pinned(args.d3b_roster, deployment["chunk_roster"]["sha256"], "chunk roster"))
    verify_roster(roster, fields["run_id"], manifest.nodes, launch)
    frozen = published_bytes(root, main, fields["arms_frozen"], "docs/r1")
    require(digest(frozen) == fields["arms_frozen_record_sha256"], "arms-frozen record is absent from published main")
    read_pinned(args.d3b_record, fields["arms_frozen_record_sha256"], "staged arms-frozen record")
    receipts = {}
    for name in ("campaign_environment_receipt", "same_job_smoke_receipt"):
        raw = published_bytes(root, main, fields[name], "docs/r1/reports")
        require(digest(raw) == fields[f"{name}_sha256"], f"published {name} differs from the signed D.3b note")
        receipts[name] = json.loads(raw)
    env, smoke = receipts["campaign_environment_receipt"], receipts["same_job_smoke_receipt"]
    verify_receipts(env, smoke, fields, manifest, deployment)
    return fields, deployment, env


def verify_roster(roster, run_id, nodes, launch):
    rows = roster["rows"]
    require(roster["production_run_id"] == run_id and roster["a6_entered"] is False
            and roster["chunks"] == len(rows) == 14 and roster["campaigns"] == 252
            and {(row["arm"], row["node"]) for row in rows} == {(arm, node) for arm in ("A3", "A5") for node in nodes},
            "D.3b roster differs from the 14 declared A3/A5 chunks")
    expected = {"stage": "b", "W": 20, "llm_cap": 80, "repetition": 0,
                "instance_seeds": list(range(6201, 6219)), "campaign_model": ADA_MODEL}
    require(all(all(row[k] == v for k, v in expected.items()) for row in rows),
            "D.3b roster does not preserve the paired instance and budget settings")
    keys = ("stage", "arm", "node", "W", "llm_cap", "repetition", "instance_seeds")
    require(any(all(row[key] == launch[key] for key in keys) for row in rows),
            "launch is not a chunk in the signed D.3b roster")


def environment_tree_sha256(root):
    """Use the rev 7 Ada shim hash method for both entered environments."""
    command = "find . -type f ! -path '*/__pycache__/*' -print0 | sort -z | xargs -0 sha256sum | sha256sum"
    return subprocess.check_output(["bash", "-o", "pipefail", "-c", command], cwd=root).decode().split()[0]


def verify_campaign_environment(route, env):
    runtime = route["environment"]
    interpreter = Path(runtime["interpreter"]).resolve()
    shim = Path(runtime["pythonpath_audit_shim"])
    overlay = Path(env["overlay_path"])
    for path in (shim, overlay):
        refuse_sealed(path)
        refuse_input_path(path)
    require(Path(sys.executable) == Path(runtime["python"])
            and Path(sys.executable).resolve() == interpreter
            and sha256_file(interpreter) == runtime["interpreter_sha256"],
            "D.3b interpreter differs from rev 7")
    require(os.environ.get("PYTHONPATH") == os.pathsep.join(map(str, (shim, overlay))),
            "D.3b campaign must inherit the audit shim first and the approved overlay second")
    require(environment_tree_sha256(shim) == runtime["shim_tree_sha256"]
            and environment_tree_sha256(overlay) == env["overlay_tree_sha256"],
            "D.3b campaign shim or installed overlay bytes differ")
    for package, expected in (runtime["packages"] | runtime["learned_dependencies"]).items():
        try:
            require(version(package) == expected, f"D.3b package version differs for {package}")
        except PackageNotFoundError as exc:
            raise LaunchStop(f"D.3b campaign package is missing: {package}") from exc
    job_gpu.check_cpu_binding(route)


def verify_sidecar(probe, url, pid, lease, expected_digest):
    from r1.c3.d3_sidecar import SidecarLost, SidecarPinMismatch, sidecar_url

    route = urlsplit(url)
    require(route.port is not None and sidecar_url(route.port, route.hostname) == url,
            "D.3b sidecar must use its signed loopback endpoint")
    if not probe.alive(pid):
        raise SidecarLost("the job's A5 sidecar is absent")
    listeners = probe.listener_pids(route.port)
    require(listeners == [pid] and probe.server_holds_lease(pid, lease),
            "the A5 health endpoint is outside the job's PID or GPU lease")
    http = HTTPConnection(route.hostname, route.port, timeout=probe.timeout)
    try:
        http.request("GET", "/health")
        response = http.getresponse()
        payload = json.loads(response.read(4096))
        require(response.status == 200 and payload["status"] == "ok", "the A5 health endpoint is not ready")
    except OSError as exc:
        raise SidecarLost("the job's A5 health endpoint is unreachable") from exc
    except HTTPException as exc:
        raise LaunchStop("the A5 health endpoint returned invalid HTTP") from exc
    finally:
        http.close()
    if payload.get("digest") != expected_digest:
        raise SidecarPinMismatch(f"the A5 health digest {payload.get('digest')!r} differs from {expected_digest!r}")
    return {"http_status": response.status, "digest": payload["digest"], "status": payload["status"], "pid": pid}


def verify_services(args, manifest, launch, observed, prior, *, probe=None):
    """Recheck job ownership, GPU isolation and both endpoints without scoring."""
    from r1.c3.d3_sidecar import SidecarLost

    probe = probe or HostProbe(ss_bin="ss", nvidia_smi_bin="nvidia-smi", proc_root="/proc")
    lease, uuid = launch["lease_path"], observed["gpu_uuid"]
    route = manifest.raw["route"]
    require(route["host"] == launch["host"]
            and pwd.getpwuid(os.getuid()).pw_name == route["account"],
            "D.3b campaign is outside the signed Ada account")
    require(launch["scope"] == observed["scope"] == route["scope"],
            "D.3b campaign scope differs from the signed Ada route")
    require(args.job_pid and args.proposer_pid and args.job_pid != args.proposer_pid,
            "D.3b requires the live supervisor and proposer PIDs")
    services = [args.proposer_pid]
    if launch["arm"] == "A5":
        require(args.sidecar_pid and args.sidecar_pid not in (args.job_pid, args.proposer_pid),
                "A5 requires the distinct same-job sidecar PID")
        if not probe.alive(args.sidecar_pid):
            raise SidecarLost("the job's A5 sidecar is absent")
        services.append(args.sidecar_pid)
        require(urlsplit(route["sidecar_url"]).port != urlsplit(manifest.proposer_base_url).port,
                "the signed proposer and sidecar endpoints must have separate ports")
    else:
        require(args.sidecar_pid is None, "A3 does not acquire an A5 sidecar")
    job_gpu.leased_environment(lease, uuid, probe=probe)
    job_gpu.check_job(probe, uuid, args.job_pid, services, include_pid=os.getpid())
    # Card identity comes from the admitted attempt and live reservation; the
    # signed common manifest fixes the server command, CPU set and GPU class.
    configured = {**manifest.raw, "route": {**route, "gpu_uuid": uuid, "gpu_lease_path": lease}}
    parsed = urlsplit(manifest.proposer_base_url)
    require(parsed.scheme == "http" and parsed.hostname == "127.0.0.1" and parsed.path == "/v1",
            "D.3b proposer URL must be the manifest's local server")
    verify_endpoint(manifest=configured, observed=observed, server_pid=args.proposer_pid,
                    lease_path=lease, host=parsed.hostname, port=parsed.port, probe=probe)
    argv = (Path(probe.proc_root) / str(args.proposer_pid) / "cmdline").read_bytes().split(b"\0")
    require(argv[1:-1] == [os.fsencode(arg) for arg in route["server_argv"][1:]],
            "live proposer arguments differ from the signed Ada route")
    if launch["arm"] == "A5":
        verify_sidecar(probe, route["sidecar_url"], args.sidecar_pid, lease, prior.digest)


def learned_factory(args, manifest, launch, observed):
    """Bind the authorized prior and check co-residence before each campaign."""
    from r1.c3.d3.adapter import LearnedArm, check_harness, check_pinned_files, load_constants, make_campaign_factory
    from r1.c3.d3.learned import bind_a5, check_deployment_prior, load_a3
    from r1.c3.d3_sidecar import SidecarLost
    from r1.harness import harness_commit, harness_root

    fields, deployment, env = read_authority(args, manifest, launch)
    require(args.repo_root is None or Path(args.repo_root).resolve() == ROOT, "D.3b inputs must use the signed repo")
    check_pinned_files(manifest, repo_root=ROOT)
    verify_campaign_environment(manifest.raw["route"], env)
    route = manifest.raw["route"]
    server = server_route(route["server_argv"])
    require(sha256_file(route["server_argv"][0]) == route["llama_server_sha256"]
            and sha256_file(server["model_path"]) == manifest.proposer_model_sha256,
            "D.3b proposer binary or model bytes differ from the signed route")
    harness = Path(args.harness_root) if args.harness_root is not None else harness_root()
    check_harness(manifest, harness_commit(harness))
    stage_inputs = (Path(args.d3b_record), fields["arms_frozen_record_sha256"], Path(args.d3b_artifacts))
    arm = launch["arm"]
    require(arm in manifest.arms, "launch arm is outside the signed A3/A5 stage")
    url = None
    if arm == "A3":
        require(args.d3b_base is None and args.d3b_host_config is None, "A3 takes no A5 artifacts")
        prior = load_a3(*stage_inputs)
    else:
        require(args.d3b_base and args.d3b_host_config, "A5 needs its exact base and P.4 host config")
        prior = bind_a5(*stage_inputs, base=Path(args.d3b_base), host_config=Path(args.d3b_host_config))
        url = manifest.raw["route"]["sidecar_url"]
    check_deployment_prior(deployment, arm, prior)

    def check_live():
        verify_services(args, manifest, launch, observed, prior)

    try:
        check_live()
    except SidecarLost as exc:
        raise LaunchStop("A5 sidecar had not passed its initial same-job health check") from exc
    constants = load_constants(manifest, repo_root=ROOT)
    factory = make_campaign_factory(manifest, constants, harness=harness,
                                    learned={arm: LearnedArm(arm, prior, sidecar_url=url)})

    def guarded_factory(*factory_args):
        check_live()
        return factory(*factory_args)

    return guarded_factory, check_live
