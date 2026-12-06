"""Exp 1/2 development producer: Qwen4 teacher and frozen Kev forecasters.

This is a compute-side development driver.  It does not change any canonical
arm, label or gate path.  It reads the accepted roster from
``local/20261206-04`` and writes the prediction interchange that
``qwen4_pilot.score`` consumes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

import numpy as np

from r1.c3.train import qwen4_pilot as P
from r1.c3.train.types import BIN_OPTIONS, DecisionPrompt

SCHEMA = "qwen4-kev-pilot/1"
THINKING_OFF = {"enable_thinking": False}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_roster(root: Path, digest: str) -> dict:
    record = json.loads(P.captured_bytes(root / "manifest.json", digest))
    if record.get("schema") != SCHEMA:
        raise ValueError(f"unexpected roster schema {record.get('schema')!r}")
    return record


def split_rows(root: Path, record: dict, split: str) -> list[dict]:
    name = f"{split}.inputs.jsonl"
    rows = P.read_rows(root / name, record["files"][name])
    if len(rows) != record["rows"][split]:
        raise ValueError(f"{name}: {len(rows)} rows, manifest says {record['rows'][split]}")
    return rows


def decision_prompt(payload: dict) -> DecisionPrompt:
    if set(payload) != {"state", "proposal", "question", "options"} or tuple(payload["options"]) != BIN_OPTIONS:
        raise ValueError("invalid common Track P prompt projection")
    return DecisionPrompt(**(payload | {"options": tuple(payload["options"])}))


def _post(url: str, body: dict, timeout: float) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def _get(url: str, timeout: float) -> dict:
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read())


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    with open(path, "xb") as fh:
        for row in rows:
            fh.write(json.dumps(row, sort_keys=True, allow_nan=False).encode() + b"\n")


def teacher(args) -> None:
    root, out = Path(args.roster), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out}: exists (never overwritten)")
    record = load_roster(root, args.roster_sha256)
    rows = split_rows(root, record, args.split)
    if args.limit:
        rows = rows[: args.limit]
    base = args.url.rstrip("/")
    props = _get(f"{base}/props", args.timeout)
    predictions, usage = [], Counter()
    prompt_tokens = completion_tokens = 0
    started = time.time()
    for index, row in enumerate(rows, 1):
        pid = row["proposal_id"]
        body = {
            "model": args.model,
            "messages": P.teacher_messages(row["prompt"]),
            "temperature": 0.0,
            "top_p": 1.0,
            "max_tokens": args.max_tokens,
            "seed": args.seed,
            "stream": False,
            "chat_template_kwargs": THINKING_OFF,
        }
        try:
            reply = _post(f"{base}/v1/chat/completions", body, args.timeout)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            predictions.append({"proposal_id": pid, "invalid": "request_failed"})
            usage["request_failed"] += 1
            if args.strict_requests:
                raise SystemExit(f"{pid}: request failed: {exc}") from exc
            continue
        choice = (reply.get("choices") or [{}])[0]
        message = choice.get("message") or {}
        if message.get("reasoning_content"):
            raise SystemExit(f"{pid}: server returned reasoning content; thinking is not off")
        if choice.get("finish_reason") == "length":
            predictions.append({"proposal_id": pid, "invalid": "truncated"})
            usage["truncated"] += 1
            continue
        text = (message.get("content") or "").strip()
        try:
            vector = P.parse_teacher(text)
        except (ValueError, json.JSONDecodeError):
            predictions.append({"proposal_id": pid, "invalid": "invalid_output"})
            usage["invalid_output"] += 1
            continue
        predictions.append({"proposal_id": pid, "probabilities": vector})
        usage["valid"] += 1
        row_usage = reply.get("usage") or {}
        prompt_tokens += int(row_usage.get("prompt_tokens") or 0)
        completion_tokens += int(row_usage.get("completion_tokens") or 0)
        if args.progress and index % args.progress == 0:
            print(f"{index}/{len(rows)} {time.strftime('%H:%M:%S')}", flush=True)
    elapsed = time.time() - started
    _write_jsonl(out, predictions)
    receipt = {
        "schema": "qwen4-kev-pilot-predictions/1",
        "label_status": "development",
        "arm": "qwen4",
        "split": args.split,
        "roster_sha256": args.roster_sha256,
        "rows": len(rows),
        "counts": dict(usage),
        "server": {
            "url": base,
            "model": args.model,
            "props": {key: props.get(key) for key in ("model_path", "n_ctx", "build_info", "chat_template") if key in props},
            "temperature": 0.0,
            "top_p": 1.0,
            "max_tokens": args.max_tokens,
            "seed": args.seed,
            "thinking": "off",
            "single_sequence": True,
        },
        "tokens": {"prompt": prompt_tokens, "completion": completion_tokens},
        "wall_seconds": round(elapsed, 3),
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
        "predictions_sha256": sha256_file(out),
        "code": {"driver_sha256": sha256_file(Path(__file__))},
    }
    if args.receipt:
        Path(args.receipt).write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
    print(json.dumps(receipt, indent=1, sort_keys=True))


def _checkpoint_tree(root: Path, entry: dict) -> dict:
    pins = entry["checkpoint"]
    name = pins["best_manifest"]["name"]
    if name != "manifest.json":
        raise ValueError("unexpected Phase 1 checkpoint manifest name")
    manifest = json.loads(P.captured_bytes(root / name, pins["best_manifest"]["sha256"]))
    required = {"adapter/adapter_model.safetensors", "heads.safetensors"}
    if not required <= manifest["files"].keys():
        raise ValueError("frozen checkpoint lacks the native adapter or belief heads")
    files = []
    for path in sorted(root.rglob("*")):
        if path.is_file():
            files.append((path.relative_to(root).as_posix(), sha256_file(path)))
    actual = dict(files)
    if any(actual.get(k) != v for k, v in manifest["files"].items()):
        raise ValueError("checkpoint file differs from its manifest")
    tree = hashlib.sha256("".join(f"{n}\0{d}\n" for n, d in files).encode()).hexdigest()
    if tree != pins["best_tree_sha256"]:
        raise ValueError("checkpoint tree does not match the selected Phase 1 arm pin")
    return {"manifest_sha256": pins["best_manifest"]["sha256"], "best_tree_sha256": tree,
            "files": {n: d for n, d in files}, "files_sha256": actual}


def _check_base(root: Path, entry: dict) -> dict:
    staged = {}
    for key, digest in entry["staged_weights_sha256"].items():
        head, _, name = key.partition("/")
        if head.startswith("qwen3.5") and name:
            staged[name] = digest
    if not staged:
        raise ValueError("roster provenance has no base-weight pins")
    files = {p.name: sha256_file(p) for p in sorted(root.iterdir()) if p.is_file()}
    if files != staged:
        raise ValueError("base directory differs from the Phase 1 staged-weight record")
    return {"base_revision": entry["base"]["base_revision"], "files": files,
            "base_tree_sha256": hashlib.sha256(
                "".join(f"{n}\0{d}\n" for n, d in sorted(files.items())).encode()).hexdigest()}


def kev(args) -> None:
    import torch
    from r1.c3.train.model import PointerWrapper
    from r1.c3.train.run import gpu_lease
    from r1.c3.train.sft import predict_logits

    root, out = Path(args.roster), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out}: exists (never overwritten)")
    record = load_roster(root, args.roster_sha256)
    arm = args.arm
    if arm not in record["kev_phase1"]:
        raise SystemExit(f"{arm}: not in the roster provenance")
    entry = record["kev_phase1"][arm]
    checkpoint = Path(args.job_root) / "out" / "runs" / entry["checkpoint"]["run_dir"] / "stage_s" / "best"
    base = Path(args.base)
    checkpoint_record = _checkpoint_tree(checkpoint, entry)
    base_record = _check_base(base, entry)
    rows = split_rows(root, record, args.split)
    if args.limit:
        rows = rows[: args.limit]
    prompts = [decision_prompt(row["prompt"]) for row in rows]
    lease_log: list[dict] = []
    started = time.time()
    with gpu_lease(job=f"qwen4-kev-{arm}-{args.split}", lock_path=Path(args.gpu_lock),
                   log_path=Path(args.lease_log), gpu=args.gpu, run_log=lease_log):
        model = PointerWrapper(str(base), base_revision=entry["base"]["base_revision"], device="cuda",
                               dtype=torch.bfloat16, attn="sdpa")
        model.load(checkpoint)
        if model.kev.head.temperature != 1.0:
            raise SystemExit(f"{arm}: pointer temperature {model.kev.head.temperature} != 1")
        logits = predict_logits(model, prompts, batch_size=args.batch_size)
        probs = torch.softmax(torch.as_tensor(logits, dtype=torch.float64), dim=-1).numpy()
    elapsed = time.time() - started
    predictions = []
    invalid = Counter()
    for row, vector in zip(rows, probs, strict=True):
        if np.isfinite(vector).all():
            predictions.append({"proposal_id": row["proposal_id"], "probabilities": vector.tolist()})
        else:
            predictions.append({"proposal_id": row["proposal_id"], "invalid": "invalid_output"})
            invalid["invalid_output"] += 1
    _write_jsonl(out, predictions)
    receipt = {
        "schema": "qwen4-kev-pilot-predictions/1",
        "label_status": "development",
        "arm": arm,
        "split": args.split,
        "roster_sha256": args.roster_sha256,
        "rows": len(rows),
        "counts": {"valid": len(predictions) - sum(invalid.values()), **dict(invalid)},
        "model": {
            "base": str(base),
            "base_revision": base_record["base_revision"],
            "base_tree_sha256": base_record["base_tree_sha256"],
            "base_files": base_record["files"],
            "checkpoint": str(checkpoint),
            "checkpoint_manifest_sha256": checkpoint_record["manifest_sha256"],
            "checkpoint_tree_sha256": checkpoint_record["best_tree_sha256"],
            "checkpoint_files": checkpoint_record["files"],
            "pointer_temperature": 1.0,
            "dtype": "bfloat16",
            "attn": "sdpa",
            "batch_size": args.batch_size,
        },
        "gpu_lease": lease_log,
        "wall_seconds": round(elapsed, 3),
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
        "predictions_sha256": sha256_file(out),
        "code": {"driver_sha256": sha256_file(Path(__file__))},
    }
    if args.receipt:
        Path(args.receipt).write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
    print(json.dumps(receipt, indent=1, sort_keys=True))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    teach = commands.add_parser("teacher")
    teach.add_argument("--roster", type=Path, required=True)
    teach.add_argument("--roster-sha256", required=True)
    teach.add_argument("--split", choices=("train", "dev"), required=True)
    teach.add_argument("--out", type=Path, required=True)
    teach.add_argument("--receipt", type=Path)
    teach.add_argument("--url", default="http://127.0.0.1:8080")
    teach.add_argument("--model", default="qwen4-35b-a3b")
    teach.add_argument("--max-tokens", type=int, default=256)
    teach.add_argument("--seed", type=int, default=20261206)
    teach.add_argument("--timeout", type=float, default=600)
    teach.add_argument("--limit", type=int, default=0)
    teach.add_argument("--progress", type=int, default=0)
    teach.add_argument("--strict-requests", action="store_true")
    teach.set_defaults(func=teacher)
    k = commands.add_parser("kev")
    k.add_argument("--roster", type=Path, required=True)
    k.add_argument("--roster-sha256", required=True)
    k.add_argument("--arm", choices=("kev-0.8b", "kev-4b"), required=True)
    k.add_argument("--job-root", type=Path, required=True)
    k.add_argument("--base", type=Path, required=True)
    k.add_argument("--split", choices=("train", "dev"), required=True)
    k.add_argument("--out", type=Path, required=True)
    k.add_argument("--receipt", type=Path)
    k.add_argument("--gpu", required=True)
    k.add_argument("--gpu-lock", type=Path, required=True)
    k.add_argument("--lease-log", type=Path, required=True)
    k.add_argument("--batch-size", type=int, default=16)
    k.add_argument("--limit", type=int, default=0)
    k.set_defaults(func=kev)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
