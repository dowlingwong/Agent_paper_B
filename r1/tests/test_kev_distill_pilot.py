import hashlib

import pytest

torch = pytest.importorskip("torch")

from r1.c3.train import kev_distill_pilot as D, qwen4_pilot as P
from r1.c3.train.tiny import build_hashbag
from r1.c3.train.types import DecisionPrompt

LOW = [0.0, 1.0] + [0.0] * 10
HIGH = [0.0] * 11 + [1.0]


def example(pid, instance):
    return {"proposal_id": pid, "node": "digits_mlp", "instance": instance,
            "prompt": P.prompt_payload(DecisionPrompt("state", "edit"))}


def target(row, y):
    return {key: row[key] for key in ("proposal_id", "node", "instance")} | {"y": y}


def prediction(pid, p):
    return {"proposal_id": pid, "probabilities": p}


def test_train_join_validates_teacher_only_train_and_preserves_common_examples():
    train = [example("t1", "train_1"), example("t2", "train_2")]
    dev = [example("d1", "dev_1")]
    targets = [target(row, LOW) for row in train]
    rows, counts = D.paired_rows(train, targets, dev, [prediction("t1", HIGH)])
    assert [row["proposal_id"] for row in rows] == ["t1"]
    assert rows[0]["teacher"].tolist() == HIGH
    assert counts["exclusions"] == ["t2"]
    with pytest.raises(ValueError, match="outside"):
        D.paired_rows(train, targets, dev, [prediction("d1", HIGH)])
    with pytest.raises(ValueError, match="field beyond"):
        D.paired_rows(train, [{**targets[0], "delta_hat": 1.0}, targets[1]], dev, [prediction("t1", HIGH)])


def test_distilled_loss_adds_teacher_to_student_kl_to_same_audit_objective():
    output = {"belief_logits": torch.zeros((1, 12), requires_grad=True)}
    rows = [{"y": torch.tensor(LOW), "teacher": torch.tensor(HIGH)}]
    control = D.student_loss("direct")(output, rows)
    treatment = D.student_loss("distill")(output, rows)
    assert (treatment - control).item() == pytest.approx(D.KL_WEIGHT * torch.log(torch.tensor(12.0)).item())
    treatment.backward()
    assert output["belief_logits"].grad.isfinite().all()


def test_dummy_teacher_training_and_paired_score(tmp_path_factory):
    train = [example("t1", "train_1"), example("t2", "train_2")]
    dev = [example("d1", "dev_1"), example("d2", "dev_2")]
    targets = [target(row, LOW) for row in train]
    rows, _ = D.paired_rows(train, targets, dev, [prediction("t1", HIGH), prediction("t2", HIGH)])
    out = tmp_path_factory.mktemp("kev-distill") / "fit"
    rec = D.train_pair(rows, dev, out, 0, lambda: build_hashbag(seed=0), head_params=lambda _: ())
    assert rec["direct"]["steps"] == rec["distill"]["steps"] == 1
    assert rec["direct"]["train_config_sha256"] == rec["distill"]["train_config_sha256"]
    predicted = [P.read_rows(out / f"{arm}.dev.predictions.jsonl", rec[arm]["predictions_sha256"]) for arm in D.ARMS]
    result = D.score_pairs([target(row, HIGH) for row in dev], {0: predicted}, draws=16)
    assert result["common_rows"] == 2
    assert result["columns"] == ["0", "mean_seed_difference"]


def test_native_stage_s_checkpoint_tree_is_bound(tmp_path_factory):
    root = tmp_path_factory.mktemp("kev-native")
    (root / "adapter").mkdir()
    (root / "adapter/adapter_model.safetensors").write_bytes(b"synthetic adapter")
    (root / "heads.safetensors").write_bytes(b"synthetic heads")
    files = {path.relative_to(root).as_posix(): P.sha256(path) for path in sorted(root.rglob("*")) if path.is_file()}
    manifest = root / "manifest.json"
    manifest.write_bytes(P.json_bytes({"files": files}))
    (root / "temperature.json").write_text("{}")
    tree = "".join(f"{path.relative_to(root).as_posix()}\0{P.sha256(path)}\n"
                   for path in sorted(root.rglob("*")) if path.is_file()).encode()
    checkpoint = {"best_manifest": {"name": manifest.name, "sha256": P.sha256(manifest)},
                  "best_tree_sha256": hashlib.sha256(tree).hexdigest()}
    D.verify_checkpoint(root, checkpoint)
    (root / "heads.safetensors").write_bytes(b"different")
    with pytest.raises(ValueError, match="checkpoint file differs"):
        D.verify_checkpoint(root, checkpoint)
