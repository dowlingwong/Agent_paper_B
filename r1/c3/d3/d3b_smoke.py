"""Run the official label-free D.3b nine-case same-job smoke on Ada."""
from __future__ import annotations

import argparse
from fnmatch import fnmatch
from http.client import HTTPConnection, HTTPException
import json
import math
import os
from pathlib import Path
import pwd
import re
import signal
import socket
import subprocess
import sys
from threading import Event, Thread
import time
from urllib.parse import urlsplit

from r1.c3.d3 import adapter, job_gpu, learned
from r1.c3.d3.campaign_chunk import _write_json, sha256sums
from r1.c3.d3.d3b_launch import (ADA_MODEL, digest, git, plan_row, published_bytes, published_main, read_pinned,
                                 require, verify_campaign_environment, verify_environment_receipt,
                                 verify_receipts, verify_sidecar)
from r1.c3.d3.d3b_smoke_cases import Smoke, SmokeAdmissionRefusal, append
from r1.c3.d3.d3b_smoke_fixture import Fixture, a3_reference
from r1.c3.d3.d3b_smoke_reference import modules
from r1.c3.d3.endpoint_guard import HostProbe, expected_route, server_route, utc_now, verify_endpoint
from r1.c3.d3.probe import parse_gpu
from r1.c3.d3.summary import manager_token_counts
from r1.c3.features import apply_edit
from r1.c3.serve import sha256_file
from r1.c3.train import serialize
from r1.harness import harness_commit, harness_root

ROOT = Path(__file__).resolve().parents[3]
PREP = Path("docs/r1/proposals/d3b_launch_prep_20261208")
PACKAGE = Path("docs/r1/proposals/d3b_same_job_smoke_20261208")
RECORD = Path("docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md")
ENV = Path("docs/r1/reports/d3b_env_receipt_launcher_20261208/campaign-environment-receipt.json")
SAMPLE_SECONDS = 1.0


def read_json(path):
    return json.loads(path.read_bytes())


def json_lines(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line] if path.exists() else []


def health(url):
    endpoint = urlsplit(url)
    conn = HTTPConnection(endpoint.hostname, endpoint.port, timeout=5)
    try:
        conn.request("GET", "/health")
        reply = conn.getresponse()
        return reply.status, json.loads(reply.read(4096))
    finally:
        conn.close()


def manager_trial(manifest, fixture, out, seed=91001):
    """One actual pinned harness manager event, with a timed synthetic worker."""
    from autoresearch.control_plane.budget import ComputeBudget
    from autoresearch.control_plane.campaign import run_real_campaign
    from autoresearch.worker.base import WorkerResult

    class TimedManager:
        inner = adapter._manager(manifest, seed, 0)
        mode = inner.mode
        deterministic = False
        elapsed = []

        def propose_next_trial(self, status, memory_context, node_spec):
            started = time.perf_counter()
            try:
                return self.inner.propose_next_trial(status, memory_context, node_spec)
            finally:
                self.elapsed.append(time.perf_counter() - started)

    class Worker:
        mode = "d3b_smoke_synthetic_worker"

        def __init__(self):
            self.elapsed = []
            self.node_root = out / "synthetic-workspace"
            self.node_root.mkdir()
            for name, source in fixture.data["start_files"].items():
                (self.node_root / name).write_text(source, encoding="utf-8")

        def run_trial(self, proposal, node_spec, budget_index):
            started = time.perf_counter()
            edit = proposal.extra["structured_edit"]
            name = edit["path"]
            path = self.node_root / name
            original = path.read_text(encoding="utf-8")
            changed = apply_edit({name: original}, edit)[name]
            require(changed != original, "the synthetic worker needs one valid non-no-op edit")
            path.write_text(changed, encoding="utf-8")
            result = WorkerResult(self.mode, (name,), True, {node_spec.metric_name: fixture.data["worker_metric"]},
                                  "synthetic", "synthetic", digest(original.encode()), digest(changed.encode()))
            self.elapsed.append(time.perf_counter() - started)
            return result

    adapter.apply_proposer_environment(manifest)
    manager, worker = TimedManager(), Worker()
    node = adapter.load_registered_node("digits_mlp", repo_root=harness_root())
    events_path = out / "manager-events.jsonl"
    started = time.perf_counter()
    result = run_real_campaign(node_spec=node, campaign_id=fixture.campaign, budget=1,
                               manager_mode=manager.mode, memory_mode=manifest.raw["memory_mode"],
                               records_path=out / "manager-trials.jsonl", worker=worker, proposal_backend=manager,
                               event_store=adapter._event_store(events_path),
                               compute_budget=ComputeBudget(max_worker_runs=1, max_llm_calls=1))
    elapsed = time.perf_counter() - started
    require(len(manager.elapsed) == len(worker.elapsed) == result.records_written == 1,
            "synthetic harness trial needs one charged call, worker execution and ledger row")
    events = json_lines(events_path)
    prompt, completion = manager_token_counts(events, len(manager.elapsed))
    event, = (entry for entry in events if entry["event_type"] == "llm_call")
    require(event["payload"].get("cache_prompt") is False, "manager call did not use cache_prompt=false")
    usage = {"charged_calls": 1, "prompt_tokens": prompt, "completion_tokens": completion, "event": event}
    timing = {"campaign_id": fixture.campaign, "wall_seconds": elapsed, "proposer_seconds": sum(manager.elapsed),
              "worker_seconds": sum(worker.elapsed), "worker": worker.mode}
    return usage, timing


