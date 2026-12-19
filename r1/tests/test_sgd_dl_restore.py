"""Small CPU fixtures. No CIFAR-10 files, GPU, external services or held-out data."""
import json
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")
from r1.c3 import sgd_dl_restore as s


def tiny():
    return torch.nn.Sequential(torch.nn.Linear(4, 8), torch.nn.ReLU(), torch.nn.Linear(8, 3))


def fixture():
    x = torch.linspace(-1, 1, 129*4).reshape(129, 4)
    y = torch.arange(129) % 3
    return x, y, x[:9], y[:9]


@pytest.fixture(autouse=True)
def deterministic():
    s.configure("cpu")


def test_access_denied_before_io(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("attempted file read")
    monkeypatch.setattr(Path, "read_bytes", forbidden)
    with pytest.raises(PermissionError):
        s.load_training(tmp_path, "test")


def test_bad_training_bytes(tmp_path):
    (tmp_path / "data_batch_1").write_bytes(b"not CIFAR")
    with pytest.raises(ValueError, match="bad batch"):
        s.load_training(tmp_path)


def test_seeds_and_pins():
    assert sum(p.numel() for p in s.network().parameters()) == 60362
    keys = [k for root in range(2) for k in [s.seeds(root)["init"], *s.seeds(root)["orders"]]]
    assert len(set(keys)) == 22 and min(keys) >= 0 and max(keys) < 2**63
    assert s.pins("cpu", {}, "test")["deterministic"]


@pytest.mark.parametrize("root", [0, 1])
def test_three_live_branches_two_restores(tmp_path, root):
    d = tmp_path / "fresh"
    result = s.run_root(d, root, fixture(), "cpu", "test", tiny)
    assert result["epoch_units"] == 50 and result["prefix"] == s.RATES[root]
    assert len(result["runs"]) == 9
    for action, rate in enumerate(s.RATES):
        group = result["runs"][3*action:3*action+3]
        assert len({r["trace_sha"] for r in group}) == 1
        for i in range(6, 11):
            files = sorted(d.glob(f"action-{action}-rep-*/epoch-{i}.json"))
            assert len(files) == 3 and len({f.read_bytes() for f in files}) == 1
            row = json.loads(files[0].read_text())
            assert row["batches"] == [128, 1] and row["steps"] == 2*i
            assert row["rate"] == (rate if i == 6 else 0.01)
    receipt = json.loads((d / "manifest.json").read_text())
    state = s.read_checkpoint(d, receipt)
    assert state["meta"]["epoch"] == 5
    assert all(r["rate"] == s.RATES[root] for r in state["meta"]["history"])
    state["meta"]["prefix"] = 0.05
    with pytest.raises(ValueError, match="prefix"):
        s.restore(state, tiny, "cpu", receipt)
    with pytest.raises(FileExistsError):
        s.run_root(d, root, fixture(), "cpu", "test", tiny)
    (d / "checkpoint.pt").write_bytes(b"changed")
    with pytest.raises(ValueError, match="checkpoint digest"):
        s.read_checkpoint(d, receipt)


def test_mismatch_refuses_completion(tmp_path, monkeypatch):
    run_epoch = s.epoch
    calls = 0

    def corrupt(*a):
        nonlocal calls
        row = run_epoch(*a)
        calls += 1
        if calls == 11:
            row["losses"][0] += 1e-10
        return row

    monkeypatch.setattr(s, "epoch", corrupt)
    d = tmp_path / "root"
    with pytest.raises(ValueError, match="mismatch action-0-rep-1, epoch 6, losses"):
        s.run_root(d, 0, fixture(), "cpu", "test", tiny)
    assert calls == 11 and not (d / "complete.json").exists()


def test_nonfinite_stops(tmp_path):
    data = fixture()
    data[0][:] = float("nan")
    with pytest.raises(ValueError, match="nonfinite training"):
        s.run_root(tmp_path / "bad", 1, data, "cpu", "test", tiny)


def test_full_model_synthetic_qualification(tmp_path, monkeypatch):
    """Run the entire command on artificial records with the production architecture."""
    import sys
    x = torch.randint(0, 256, (20, 3, 32, 32), dtype=torch.uint8, generator=torch.Generator().manual_seed(17))
    y = torch.arange(10, dtype=torch.long).repeat(2)
    real_loader = s.load_training

    def fake_training(directory, split="train"):
        if split != "train":
            return real_loader(directory, split)
        return (x[:10], y[:10], x[10:], y[10:]), {"synthetic": True}

    out = tmp_path / "qualification"
    monkeypatch.setattr(s, "load_training", fake_training)
    monkeypatch.setattr(sys, "argv", ["fixture", "--device", "cpu", "--train-dir", str(tmp_path),
                                     "--out", str(out), "--commit", "0" * 40])
    s.main()
    result = json.loads((out / "PASS.json").read_text())
    assert result["epoch_units"] == 100 and result["test_access_denied"]
    assert [r["prefix"] for r in result["roots"]] == [0.001, 0.01]
    assert len(list(out.rglob("epoch-*.json"))) == 90
    assert len(list(out.rglob("prefix-*.json"))) == 10
    assert len({r["manifest_sha"] for r in result["roots"]}) == 2
