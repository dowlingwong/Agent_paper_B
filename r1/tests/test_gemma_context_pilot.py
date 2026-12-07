import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from textwrap import dedent

import pytest

from r1.scripts import gemma_context_pilot as P


def bound_pair():
    digests = {arm: P.pilot.sha(P.SPEC_DIR / f"SPEC_{arm.upper()}.json") for arm in P.INTERFACES}
    paths, spec, seeds = P.load_pair(digests)
    return paths, spec, seeds, digests


def test_two_exact_namespaces_and_final_accuracy_readout():
    _, spec, seeds, digests = bound_pair()
    assert seeds == 729
    root = spec["roots"][0]

    def attempt(arm, baseline, final):
        return {"arm": P.MODEL, "start": root["start"], "spec_sha256": digests[arm],
                "schema": "qwen4-cifar10-attempt/1", "label_status": "development",
                "data_manifest_sha256": "train-only", "stop": None, "seconds": 1.,
                "runtime": {"binary_sha256": "server", "worker_environment_sha256": "worker"},
                "search": {"calls": 45, "executed": 20},
                "audits": [{"seed": seed, "start": baseline, "final": final} for seed in root["audit_seeds"]]}

    original = attempt("original", .6, .7)
    corrected = attempt("corrected", .8, .9)
    result = P.readout(spec, [original, corrected], digests)
    assert result["registered_pairs"] == 8
    assert result["mean_paired_difference"] == pytest.approx(.2)
    assert result["pairs"][0]["corrected"] == pytest.approx(.9)
    assert len(result["missing"]) == 7
    with pytest.raises(ValueError, match="foreign attempt"):
        P.readout(spec, [corrected | {"spec_sha256": "another pilot"}], digests)
    with pytest.raises(ValueError, match="duplicate attempt"):
        P.readout(spec, [corrected, corrected], digests)


def test_interface_diagnostics_count_worker_crashes_even_without_ledger_row(tmp_path):
    for run_id, reason in (("s000_baseline", "nonzero_exit"), ("s001", "nonzero_exit"), ("s002", "timeout")):
        run = tmp_path / run_id
        run.mkdir()
        (run / "run_record.json").write_text(json.dumps({
            "run_id": run_id, "executed": True, "outcome": {"reason": reason},
        }))
    entries = [{"decision": "not_run_refused"}, {"decision": "kept", "docstring_context_corrected": True}]
    assert P.pilot.interface_counts(entries, tmp_path) == {"refused": 1, "kept": 1, "crashes": 1, "corrected": 1}


def test_pinned_context_patch_is_narrow(tmp_path):
    paths, spec, _, _ = bound_pair()
    root = Path(os.environ.get("AR_HARNESS_ROOT", P.pilot.ROOT.parent / "autoresearch_harness"))
    git = ["git", "-C", str(root)]
    harness = spec["harness_base"]
    if subprocess.run([*git, "cat-file", "-e", f"{harness}^{{commit}}"], capture_output=True).returncode:
        pytest.skip("set AR_HARNESS_ROOT to a repository with the pinned G.4b harness commit")
    source = subprocess.check_output([*git, "archive", harness, "src"])
    with tarfile.open(fileobj=io.BytesIO(source)) as archive:
        archive.extractall(tmp_path, filter="data")
    patched = json.loads(paths["corrected"].read_bytes())["patched_files"][P.CAMPAIGN_PATH]
    subprocess.run(["git", "apply", str(P.SPEC_DIR / "context_only.patch")], cwd=tmp_path, check=True)
    assert P.pilot.sha(tmp_path / P.CAMPAIGN_PATH) == patched
    probe = dedent('''
        from pathlib import Path
        from autoresearch.trackg.campaign_v2_diff import correct_docstring_context

        root = Path.cwd()
        train = root / "train.py"
        doc = '"""train docs"""'
        source = f"{doc}\\nx = 1\\ny = 1\\n"
        header = "--- a/train.py\\n+++ b/train.py\\n@@ -1,3 +1,3 @@\\n"
        good = f"{header} {doc}\\n-x = 1\\n+x = 2\\n y = 1\\n"
        bad = good.replace(doc, doc[:-1])
        train.write_text(source)
        assert correct_docstring_context(bad, root) == good
        assert correct_docstring_context(good, root) == good
        second_bad = bad.replace(" y = 1", " y = 3")
        assert correct_docstring_context(second_bad, root) == second_bad
        added = f"{header} {doc}\\n-x = 1\\n+{doc[:-1]}\\n y = 1\\n"
        removed = f"{header}-{doc[:-1]}\\n+x = 2\\n x = 1\\n y = 1\\n"
        for edit in (added, removed):
            assert correct_docstring_context(edit, root) == edit
        multi = bad + "--- a/other.py\\n+++ b/other.py\\n@@ -1 +1 @@\\n-a\\n+b\\n"
        assert correct_docstring_context(multi, root) == multi
        two = bad.replace(" y = 1", " " + doc[:-1])
        assert correct_docstring_context(two, root) == two
        train.write_text(source + doc + "\\n")
        assert correct_docstring_context(bad, root) == bad
        train.write_bytes(bytes([255]))
        assert correct_docstring_context(bad, root) == bad

        import hashlib
        import json
        from types import SimpleNamespace
        from autoresearch.trackg.campaign_v2_diff import V2DiffCampaignError, run_v2_diff_campaign
        from autoresearch.trackg.outcome import RunOutcome
        from autoresearch.trackg.runner import IntegrityError

        train.write_text(source)
        spec = SimpleNamespace(name="mlab_cifar10", isolation=object(),
                               frozen_paths=(), metric_direction="maximize")
        proposal = SimpleNamespace(summary="fixture", schema_version="manager_proposal/v2-diff",
                                   rationale="fixture", objective="fixture", diff=bad)
        manager = SimpleNamespace(propose=lambda *args: (proposal, {"seed": 123}))
        for stop, error_type in (("stop_integrity", IntegrityError), ("stop_unisolated", V2DiffCampaignError)):
            def run(run_id, limits, *, diff_text, **kwargs):
                if run_id == "s001":
                    assert diff_text == good
                    if stop == "stop_integrity":
                        raise IntegrityError("synthetic integrity STOP")
                record = {"executed": True, "run_id": run_id, "code_state_raw_sha256": "fixture"}
                return SimpleNamespace(record=record, outcome=RunOutcome.ok(1.), code_dir=root)

            def gate(record):
                if record["run_id"] == "s001" and stop == "stop_unisolated":
                    raise ValueError("synthetic record-gate STOP")

            runs = root / stop
            try:
                run_v2_diff_campaign(spec, root, runs, manager, None, 1, enable_v2_diff=True,
                                     record_gate=gate, runner_factory=lambda *a, **k: SimpleNamespace(run=run))
            except error_type:
                pass
            else:
                raise AssertionError(f"expected {stop}")
            entry = json.loads((runs / "campaign_ledger.jsonl").read_text().splitlines()[-1])
            assert entry["decision"] == stop
            assert entry["proposal"]["diff"] == bad
            assert entry["docstring_context_corrected"]
            assert entry["docstring_context_corrected_sha256"] == hashlib.sha256(good.encode()).hexdigest()
    ''')
    env = os.environ | {"PYTHONPATH": str(tmp_path / "src")}
    subprocess.run([sys.executable, "-B", "-c", probe], cwd=tmp_path, env=env, check=True)
