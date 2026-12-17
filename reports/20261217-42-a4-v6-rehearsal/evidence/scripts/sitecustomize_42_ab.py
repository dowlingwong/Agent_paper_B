"""Test-only shim for the compute/20261216-23 throwaway scripted run on deepthought.

Loaded only in the launch_wrapper.py controller process (PYTHONPATH=shim dir).
It injects the repository's scripted manager/worker and a deterministic audit runner;
it does not modify any repository or pinned file.  No-op for every other process.
Optional env knobs only used by the scripted run:
  A4_TEST_AUDIT_BURN_FIRST=N  consume ~2 s child CPU in the first N audit fits
  A4_TEST_LIMIT_HIT_CAMPAIGN/ARM/ATTEMPT + A4_TEST_LIMIT_SECONDS
                              make one scripted worker call exceed the search deadline
  A4_TEST_HANG_CAMPAIGN/ARM/ATTEMPT
                              make the proposer call of one scripted campaign never return
  A4_TEST_SLOW_FIRST_SECONDS  sleep this long on the first proposer call of every campaign
"""
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

if (Path(sys.argv[0]).name == "launch_wrapper.py"
        and os.environ.get("A4_TEST_ROOT")
        and os.environ.get("A4_TEST_DESCENDANT_HANG") == "1"):
    _root = Path(os.environ["A4_TEST_ROOT"])
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    signal.signal(signal.SIGHUP, signal.SIG_IGN)
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    _pid = os.fork()
    if _pid == 0:
        try:
            os.setsid()
        except OSError:
            pass
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        signal.signal(signal.SIGHUP, signal.SIG_IGN)
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        while True:
            time.sleep(60)
    _state, _ticks = None, None
    try:
        _stat = Path(f"/proc/{_pid}/stat").read_text()
        _rest = _stat[_stat.rindex(")") + 2:].split()
        _state, _ticks = _rest[0], int(_rest[19])
    except Exception:
        pass
    (_root / "planted-descendant.json").write_text(
        json.dumps({"pid": _pid, "start_ticks": _ticks, "state": _state}, sort_keys=True) + "\n")
    while True:
        time.sleep(60)