class AdaSmoke:
    def __init__(self, args):
        self.args = args
        self.out, self.uuid, self.lease = args.out, args.gpu_uuid, args.lease
        self.job_pid = os.getpid()
        self.probe = HostProbe(ss_bin="ss", nvidia_smi_bin="nvidia-smi", proc_root="/proc")
        self.fixture = Fixture(ROOT / PACKAGE / "fixture.json")
        self.proposer = self.sidecar = self.sampler = None
        self.observed = self.card = None
        self.stop_sampling = Event()
        self.snapshots, self.metrics_paths, self.samples = [], [], []
        self.sample_error = None
        self.sidecar_exits = []
        self.sidecar_runtime_records = []
        self.started = time.monotonic()

    def admit(self):
        main = published_main(ROOT)
        code = git(ROOT, "rev-parse", "HEAD").decode().strip()
        require(code == self.args.code_commit, "smoke checkout is not the dispatched commit")
        git(ROOT, "merge-base", "--is-ancestor", code, main)
        require(not git(ROOT, "status", "--porcelain", "--untracked-files=all").strip(), "smoke checkout is dirty")
        ignored = git(ROOT, "ls-files", "--others", "--ignored", "--exclude-standard", "--", "r1")
        require(not any(Path(line).suffix in {".py", ".so", ".pyd", ".dylib"}
                        for line in ignored.decode().splitlines()), "untracked executable can shadow smoke imports")
        record = published_bytes(ROOT, main, str(RECORD), "docs/r1/arms_frozen")
        env = published_bytes(ROOT, main, str(ENV), "docs/r1/reports")
        require(record == (ROOT / RECORD).read_bytes() and env == (ROOT / ENV).read_bytes(),
                "checkout record or environment differs from published main")
        self.deployment = read_json(ROOT / PREP / "deployment.draft.json")
        self.env = json.loads(env)
        self.record_sha = digest(record)
        self.env_sha = digest(env)
        self.fixture_path = ROOT / PACKAGE / "fixture.json"
        self.manifest_path = ROOT / PREP / "campaign_manifest.draft.json"
        self.manifest_sha = self.deployment["campaign_manifest"]["sha256"]
        read_pinned(self.manifest_path, self.manifest_sha, "stage-b campaign manifest")
        self.manifest = adapter.load_manifest(self.manifest_path)
        self.route = self.manifest.raw["route"]
        extension = self.route["environment"]["extension_proposal"]
        plan = git(ROOT, "show", f"{main}:docs/r1/PLAN.md")
        plan_row(plan, "R1-ARMS-FROZEN-CONFIRM", str(RECORD), self.record_sha)
        plan_row(plan, "R1-D3B-ENV", extension["lock"]["sha256"])
        require(self.manifest.stage == "b" and tuple(self.manifest.arms) == ("A3", "A5")
                and self.manifest.campaign_model == ADA_MODEL and self.deployment["a6_entered"] is False
                and self.deployment["approved"] is False and self.deployment["arms_frozen_sha256"] == self.record_sha
                and self.deployment["held_fields"]["campaign_environment_receipt_sha256"] == self.env_sha,
                "stage-b engineering deployment differs from the published bindings")
        require(socket.gethostname().split(".")[0] == self.route["host"]
                and pwd.getpwuid(os.getuid()).pw_name == self.route["account"], "smoke is outside its Ada route")
        require(os.environ.get("CUDA_VISIBLE_DEVICES") == self.uuid, "supervisor lacks its leased CUDA UUID")
        require(all(os.environ.get(key) == "1" for key in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE")),
                "smoke tokenizers must run offline")
        require(self.args.tokenizer_cache.is_dir(), "offline tokenizer cache is missing")
        require(os.environ.get("HF_HUB_CACHE") == str(self.args.tokenizer_cache),
                "set HF_HUB_CACHE to the identical resolved offline cache before starting the supervisor")
        verify_environment_receipt(self.env, self.manifest, self.deployment)
        verify_campaign_environment(self.route, self.env)
        job_gpu.check_cpu_binding(self.route)
        job_gpu.leased_environment(self.lease, self.uuid, probe=self.probe)
        self.require_empty_card("admission")
        adapter.check_pinned_files(self.manifest, repo_root=ROOT)
        adapter.check_harness(self.manifest, harness_commit(harness_root()))
        self.server = server_route(self.route["server_argv"])
        require(sha256_file(self.route["server_argv"][0]) == self.route["llama_server_sha256"]
                and sha256_file(self.server["model_path"]) == self.manifest.proposer_model_sha256,
                "staged proposer GGUF or executable differs")
        self.proposer_url = self.manifest.proposer_base_url.removesuffix("/v1")
        self.sidecar_url = self.route["sidecar_url"]
        require(len({urlsplit(url).port for url in (self.proposer_url, self.sidecar_url)}) == 2,
                "proposer and sidecar ports must be different")
        for url in (self.proposer_url, self.sidecar_url):
            endpoint = urlsplit(url)
            require(endpoint.hostname == "127.0.0.1" and endpoint.scheme == "http"
                    and self.probe.listener_pids(endpoint.port) == [], "smoke endpoint already has a listener")
        self.paths = (ROOT / RECORD, self.record_sha, self.args.artifacts)
        self.guard = [sys.executable, "-B", "-m", "r1.c3.d3.job_gpu", "--manifest", str(self.manifest_path),
                      "--lease", self.lease, "--gpu-uuid", self.uuid, "exec", "--"]
        self.pin_args = ["--manifest", str(self.manifest_path), "--manifest-sha256", self.manifest_sha,
                         "--record", str(ROOT / RECORD), "--record-sha256", self.record_sha, "--artifacts",
                         str(self.args.artifacts), "--base", str(self.args.base), "--host-config",
                         str(self.args.host_config), "--lease", self.lease, "--gpu-uuid", self.uuid]
        self.constants = adapter.load_constants(self.manifest)
        self.ctx = self.fixture.context(self.constants.noise["digits_mlp"]["sigma_node"])
        return {"paper_commit": code, "published_main": main, "harness_commit": self.manifest.harness_commit,
                "arms_frozen_sha256": self.record_sha, "campaign_environment_receipt_sha256": self.env_sha,
                "predeclaration_sha256": self.manifest.raw["predeclaration"]["sha256"],
                "fixture_sha256": self.fixture.sha256, "manifest_sha256": self.manifest_sha,
                "deployment_sha256": sha256_file(ROOT / PREP / "deployment.draft.json"),
                "artifact_manifest_sha256": sha256_file(ROOT / PACKAGE / "staging.json"), "job_id": self.args.job_id}

    def command(self, name, args, *, background=False, p4=False, gpu=False):
        env = {**os.environ, **({"PYTHONPATH": str(ROOT)} if p4 else {})}
        cmd = [*(self.guard if gpu else []), *args]
        with (self.out / f"{name}.log").open("xb") as log:
            if background:
                return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, pass_fds=(8, 9), env=env)
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True, pass_fds=(8, 9), env=env)

    def ready(self, process, url):
        while process.poll() is None:
            try:
                listeners = self.probe.listener_pids(urlsplit(url).port)
                require(listeners in ([], [process.pid]), f"unexpected listener on {url}")
                if listeners and health(url)[0] == 200:
                    return
            except (OSError, ValueError, HTTPException):
                pass
            time.sleep(0.25)
        require(False, f"service on {url} exited before readiness with status {process.returncode}")

    def sample(self):
        card = self.gpu()
        services = {p.pid for p in (self.proposer, self.sidecar) if p is not None and p.poll() is None}
        apps = self.probe.compute_apps()
        local = {item["pid"]: int(item["used_memory"]) for item in apps
                 if item["gpu_uuid"] == self.uuid and item["pid"] in services}
        other = self.cotenants(apps=apps)
        row = {"utc": utc_now(), "card": card, "co_tenants": other, "own_pid_mib": local,
               "memory_used_mib": card["memory_total_mib"] - card["memory_free_mib"],
               "coresident": len(services) == 2 and services == local.keys()}
        append(self.out / "gpu-samples.jsonl", row)
        self.samples.append(row)

    def gpu(self):
        result = self.probe._run(["nvidia-smi", "-i", self.uuid, "--query-gpu=name,uuid,driver_version,memory.total,memory.free",
                                  "--format=csv,noheader,nounits"])
        return parse_gpu(result)

    def sample_until_stop(self):
        try:
            while not self.stop_sampling.wait(SAMPLE_SECONDS):
                self.sample()
        except Exception as exc:
            self.sample_error = exc

    def cotenants(self, *, apps=None):
        own = {p.pid for p in (self.proposer, self.sidecar) if p is not None}
        other = [int(item["used_memory"]) for item in (self.probe.compute_apps() if apps is None else apps)
                 if item["gpu_uuid"] == self.uuid and item["pid"] not in own]
        return {"count": len(other), "memory_mib": sorted(other)}

    def require_empty_card(self, phase):
        observed = self.cotenants()
        if observed["count"]:
            raise SmokeAdmissionRefusal(f"{phase}: official smoke needs an empty leased Ada card: {observed}")
        return observed

    def startup(self):
        self.card = self.gpu()
        require(self.card["model"] == ADA_MODEL and self.card["uuid"] == self.uuid
                and self.card["driver"] == self.route["driver"], "GPU identity differs from approved Ada route")
        before = self.require_empty_card("startup")
        self.observed = {"gpu_uuid": self.uuid, "lease": True, "lease_path": self.lease}
        _write_json(self.out / "lease.json", {**self.observed, "job_pid": self.job_pid, "job_id": self.args.job_id,
                                             "cpu_lease_path": self.route["cpu_lease_path"], "cpu_fd": 8, "gpu_fd": 9,
                                             "cpu_affinity": sorted(os.sched_getaffinity(0)), "card": self.card,
                                             "cuda_visible_devices": os.environ["CUDA_VISIBLE_DEVICES"], "co_tenants": before,
                                             "utc": utc_now()})
        self.sample()
        self.sampler = Thread(target=self.sample_until_stop, daemon=True)
        self.sampler.start()
        campaign_modules = modules(("transformers", "tokenizers", "huggingface_hub", "lightgbm"))
        require(all(Path(data["origin"]).is_relative_to(self.env["overlay_path"])
                    for data in campaign_modules.values()), "campaign learned imports did not resolve from the approved overlay")
        self.a3 = learned.load_a3(*self.paths)
        self.a5 = learned.bind_a5(*self.paths, base=self.args.base, host_config=self.args.host_config)
        learned.check_deployment_prior(self.deployment, "A3", self.a3)
        learned.check_deployment_prior(self.deployment, "A5", self.a5)
        self.sidecar_digest = self.a5.digest
        self.a3_reference = a3_reference(self.paths, self.fixture, self.ctx)
        _write_json(self.out / "a3-reference.json", self.a3_reference)
        for arm in ("A3", "A5"):
            specific = (["--base", str(self.args.base), "--host-config", str(self.args.host_config),
                         "--sidecar-url", self.sidecar_url] if arm == "A5" else [])
            self.command(f"check-learned-{arm}", [sys.executable, "-B", "-m", "r1.c3.d3.campaign_chunk",
                         "check-learned", "--manifest", str(self.manifest_path), "--record", str(self.paths[0]),
                         "--record-sha256", self.record_sha, "--artifacts", str(self.args.artifacts),
                         "--arm", arm, "--node", "digits_mlp", *specific])
        p4 = self.route["sidecar_runtime"]["python"]
        freezes = {"campaign_venv_sha256": self.freeze(sys.executable), "p4_venv_sha256": self.freeze(p4)}
        require(freezes["campaign_venv_sha256"] == self.route["environment"]["extension_proposal"]["freeze_after_sha256"],
                "campaign venv freeze differs from the approved environment")
        self.command("p4-entry-import", [p4, "-B", "-m", "r1.c3.d3.learned", "--help"], p4=True)
        reference_path = self.out / "a5-reference.json"
        self.require_empty_card("before offline A5 reference")
        self.command("a5-offline", [p4, "-B", "-m", "r1.c3.d3.d3b_smoke_reference", *self.pin_args,
                     "--fixture", str(self.fixture_path), "--fixture-sha256", self.fixture.sha256,
                     "--sigma", str(self.ctx.sigma_node), "--out", str(reference_path)], p4=True, gpu=True)
        self.reference = read_json(reference_path)
        require(self.reference["sidecar_digest"] == self.sidecar_digest, "offline P.4 loaded a different A5 pin")
        tokenizers = serialize.pool_tokenizers(local_files_only=True)
        self.prompts = self.fixture.campaign_prompts(self.ctx, tokenizers, self.reference["prompts"])
        self.require_empty_card("before proposer start")
        self.proposer_started = time.monotonic()
        self.proposer = self.command("proposer", self.route["server_argv"], background=True, gpu=True)
        self.ready(self.proposer, self.proposer_url)
        self.start_sidecar()
        live = self.live("first-health")
        self.manager_usage, self.manager_timing = manager_trial(self.manifest, self.fixture, self.out)
        _write_json(self.out / "manager-usage.json", self.manager_usage)
        self.live("after-manager")
        self.tokenizer_pins = self.snapshot_tokenizers(tokenizers)
        return {"first_health": live, "tokenizers": self.tokenizer_pins, "prompt_equality": self.prompts,
                "manager_usage": self.manager_usage, "campaign_modules": campaign_modules,
                "campaign_runtime": self.route["environment"], "sidecar_runtime": self.sidecar_runtime, "dependency_freezes": freezes,
                "a3_pins": self.deployment["a3"], "a5_files": self.a5.files,
                "proposer_argv": self.route["server_argv"], "proposer_binary_sha256": self.route["llama_server_sha256"],
                "proposer_model_sha256": self.manifest.proposer_model_sha256}

    @staticmethod
    def freeze(python):
        env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
        return digest(subprocess.check_output(["uv", "pip", "freeze", "--python", python], env=env))

    def snapshot_tokenizers(self, tokenizers):
        pins = {}
        for name, (repo, revision, subfolder) in serialize.POOL.items():
            snapshot = self.args.tokenizer_cache / ("models--" + repo.replace("/", "--")) / "snapshots" / revision
            base = snapshot / subfolder if subfolder else snapshot
            require(base.is_dir(), f"no offline snapshot for {name}")
            patterns = [pattern for pattern in serialize.TOKENIZER_FILES if "/" not in pattern]
            paths = [path for path in base.iterdir() if path.is_file()
                     and any(fnmatch(path.name, pattern) for pattern in patterns)]
            tokenizer = tokenizers[name]
            details = {"class": type(tokenizer).__name__, "len": len(tokenizer), "vocab_size": tokenizer.vocab_size}
            require(paths and details == self.env["tokenizers"][name], f"offline tokenizer differs for {name}")
            pins[name] = {"repo": repo, "revision": revision, "subfolder": subfolder,
                          "file_sha256": {path.name: sha256_file(path) for path in sorted(paths)}, **details}
        return pins

    def controller(self, arm, *, url=None, progress=None):
        prior = self.a5 if arm == "A5" else self.a3
        endpoint = (url or self.sidecar_url) if arm == "A5" else None
        entry = adapter.LearnedArm(arm, prior, sidecar_url=endpoint)
        return adapter.build_controller(arm, self.ctx, self.constants, learned={arm: entry}, on_progress=progress)

    def start_sidecar(self):
        require(self.sidecar is None, "sidecar already exists")
        name = f"sidecar-{len(self.metrics_paths) + 1}"
        metrics = self.out / f"{name}-forecasts.jsonl"
        self.metrics_paths.append(metrics)
        p4 = self.route["sidecar_runtime"]["python"]
        self.sidecar_started = time.monotonic()
        self.sidecar = self.command(name, [p4, "-B", "-m", "r1.c3.d3.learned", *self.pin_args,
                                          "--engineering-metrics", str(metrics)], background=True, gpu=True, p4=True)
        self.ready(self.sidecar, self.sidecar_url)
        # The listener can accept a request immediately before it prints readiness.
        while self.sidecar.poll() is None:
            for line in (self.out / f"{name}.log").read_bytes().splitlines(keepends=True):
                if line.startswith(b'{"digest":') and line.endswith(b"\n"):
                    reported = json.loads(line)
                    require(reported["pid"] == self.sidecar.pid and reported["url"] == self.sidecar_url
                            and reported["digest"] == self.sidecar_digest
                            and reported["sidecar_runtime"] == self.route["sidecar_runtime"]
                            and type(reported["torch_num_threads"]) is int and reported["torch_num_threads"] > 0,
                            "sidecar process receipt differs from the P.4 runtime")
                    if self.sidecar_runtime_records:
                        first = self.sidecar_runtime_records[0]
                        require(all(reported[key] == first[key] for key in ("torch_num_threads", "engineering_runtime")),
                                "sidecar restart changed its measured runtime")
                    self.sidecar_runtime_records.append(reported)
                    self.sidecar_runtime = reported["sidecar_runtime"]
                    self.torch_threads = reported["torch_num_threads"]
                    return
            time.sleep(0.05)
        require(False, "sidecar exited before its live runtime receipt")

    def sidecar_forecasts(self):
        return [event for path in self.metrics_paths for event in json_lines(path)]

    def check_health(self, url, pid, expected, *, fault=False):
        if fault:
            require(pid == self.job_pid, "health injection listener is not owned by the job")
        return {**verify_sidecar(self.probe, url, pid, self.lease, expected), "utc": utc_now()}

    def live(self, tag):
        parsed = urlsplit(self.proposer_url)
        pids = job_gpu.check_job(self.probe, self.uuid, self.job_pid, [self.proposer.pid, self.sidecar.pid], include_pid=self.job_pid)
        configured = {**self.manifest.raw, "route": {**self.route, "gpu_uuid": self.uuid, "gpu_lease_path": self.lease}}
        guard = verify_endpoint(manifest=configured, observed=self.observed, server_pid=self.proposer.pid,
                                lease_path=self.lease, host=parsed.hostname, port=parsed.port, probe=self.probe)
        argv = (Path(self.probe.proc_root) / str(self.proposer.pid) / "cmdline").read_bytes().split(b"\0")
        require(argv[1:-1] == [os.fsencode(arg) for arg in self.route["server_argv"][1:]], "live proposer argv changed")
        sidecar = self.check_health(self.sidecar_url, self.sidecar.pid, self.sidecar_digest)
        snapshot = {"tag": tag, "job_id": self.args.job_id, "job_pid": self.job_pid, "gpu_uuid": self.uuid,
                    "lease": self.lease, "model": self.card["model"], "sidecar_pid": self.sidecar.pid,
                    "proposer_pid": self.proposer.pid, "gpu_pids": pids, "co_tenants": self.cotenants(),
                    "sidecar_health": sidecar, "proposer_identity": guard.as_dict(
                        server_pid=self.proposer.pid, route=expected_route(configured, host=parsed.hostname, port=parsed.port),
                        manifest_sha256=self.manifest_sha, observed_sha256=sha256_file(self.out / "lease.json"))}
        self.snapshots.append(snapshot)
        return snapshot

    def stop_sidecar(self):
        require(self.sidecar is not None and self.sidecar.poll() is None, "job's sidecar was already lost")
        pid = self.sidecar.pid
        self.sidecar.send_signal(signal.SIGINT)
        rc = self.sidecar.wait()
        self.sidecar_exits.append({"pid": pid, "exit": rc, "residency_seconds": time.monotonic() - self.sidecar_started})
        self.sidecar = None
        require(rc == 0 and not self.probe.alive(pid), "job's sidecar did not exit cleanly")
        return rc

    def stop_services(self):
        self.stop_sidecar()
        require(self.proposer is not None and self.proposer.poll() is None, "job's proposer was already lost")
        self.proposer.terminate()
        rc = self.proposer.wait()
        self.proposer_residency = time.monotonic() - self.proposer_started
        require(rc in (0, -signal.SIGTERM) and not self.probe.alive(self.proposer.pid), "job's proposer did not exit cleanly")
        return {"sidecar_exits": self.sidecar_exits, "proposer_pid": self.proposer.pid, "proposer_exit": rc}

    def cleanup(self):
        exits = {}
        for name in ("sidecar", "proposer"):
            proc = getattr(self, name)
            if proc is not None:
                if proc.poll() is None:
                    proc.terminate()
                exits[name] = proc.wait()
        self.stop_sampling.set()
        if self.sampler is not None:
            self.sampler.join()
        return exits

    def finish(self):
        self.cleanup()
        self.sample()
        require(self.sample_error is None, f"GPU sampler failed: {self.sample_error}")
        joint = [event for event in self.samples if event["coresident"]]
        forecasts = self.sidecar_forecasts()
        require(joint and len(forecasts) == 4 and all(math.isfinite(f["cuda_event_seconds"])
                and f["cuda_event_seconds"] > 0 for f in forecasts), "missing co-resident samples or measured A5 GPU time")
        peak = max(joint, key=lambda event: event["memory_used_mib"])
        held = time.monotonic() - self.started
        timing = {**self.manager_timing, "kev_sidecar_gpu_seconds": sum(f["cuda_event_seconds"] for f in forecasts)}
        return {"manager_usage": self.manager_usage, "sidecar_runtime": self.sidecar_runtime,
                "sidecar_torch_num_threads": self.torch_threads, "sidecar_processes": self.sidecar_runtime_records,
                "prompt_equality": self.prompts,
                "timings": {"synthetic_campaign": timing, "lease_held_seconds": held, "held_device_hours": held / 3600,
                            "proposer_residency_seconds": self.proposer_residency, "sidecar_exits": self.sidecar_exits},
                "capacity": {"sample_interval_seconds": SAMPLE_SECONDS, "joint_peak": peak, "after_exit": self.samples[-1],
                             "torch_peak_allocated_bytes": max(f["torch_peak_allocated_bytes"] for f in forecasts),
                             "torch_peak_reserved_bytes": max(f["torch_peak_reserved_bytes"] for f in forecasts)},
                "snapshots": self.snapshots}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("out", "artifacts", "base", "host-config", "tokenizer-cache"):
        parser.add_argument(f"--{key}", required=True, type=lambda s: Path(s).resolve())
    for key in ("lease", "gpu-uuid", "job-id", "code-commit"):
        parser.add_argument(f"--{key}", required=True)
    args = parser.parse_args(argv)
    if not re.fullmatch(r"d3b-smoke-eng-[a-z0-9][a-z0-9-]+", args.job_id) or args.out.name != args.job_id:
        parser.error("use a fresh d3b-smoke-eng-* engineering job ID and matching output directory")
    def interrupt(signum, _):
        raise KeyboardInterrupt(f"smoke supervisor interrupted by signal {signum}")

    signal.signal(signal.SIGTERM, interrupt)
    args.out.mkdir(exist_ok=False)
    host = AdaSmoke(args)
    try:
        bindings = host.admit()
    except BaseException as exc:
        _write_json(args.out / "receipt.json", {"schema": "r1_d3b_same_job_smoke/v1", "status": "FAIL", "cases_passed": [],
                    "job_id": args.job_id, "label": "ENGINEERING_ONLY",
                    "failure": {"detail": str(exc), "case": 0, "exception": type(exc).__name__}})
        sha256sums(args.out)
        raise
    fields = {"arms_frozen_record_sha256": host.record_sha, "campaign_environment_receipt_sha256": host.env_sha,
              "paper_commit": bindings["paper_commit"]}
    Smoke(host).run(bindings, validate=lambda receipt: verify_receipts(host.env, receipt, fields, host.manifest, host.deployment))
    print(f"PASS {args.job_id} {sha256_file(args.out / 'receipt.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
