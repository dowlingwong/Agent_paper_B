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
import subprocess
import sys
import time
from pathlib import Path

if Path(sys.argv[0]).name == "launch_wrapper.py" and os.environ.get("A4_TEST_ROOT"):
    ROOT = Path(os.environ["A4_TEST_ROOT"])
    HARNESS = Path(os.environ.get("A4_TEST_HARNESS", "/ceph/dwong/pbc-20261216-16-a4/harness"))
    PYDEPS = "/ceph/dwong/pbc-20261216-16-a4/pydeps"
    for _p in (str(HARNESS / "src"), str(ROOT / "src"), PYDEPS):
        if _p not in sys.path:
            sys.path.insert(0, _p)
    os.environ.setdefault("AR_HARNESS_ROOT", str(HARNESS))
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

    import r1.c3.a4_campaign_runner as R
    import r1.c3.a4_audit_runner as AR
    from r1.c3.d3 import audit as G6
    from r1.c3.d3.snapshots import config_sha256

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

    def _manager_factory(node, *, fail, hang=False, slow_first=0.0):
        from r1.c3.d3_sidecar import SidecarLost
        from r1.headroom.scripted_manager import ScriptedRandomManager

        def factory(manifest, seed, repetition):
            inner = ScriptedRandomManager(node, seed=seed, repetition=repetition)
            if not fail and not hang and slow_first <= 0:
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
                            raise SidecarLost("scripted service loss in the second first-pair campaign")
                        if hang:
                            while True:
                                time.sleep(60.0)
                        if slow_first > 0:
                            time.sleep(slow_first)
                    return self.wrapped.propose_next_trial(status, memory_context, node_spec)

            return WrappedProposal(inner)

        return factory

    def _worker_factory(campaign_id, arm, attempt):
        from r1.tests.c3_campaign_fixtures import SeededConfigMetricWorker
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

    def _scripted_runner(manifest_path, out_dir, **kw):
        doc = json.loads(Path(manifest_path).read_text())
        a4 = doc["a4"]
        campaign_id = a4["start"]["campaign_id"]
        arm = a4["arm"]
        node = a4["start"]["task"]
        attempt = int(kw.get("attempt", 1))
        fail = (campaign_id == _FAIL_CAMPAIGN and arm == _FAIL_ARM
                and attempt == _FAIL_ATTEMPT)
        hang_campaign = os.environ.get("A4_TEST_HANG_CAMPAIGN", "")
        hang_arm = os.environ.get("A4_TEST_HANG_ARM", "")
        hang_attempt = int(os.environ.get("A4_TEST_HANG_ATTEMPT", "1") or "1")
        hang = (bool(hang_campaign) and campaign_id == hang_campaign
                and arm == hang_arm and attempt == hang_attempt)
        slow_first = float(os.environ.get("A4_TEST_SLOW_FIRST_SECONDS", "0") or "0")
        kw.pop("harness", None)
        return _ORIG_RCM(
            manifest_path, out_dir,
            worker_factory=_worker_factory(campaign_id, arm, attempt),
            manager_factory=_manager_factory(node, fail=fail, hang=hang,
                                             slow_first=slow_first),
            tokenizers=_tokenizers(),
            harness=HARNESS,
            apply_env=False,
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
        kw.setdefault("runner", _fake_audit_runner)
        return _ORIG_AUDIT(plan, out_dir, **kw)

    R.run_campaign_from_manifest = _scripted_runner
    AR.run_audit_plan = _scripted_audit
    (ROOT / "shim_loaded.txt").write_text("sitecustomize scripted manager/worker/audit loaded\n")