if Path(sys.argv[0]).name == "launch_wrapper.py" and os.environ.get("A4_TEST_ROOT"):
    ROOT = Path(os.environ["A4_TEST_ROOT"])
    HARNESS = Path(os.environ.get("A4_TEST_HARNESS", "/ceph/dwong/pbc-20261216-16-a4/harness"))
    PYDEPS = "/ceph/dwong/pbc-20261216-16-a4/pydeps"
    for _p in (str(HARNESS / "src"), str(ROOT / "src"), PYDEPS, str(ROOT / "clientdeps")):
        if _p not in sys.path:
            sys.path.insert(0, _p)
    os.environ.setdefault("AR_HARNESS_ROOT", str(HARNESS))
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

    import r1.c3.a4_campaign_runner as R
    import r1.c3.a4_audit_runner as AR
    from r1.c3.d3 import audit as G6
    from r1.c3.d3.snapshots import config_sha256
    from r1.c3.features import apply_edit
    from autoresearch.manager.base import ManagerProposal
    from autoresearch.worker.base import WorkerResult

    _ORIG_RCM = R.run_campaign_from_manifest
    _ORIG_AUDIT = AR.run_audit_plan
    _FAIL_CAMPAIGN = os.environ.get("A4_TEST_FAIL_CAMPAIGN", "")
    _FAIL_ARM = os.environ.get("A4_TEST_FAIL_ARM", "")
    _FAIL_ATTEMPT = int(os.environ.get("A4_TEST_FAIL_ATTEMPT", "1") or "1")
    _LIMIT_CAMPAIGN = os.environ.get("A4_TEST_LIMIT_HIT_CAMPAIGN", "")
    _LIMIT_ARM = os.environ.get("A4_TEST_LIMIT_HIT_ARM", "")
    _LIMIT_ATTEMPT = int(os.environ.get("A4_TEST_LIMIT_HIT_ATTEMPT", "1") or "1")
    _LIMIT_SECONDS = float(os.environ.get("A4_TEST_LIMIT_SECONDS", "0.3") or "0.3")
    if _LIMIT_CAMPAIGN:
        R.SEARCH_RUN_LIMIT_S = _LIMIT_SECONDS
    elif os.environ.get("A4_TEST_SEARCH_LIMIT_SECONDS"):
        R.SEARCH_RUN_LIMIT_S = float(os.environ["A4_TEST_SEARCH_LIMIT_SECONDS"])
    _AUDIT_BURN_FIRST = int(os.environ.get("A4_TEST_AUDIT_BURN_FIRST", "0") or "0")
    _AUDIT_BURN_DONE = [0]
    _AUDIT_BURN_CODE = ("import time\n"
                        "t = time.process_time()\n"
                        "while time.process_time() - t < 2.0:\n"
                        "    pass\n")

    def _tokenizers():
        from r1.c3.train.serialize import POOL
        tok = lambda text, **kwargs: {"input_ids": text.split()}
        return dict.fromkeys(POOL, tok)

    def _manager_factory(node, *, fail, hang=False, slow_first=0.0,
                         noop_trial=None, inactive_trial=None):
        from r1.c3.d3_sidecar import SidecarLost
        from r1.headroom.scripted_manager import ScriptedRandomManager

        def factory(manifest, seed, repetition):
            inner = ScriptedRandomManager(node, seed=seed, repetition=repetition)
            if not fail and not hang and slow_first <= 0 and noop_trial is None and inactive_trial is None:
                return inner

            class WrappedProposal:
                mode = "scripted_wrapped_proposal"
                deterministic = True

                def __init__(self, wrapped):
                    self.wrapped = wrapped
                    self.calls = 0

                def __getattr__(self, name):
                    return getattr(self.wrapped, name)

                def propose_next_trial(self, status, memory_context, node_spec):
                    self.calls += 1
                    if self.calls == 1:
                        if fail:
                            raise SidecarLost("scripted service loss or lost proposer")
                        if hang:
                            while True:
                                time.sleep(60.0)
                        if slow_first > 0:
                            time.sleep(slow_first)
                    if noop_trial is not None and self.calls == noop_trial:
                        path = node_spec.editable_paths[0]
                        return ManagerProposal(
                            manager_mode=self.mode,
                            proposal_summary="no-op edit (old equals new)",
                            proposal_rationale="Scripted no-op proposal for precondition rejection.",
                            target_files=tuple(node_spec.editable_paths),
                            objective="No-op edit for precondition rejection.",
                            extra={"structured_edit": {
                                "type": "config_value" if path.endswith((".yaml", ".yml")) else "python_constant",
                                "path": path, "symbol": "learning_rate", "old": "0.1", "new": "0.1"}},
                        )
                    if inactive_trial is not None and self.calls == inactive_trial:
                        path = node_spec.editable_paths[0]
                        consts = getattr(status, "current_constants", {}) or {}
                        key = "max_iter" if str(consts.get("model_type", "")) == "gradient_boosting" else "learning_rate"
                        old = str(consts.get(key, "0.1"))
                        new = "0.2" if old != "0.2" else "0.3"
                        return ManagerProposal(
                            manager_mode=self.mode,
                            proposal_summary=f"inactive key {key}",
                            proposal_rationale="Scripted inactive-key proposal for D25 skip.",
                            target_files=tuple(node_spec.editable_paths),
                            objective=f"Change {key} from {old} to {new}.",
                            extra={"structured_edit": {
                                "type": "config_value" if path.endswith((".yaml", ".yml")) else "python_constant",
                                "path": path, "symbol": key, "old": old, "new": new}},
                        )
                    return self.wrapped.propose_next_trial(status, memory_context, node_spec)

            return WrappedProposal(inner)

        return factory

    _PAIR_MISMATCH_X = os.environ.get("A4_TEST_PAIR_MISMATCH_X") == "1"

    _OPENML_METRIC_SCALE = 0.01

    class _OpenMLConfigMetricWorker:
        mode = "openml_config_metric_worker"

        def __init__(self, node_root):
            self.node_root = Path(node_root)
            self.scale = _OPENML_METRIC_SCALE
            self.runs = 0

        def _metric(self, text):
            h = int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)
            return round(0.9 + self.scale * ((h % 13) - 6) / 6.0, 6)

        def _run(self, proposal, node_spec, seed=None):
            self.runs += 1
            files = {rel: (self.node_root / rel).read_text()
                     for rel in node_spec.editable_paths
                     if (self.node_root / rel).is_file()}
            edit = (proposal.extra or {}).get("structured_edit")
            if edit:
                files = apply_edit(files, edit)
                for rel, text in files.items():
                    (self.node_root / rel).write_text(text)
            base_text = "|".join(files[k] for k in sorted(files))
            val = self._metric(base_text)
            if seed is not None:
                h = int(hashlib.sha256(f"{base_text}|{seed[0]}|{seed[1]}".encode()).hexdigest()[:8], 16)
                val = round(val + self.scale * ((h % 9) - 4) / 8.0, 6)
            changed = tuple(sorted(files))
            return WorkerResult(worker_mode=self.mode, changed_files=changed, success=True,
                                parsed_metrics={"val_auc": val, "val_score": val},
                                raw_log_ref="fake.log", patch_ref="fake.diff",
                                git_commit_before="b", git_commit_after="a")

        def run_trial(self, proposal, node_spec, budget_index):
            return self._run(proposal, node_spec)

        def run_trial_at_seed(self, proposal, node_spec, budget_index, *, train_seed, split_seed=None):
            return self._run(proposal, node_spec, (train_seed, split_seed))

    def _worker_factory(campaign_id, arm, attempt, node):
        from r1.tests.c3_campaign_fixtures import SeededConfigMetricWorker
        if str(node).startswith("openml_"):
            return lambda n, s: _OpenMLConfigMetricWorker(n)
        if _PAIR_MISMATCH_X and arm == "X":
            class MismatchWorker(SeededConfigMetricWorker):
                def _bump(self, result):
                    metrics = dict(result.parsed_metrics or {})
                    if "val_score" in metrics:
                        metrics["val_score"] = float(metrics["val_score"]) + 0.000001
                    result.parsed_metrics = metrics
                    return result

                def run_trial(self, *args, **kwargs):
                    return self._bump(super().run_trial(*args, **kwargs))

                def run_trial_at_seed(self, *args, **kwargs):
                    return self._bump(super().run_trial_at_seed(*args, **kwargs))

            return lambda n, s: MismatchWorker(n)
        if (campaign_id == _LIMIT_CAMPAIGN and arm == _LIMIT_ARM
                and attempt == _LIMIT_ATTEMPT):
            class SlowWorker(SeededConfigMetricWorker):
                def run_trial(self, *args, **kwargs):
                    time.sleep(1.0)
                    return super().run_trial(*args, **kwargs)

                def run_trial_at_seed(self, *args, **kwargs):
                    time.sleep(1.0)
                    return super().run_trial_at_seed(*args, **kwargs)

            return lambda n, s: SlowWorker(n)
        return lambda n, s: SeededConfigMetricWorker(n)

    def _record_shim_usage(entry):
        try:
            with (ROOT / "shim_usage.jsonl").open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, sort_keys=True) + "\n")
        except OSError:
            pass

    def _scripted_runner(manifest_path, out_dir, **kw):
        doc = json.loads(Path(manifest_path).read_text())
        a4 = doc["a4"]
        campaign_id = a4["start"]["campaign_id"]
        arm = a4["arm"]
        node = a4["start"]["task"]
        attempt = int(kw.get("attempt", 1))
        lost_campaign = os.environ.get("A4_TEST_LOST_PROPOSER_CAMPAIGN", "")
        lost_arm = os.environ.get("A4_TEST_LOST_PROPOSER_ARM", "")
        lost_attempt = int(os.environ.get("A4_TEST_LOST_PROPOSER_ATTEMPT", "1") or "1")
        lost = (bool(lost_campaign) and campaign_id == lost_campaign
                and (not lost_arm or arm == lost_arm) and attempt == lost_attempt)
        fail = (campaign_id == _FAIL_CAMPAIGN and arm == _FAIL_ARM
                and attempt == _FAIL_ATTEMPT) or lost
        hang_campaign = os.environ.get("A4_TEST_HANG_CAMPAIGN", "")
        hang_arm = os.environ.get("A4_TEST_HANG_ARM", "")
        hang_attempt = int(os.environ.get("A4_TEST_HANG_ATTEMPT", "1") or "1")
        hang = (bool(hang_campaign) and campaign_id == hang_campaign
                and arm == hang_arm and attempt == hang_attempt)
        slow_first = float(os.environ.get("A4_TEST_SLOW_FIRST_SECONDS", "0") or "0")
        noop_campaign = os.environ.get("A4_TEST_NOOP_CAMPAIGN", "")
        noop_arm = os.environ.get("A4_TEST_NOOP_ARM", "")
        noop_attempt_raw = os.environ.get("A4_TEST_NOOP_ATTEMPT", "")
        noop_attempt_ok = (not noop_attempt_raw) or (attempt == int(noop_attempt_raw))
        noop_trial = (int(os.environ.get("A4_TEST_NOOP_TRIAL", "2") or "2")
                      if (bool(noop_campaign) and campaign_id == noop_campaign
                          and (not noop_arm or arm == noop_arm)
                          and noop_attempt_ok) else None)
        inactive_campaign = os.environ.get("A4_TEST_INACTIVE_CAMPAIGN", "")
        inactive_arm = os.environ.get("A4_TEST_INACTIVE_ARM", "")
        inactive_attempt_raw = os.environ.get("A4_TEST_INACTIVE_ATTEMPT", "")
        inactive_attempt_ok = (not inactive_attempt_raw) or (attempt == int(inactive_attempt_raw))
        inactive_trial = (int(os.environ.get("A4_TEST_INACTIVE_TRIAL", "3") or "3")
                          if (bool(inactive_campaign) and campaign_id == inactive_campaign
                              and (not inactive_arm or arm == inactive_arm)
                              and inactive_attempt_ok) else None)
        kw.pop("harness", None)
        scripted_manager = bool(fail or hang or slow_first > 0
                                or noop_trial is not None or inactive_trial is not None)
        _record_shim_usage({
            "kind": "campaign", "campaign_id": campaign_id, "arm": arm, "attempt": attempt,
            "manager": "scripted_random_manager" if scripted_manager else "real_langgraph_manager_client",
            "client": "none" if scripted_manager else "real_langchain_openai_client",
            "tokenizers": "scripted" if scripted_manager else "real",
            "worker": "scripted_config_metric_worker",
            "reason": ("scripted_proposal_needed" if scripted_manager else "clean_case_real_manager"),
        })
        return _ORIG_RCM(
            manifest_path, out_dir,
            worker_factory=_worker_factory(campaign_id, arm, attempt, node),
            manager_factory=(_manager_factory(node, fail=fail, hang=hang,
                                              slow_first=slow_first,
                                              noop_trial=noop_trial,
                                              inactive_trial=inactive_trial)
                             if scripted_manager else None),
            tokenizers=(_tokenizers() if scripted_manager else None),
            harness=HARNESS,
            apply_env=(not scripted_manager),
            **kw,
        )

    def _fake_audit_runner(node, files, seeds):
        if _AUDIT_BURN_DONE[0] < _AUDIT_BURN_FIRST:
            _AUDIT_BURN_DONE[0] += 1
            subprocess.run([sys.executable, "-B", "-c", _AUDIT_BURN_CODE], check=True)
        digest = config_sha256(files)
        base = 1.0 + int(digest[:8], 16) / 1_000_000_000.0
        return [
            G6.Run(seed=int(seed), metric=base + (int(seed) % 997) / 100_000.0,
                   run_sha256=hashlib.sha256(f"{digest}:{seed}".encode()).hexdigest())
            for seed in seeds
        ]

    def _scripted_audit(plan, out_dir, **kw):
        real = os.environ.get("A4_TEST_REAL_AUDIT") == "1"
        _record_shim_usage({
            "kind": "audit", "out_dir": str(out_dir),
            "audit_runner": "real_harness_runner" if real else "scripted_fake_audit_runner",
        })
        if not real:
            kw.setdefault("runner", _fake_audit_runner)
        return _ORIG_AUDIT(plan, out_dir, **kw)

    R.run_campaign_from_manifest = _scripted_runner
    AR.run_audit_plan = _scripted_audit
    if os.environ.get("A4_TEST_CONTROLLER_STOP") == "1":
        from r1.c3 import d3_sidecar as _DS
        from autoresearch.control_plane.controller import ControlDecision as _CD
        _ORIG_DECIDE = _DS.D3SidecarRuleController.decide
        _STOP_FLAG = [False]
        def _decide_stop(self, view, mask):
            if (not _STOP_FLAG[0] and str(getattr(view, "epoch", "")) == "E0"
                    and int(getattr(view, "budget_index", 0)) >= 3 and bool(mask.get("stop"))):
                _STOP_FLAG[0] = True
                return _CD("stop", {}, str(getattr(self, "version", "test")), view.input_hash(),
                           detail={"test": "controller_stop"})
            return _ORIG_DECIDE(self, view, mask)
        _DS.D3SidecarRuleController.decide = _decide_stop
    (ROOT / "shim_loaded.txt").write_text("sitecustomize scripted manager/worker/audit loaded\n")
