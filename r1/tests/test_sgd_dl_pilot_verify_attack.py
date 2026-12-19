"""Local -78 addendum 10 adversarial cases for the SGD-DL pilot verifier.

Each test starts from a valid synthetic complete 2-root run and corrupts one
integrity property that the amendment-4 completion check must catch.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from r1.c3 import sgd_dl_pilot as P
from r1.c3 import sgd_dl_pilot_verify as V
from r1.c3 import sgd_dl_restore as S


def _torch():
    return pytest.importorskip("torch")


def _fixture():
    torch = _torch()
    x = torch.linspace(-1, 1, 129 * 4).reshape(129, 4)
    y = torch.arange(129) % 3
    return x, y, x[:9], y[:9]


def _tiny():
    torch = _torch()
    return torch.nn.Sequential(torch.nn.Linear(4, 8), torch.nn.ReLU(), torch.nn.Linear(8, 3))


def _make_complete_run(tmp_path: Path):
    _torch()
    S.configure("cpu")
    out = tmp_path / "run"
    P.execute_pilot(out, 2, _fixture(), "cpu", "cfg", factory=_tiny)
    return out


def test_reordered_epoch_files_are_interrupted(tmp_path):
    out = _make_complete_run(tmp_path)
    c = tmp_path / "swapped"
    shutil.copytree(out, c)
    a = c / "root-0" / "action-0"
    p6, p7 = a / "epoch-6.json", a / "epoch-7.json"
    r6, r7 = p6.read_bytes(), p7.read_bytes()
    p6.write_bytes(r7)
    p7.write_bytes(r6)
    res = V.classify(c, 2)
    assert res["complete_roots"] == [1]
    assert res["interrupted_roots"] == [0]
    detail = next(d for d in res["interrupted_details"] if d["root"] == 0)
    assert detail["scored"] is False
    assert any("action_trace_epoch_mismatch" in r for r in detail["reasons"])


def test_duplicated_epoch_file_is_interrupted(tmp_path):
    out = _make_complete_run(tmp_path)
    c = tmp_path / "duplicated"
    shutil.copytree(out, c)
    a = c / "root-0" / "action-0"
    shutil.copy2(a / "epoch-6.json", a / "epoch-12.json")
    res = V.classify(c, 2)
    assert res["complete_roots"] == [1]
    assert res["interrupted_roots"] == [0]
    detail = next(d for d in res["interrupted_details"] if d["root"] == 0)
    assert detail["scored"] is False
    assert any("action_unexpected_files" in r for r in detail["reasons"])


def test_mismatched_checkpoint_digest_is_interrupted(tmp_path):
    out = _make_complete_run(tmp_path)
    c = tmp_path / "checkpoint"
    shutil.copytree(out, c)
    cp = c / "root-0" / "checkpoint.pt"
    cp.write_bytes(cp.read_bytes() + b"x")
    res = V.classify(c, 2)
    assert res["complete_roots"] == [1]
    assert res["interrupted_roots"] == [0]
    detail = next(d for d in res["interrupted_details"] if d["root"] == 0)
    assert detail["scored"] is False
    assert any("checkpoint_blob_sha256_mismatch" in r for r in detail["reasons"])
