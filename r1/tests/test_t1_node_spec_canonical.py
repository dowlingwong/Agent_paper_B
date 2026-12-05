"""T1 node-spec binding: the signed digest is the harness's canonical YAML digest, not the Git blob digest.

Synthetic only.  The fixture Git response carries a made-up node YAML; the spec's ``node_spec_sha256`` is either its
canonical digest (the harness's ``node_template._canonical_sha256`` rule) or its raw-blob digest.  No harness checkout,
sealed tree, label or scheduler is touched.

Regression: ``g5_assemble.node_metric`` used to compare ``sha256(raw blob)`` with the signed canonical value, so every
published release node refused (T1 train/dev release STOP, 4 Dec 2026).  These tests fail on that code and pass on the
canonical comparison; the ordering test asserts that a metadata failure happens before ``sealed_run_checks`` and
``sealed_node``.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "sweep2" / "t1_tasl"))
import g5_assemble as A  # noqa: E402
import g5_tasl as S  # noqa: E402

COMMIT = "cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98"
NODE = "mlab_cifar10"
RAW = (b"schema: trackg_node/v1\nname: mlab_cifar10\nsuite: mlagentbench\n"
       b"metric_direction: maximize\n")
RAW_REORDERED = (b"metric_direction: maximize\nsuite: mlagentbench\nname: mlab_cifar10\n"
                 b"schema: trackg_node/v1\n")
RAW_ALTERED = (b"schema: trackg_node/v1\nname: mlab_cifar10\nsuite: mlagentbench\n"
               b"metric_direction: minimize\n")


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def canonical(raw: bytes) -> str:
    """Independent restatement of the harness helper's rule (the test's oracle)."""
    payload = yaml.safe_load(raw)
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)
    return sha(text.encode("utf-8"))


def spec_for(digests: dict[str, str]) -> dict:
    return {"nodes": [{"node": node, "family": "G5-7", "spec_path": f"configs/trackg/nodes/{node}.yaml",
                       "node_spec_sha256": digest} for node, digest in digests.items()],
            "harness_families": {"G5-7": {"harness_dir": "/nonexistent/harness", "g5_commit": COMMIT}},
            "key_values": {"seal_mode": "procedural"}}


def git_returning(blobs: dict[str, bytes], rc: int = 0):
    calls = []

    def _git(argv):
        calls.append(argv)
        path = argv[-1].split(":", 1)[1]
        if rc or path not in blobs:
            return subprocess.CompletedProcess(argv, rc or 1, b"", b"missing")
        return subprocess.CompletedProcess(argv, 0, blobs[path], b"")

    _git.calls = calls
    return _git


def test_canonical_rule_is_the_harness_rule():
    # The canonical digest is stable under key order; the raw Git-blob digest is not.  This is exactly the distinction
    # the signed values carry (the STOP record's node_spec_canonical.tsv).
    assert canonical(RAW) == canonical(RAW_REORDERED)
    assert sha(RAW) != sha(RAW_REORDERED)
    assert A.canonical_node_spec_sha256(RAW) == canonical(RAW)
    assert A.CANONICAL_NODE_SPEC_RULE.startswith("sha256(json.dumps(yaml.safe_load(blob)")


def test_canonical_digest_passes_where_the_raw_blob_digest_was_signed():
    spec = spec_for({NODE: canonical(RAW)})
    got = A.node_metric(spec, NODE, git=git_returning({f"configs/trackg/nodes/{NODE}.yaml": RAW}))
    assert got == {"metric_direction": "maximize", "sign": 1.0, "suite": "mlagentbench"}


def test_raw_blob_digest_is_refused():
    # The old convention: sha256(raw).  The fix must stop it, because it is not the signed canonical digest.
    spec = spec_for({NODE: sha(RAW)})
    with pytest.raises(A.Stop, match="node spec at the G.5 commit"):
        A.node_metric(spec, NODE, git=git_returning({f"configs/trackg/nodes/{NODE}.yaml": RAW}))


def test_reordered_yaml_is_the_same_canonical_spec():
    spec = spec_for({NODE: canonical(RAW)})
    got = A.node_metric(spec, NODE, git=git_returning({f"configs/trackg/nodes/{NODE}.yaml": RAW_REORDERED}))
    assert got["metric_direction"] == "maximize"


def test_altered_yaml_stops():
    spec = spec_for({NODE: canonical(RAW)})
    with pytest.raises(A.Stop, match="node spec at the G.5 commit"):
        A.node_metric(spec, NODE, git=git_returning({f"configs/trackg/nodes/{NODE}.yaml": RAW_ALTERED}))


def test_missing_spec_stops():
    spec = spec_for({NODE: canonical(RAW)})
    with pytest.raises(A.Stop, match="node spec at the G.5 commit is missing or differs"):
        A.node_metric(spec, NODE, git=git_returning({}, rc=1))
    # The preflight must keep the git return code rather than treating a failed fetch as an empty blob (review m1).
    with pytest.raises(A.Stop, match="node spec at the G.5 commit is missing or differs"):
        A.node_spec_preflight(spec, [NODE], git=git_returning({}, rc=1))


def test_invalid_yaml_stops():
    spec = spec_for({NODE: canonical(RAW)})
    with pytest.raises(A.Stop, match="not valid YAML"):
        A.node_metric(spec, NODE, git=git_returning({f"configs/trackg/nodes/{NODE}.yaml": b": [unclosed"}))
    # And the public preflight turns the same malformed blob into the same STOP.
    with pytest.raises(A.Stop, match="not valid YAML"):
        A.node_spec_preflight(spec, [NODE],
                              git=git_returning({f"configs/trackg/nodes/{NODE}.yaml": b": [unclosed"}))


def test_preflight_checks_the_whole_roster_before_any_seal_read(monkeypatch):
    """A later node's metadata mismatch stops before ``sealed_run_checks`` and ``sealed_node`` are called."""
    good, bad = "mlab_imdb", "mlgym_titanic"
    spec = spec_for({good: canonical(RAW), bad: sha(RAW)})     # bad carries the old raw convention
    git = git_returning({f"configs/trackg/nodes/{good}.yaml": RAW, f"configs/trackg/nodes/{bad}.yaml": RAW})
    opened = []

    def _no_seal(*a, **k):
        opened.append("sealed")
        raise AssertionError("a sealed read happened before the node-spec preflight")

    monkeypatch.setattr(A, "noise_by_node", lambda spec, row, ar_record=None: {
        good: {"sigma_node": 1.0}, bad: {"sigma_node": 1.0}})
    monkeypatch.setattr(A, "tail_law", lambda spec, node, ar_record=None: {"tails": "gaussian"})
    monkeypatch.setattr(A, "sealed_run_checks", _no_seal)
    monkeypatch.setattr(A, "sealed_node", _no_seal)
    readings = {"campaign_divergent_delta_hat": "refuse", "readings": dict(S.TABLE_READINGS), "note": None,
                "note_sha256": None}
    with pytest.raises(A.Stop, match="node spec at the G.5 commit"):
        A.derive(spec, "a" * 64, "traindev", None, {"g1b_summaries": {good: {}, bad: {}}},
                 purpose_head="test preflight", readings=readings, git=git)
    assert opened == []
    # Both node checks ran before the failure; the whole roster is fetched once.
    assert {c[-1].split(":", 1)[1] for c in git.calls} == {f"configs/trackg/nodes/{good}.yaml",
                                                           f"configs/trackg/nodes/{bad}.yaml"}


def test_addendum_node_mismatch_stops_before_the_main_seal_opens(monkeypatch):
    """The eight-node property: a bad addendum spec STOPs before the primary sealed tree is even constructed."""
    base_node, add_node = "mlab_cifar10", "mlgym_titanic"
    base_spec = spec_for({base_node: canonical(RAW)})
    add_spec = spec_for({add_node: sha(RAW)})                  # addendum still carries the old raw convention
    bindings = {add_node: {"spec_path": "addendum.json", "spec_sha256": "a" * 64}}
    opened = []

    def _no_primary(*a, **k):
        opened.append("primary")
        raise AssertionError("the primary seal/derive ran before the addendum node-spec check")

    monkeypatch.setattr(A, "_addendum_specs", lambda *a, **kw: ({add_node: add_spec}, bindings))
    monkeypatch.setattr(A, "derive", _no_primary)
    monkeypatch.setattr(A.SE, "SealedTree", _no_primary)
    git = git_returning({f"configs/trackg/nodes/{base_node}.yaml": RAW,
                         f"configs/trackg/nodes/{add_node}.yaml": RAW})
    row = {"split_sha256": "b" * 64, "g1b_summaries": {base_node: {}, add_node: {}}}
    readings = {"campaign_divergent_delta_hat": "refuse", "readings": dict(S.TABLE_READINGS), "note": None,
                "note_sha256": None}
    with pytest.raises(A.Stop, match="node spec at the G.5 commit"):
        A._derive_runs(base_spec, "a" * 64, "traindev", row, purpose_head="test addendum preflight",
                       readings=readings, check=None, git=git, ar_record=None, addendum_paths=[])
    assert opened == []
    # The base roster was checked first, then the addendum node; both before any primary work.
    assert {c[-1].split(":", 1)[1] for c in git.calls} == {
        f"configs/trackg/nodes/{base_node}.yaml", f"configs/trackg/nodes/{add_node}.yaml"}
