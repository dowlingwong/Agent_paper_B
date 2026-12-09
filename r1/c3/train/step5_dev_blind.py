"""Development-only Step5 blind forecast and paired decision scorer.

The producer reads only manifest-bound train/dev *inputs*.  It never opens a
target or release label.  ``freeze`` seals predictions and failures before the
``score`` command is allowed to read the released fresh-seed audit labels.

All row-level predictions, attempts, targets and private scores stay on the
data host.  ``score`` also writes an aggregate-only public summary without
proposal IDs, search-start IDs, prompt text, label vectors or raw responses.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import time
import urllib.error
import urllib.parse
import urllib.request

import numpy as np

from r1.c3 import arms_freeze, rules
from r1.c3.arms import prior_moments
from r1.c3.train import metrics, qwen4_pilot as pilot
from r1.c3.train.types import BIN_OPTIONS

SCHEMA = "paperb-step5-dev-blind/1"
ROSTER_SHA = "dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b"
TRAIN_INPUT_SHA = "df983c813a81bf149327c15a42fde40607374c3a737d01b519ee842e84adb35f"
DEV_INPUT_SHA = "6e9f43553195db6a3501eec07e3081779c908d06bad67a271bf8b5e902664580"
DEV_IDS_SHA = "105473b7b3fa13b5d8dd6896ed2bc8fa27facc93c535253e90b9b3ab5d351720"
QWEN4_DEV_SHA = "a6b40e7f647805b74d8384cf3b6a98d7de066584b557cc75edfd5152919a7e71"
QWEN4_124_IDS_SHA = "993b17e59bf986211b0baddf8bd5893296c770940ca1befea849f6d708fe6ea1"
KEV4B_DEV_SHA = "429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded"
KEV_REFERENCE_POOLED_RPS = 0.002732
BOOTSTRAP_SEED = 20261206
BOOTSTRAP_DRAWS = 2000
RUN_PRICE_Z = 0.1
TRANSPORT_ATTEMPTS = 2
DEFAULT_MAX_TOKENS = 1024
DEFAULT_REASONING_EFFORT = "low"
FAILURE_CODES = {"invalid_output", "request_failed", "truncated"}
MIN_CELL_ROWS = 5
# Recheck 5, option (ii): only these comparisons, which share the full-181
# paired row set, may publish a pooled decision value.  The frozen reference
# and every Qwen4-124 comparison keep their decision values private because
# differencing across different row sets leaves a remainder on the non-shared
# rows whose support the published counts can fix at one row.
DECISION_PUBLICATION_ALLOWLIST = {
    "full_181": ("step5_vs_train_mean", "step5_vs_kev-4b"),
}
PENDING_NAME = "attempt.pending.json"
CONFIG_KEYS = {
    "endpoint", "requested_model", "reasoning_effort", "max_tokens", "temperature",
    "top_p", "timeout_seconds", "max_transport_attempts", "currency", "max_cost",
    "input_price_per_million", "cached_input_price_per_million", "output_price_per_million",
}


def canonical_json(value) -> bytes:
    return (json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def id_set_digest(ids) -> str:
    return hashlib.sha256(json.dumps(sorted(ids), separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def write_json(path: Path, value) -> None:
    with path.open("xb") as fh:
        fh.write(json.dumps(value, indent=1, sort_keys=True, allow_nan=False).encode() + b"\n")


def append_jsonl(path: Path, row: dict) -> None:
    with path.open("ab") as fh:
        fh.write(canonical_json(row))
        fh.flush()
        os.fsync(fh.fileno())


def read_jsonl(path: Path) -> list[dict]:
    with path.open("rb") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def _fsync_dir(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_pending(path: Path, record: dict) -> None:
    """Fsync one pending attempt before the request leaves the process."""
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("wb") as fh:
        fh.write(canonical_json(record))
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    _fsync_dir(path.parent)


def clear_pending(path: Path) -> None:
    if path.exists():
        path.unlink()
        _fsync_dir(path.parent)


def recover_pending(run_dir: Path, attempts_path: Path, expected: set[str], config: dict) -> None:
    """Charge a request that may have been billed before its final row was written.

    A pending record proves only that the request may have been sent.  It is
    converted into one conservative request_failed attempt, so the two-attempt
    cap and the cost cap both count it.  If the final attempt row is already
    durable, only the pending marker is removed.
    """
    path = run_dir / PENDING_NAME
    if not path.exists():
        return
    pending = json.loads(path.read_bytes())
    pid = pending.get("proposal_id")
    attempt = pending.get("attempt")
    if pid not in expected or type(attempt) is not int or attempt < 1:
        raise ValueError("pending attempt record is inconsistent with the dev roster")
    counts = Counter(row["proposal_id"] for row in read_jsonl(attempts_path))
    if attempt <= counts[pid]:
        clear_pending(path)
        return
    if attempt != counts[pid] + 1:
        raise ValueError("pending attempt is not the next attempt for its proposal")
    prompt_tokens = int(pending["prompt_tokens"])
    completion_tokens = int(pending["completion_tokens"])
    reservation = float(pending["reserved_cost"])
    usage = {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens,
             "total_tokens": prompt_tokens + completion_tokens, "cached_input_tokens": 0,
             "usage_complete": False, "cost_is_estimate": True, "cost": reservation}
    append_jsonl(attempts_path, {
        "proposal_id": pid, "attempt": attempt, "request_sent": True,
        "outcome": "request_failed", "http_status": None,
        "error_class": "PendingAttemptLost", "retryable": True, "usage": usage,
    })
    clear_pending(path)


def rows_from_bytes(raw: bytes) -> list[dict]:
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def write_stop(run_dir: Path, record: dict) -> None:
    path = run_dir / "RUN_STOPPED.json"
    if path.exists():
        if json.loads(path.read_text()) != record:
            raise ValueError("existing RUN_STOPPED.json differs from the current stop")
        return
    write_json(path, record)


def code_hashes() -> dict:
    c3 = Path(__file__).resolve().parents[1]
    train = Path(__file__).resolve().parent
    return {
        "step5_dev_blind.py": file_sha256(Path(__file__)),
        "qwen4_pilot.py": file_sha256(Path(pilot.__file__)),
        "kev_decision_value.py": file_sha256(train / "kev_decision_value.py"),
        "rules.py": file_sha256(c3 / "rules.py"),
        "arms.py": file_sha256(c3 / "arms.py"),
        "metrics.py": file_sha256(train / "metrics.py"),
        "labels.py": file_sha256(c3 / "labels.py"),
        "types.py": file_sha256(train / "types.py"),
    }


def load_config(path: Path) -> dict:
    config = json.loads(pilot.captured_bytes(path))
    if set(config) != CONFIG_KEYS:
        raise ValueError(f"config keys differ from the frozen schema: {sorted(config)}")
    endpoint = urllib.parse.urlsplit(config["endpoint"])
    if (endpoint.scheme != "https" or not endpoint.hostname or endpoint.username or endpoint.password
            or endpoint.query or endpoint.fragment or not endpoint.path.rstrip("/").endswith("/v1")):
        raise ValueError("endpoint must be an HTTPS StepFun base URL ending in /v1, without credentials or query")
    if not isinstance(config["requested_model"], str) or not config["requested_model"].strip():
        raise ValueError("requested_model must be the exact account-available model ID")
    if config["reasoning_effort"] not in {"low", "medium", "high", "xhigh", "max"}:
        raise ValueError("unsupported reasoning_effort")
    for key in ("max_tokens", "max_transport_attempts"):
        if type(config[key]) is not int or config[key] <= 0:
            raise ValueError(f"{key} must be a positive integer")
    if config["max_transport_attempts"] > TRANSPORT_ATTEMPTS:
        raise ValueError("the frozen protocol permits at most two transport attempts per edit")
    for key in ("temperature", "top_p", "timeout_seconds", "max_cost",
                "input_price_per_million", "cached_input_price_per_million", "output_price_per_million"):
        if type(config[key]) not in (int, float) or not math.isfinite(config[key]) or config[key] < 0:
            raise ValueError(f"{key} must be finite and nonnegative")
    if config["temperature"] != 0.0 or config["top_p"] != 1.0:
        raise ValueError("the frozen decoding protocol is temperature 0 and top_p 1")
    if config["cached_input_price_per_million"] > config["input_price_per_million"]:
        raise ValueError("cached input price cannot exceed cache-miss input price")
    if not isinstance(config["currency"], str) or not config["currency"].strip():
        raise ValueError("currency is required")
    return config


def config_digest(config: dict) -> str:
    return sha256_bytes(canonical_json(config))


def synthetic_prompt() -> dict:
    return {
        "state": "Synthetic label-free transport smoke. No experiment row, result, label or history is present.",
        "proposal": "Return a synthetic normalised 12-bin forecast; bin 0 means no change.",
        "question": "Output exactly one bare JSON array with 12 finite nonnegative probabilities in the supplied order.",
        "options": list(BIN_OPTIONS),
    }


def prompt_messages(prompt: dict) -> list[dict]:
    # This is deliberately the original serializer.  In particular, state is
    # not re-tokenized, re-truncated or rebuilt: its visible history stays byte
    # identical to the receipted Track P projection.
    return pilot.teacher_messages(prompt)


def prompt_digest(rows: list[dict]) -> str:
    h = hashlib.sha256()
    for row in rows:
        h.update(canonical_json({"proposal_id": row["proposal_id"], "messages": prompt_messages(row["prompt"])}))
    return h.hexdigest()


def load_roster(root: Path) -> tuple[dict, list[dict], list[dict], dict]:
    manifest = json.loads(pilot.captured_bytes(root / "manifest.json", ROSTER_SHA))
    if manifest.get("schema") != "qwen4-kev-pilot/1" or manifest.get("release_receipt_sha256") != pilot.SWEEP2_RECEIPT:
        raise ValueError("unexpected roster schema or release")
    train = pilot.read_rows(root / "train.inputs.jsonl", manifest["files"]["train.inputs.jsonl"])
    dev = pilot.read_rows(root / "dev.inputs.jsonl", manifest["files"]["dev.inputs.jsonl"])
    if (len(train), len(dev), len({r["instance"] for r in dev})) != (757, 181, 21):
        raise ValueError("unexpected train/dev population")
    if file_sha256(root / "train.inputs.jsonl") != TRAIN_INPUT_SHA or file_sha256(root / "dev.inputs.jsonl") != DEV_INPUT_SHA:
        raise ValueError("input bytes differ from the offline-audited originals")
    for row in train + dev:
        if set(row) != {"proposal_id", "node", "instance", "prompt"}:
            raise ValueError("unexpected input row fields")
        prompt_messages(row["prompt"])
    ids = [row["proposal_id"] for row in dev]
    if len(set(ids)) != 181:
        raise ValueError("duplicate dev proposal ID")
    if id_set_digest(ids) != DEV_IDS_SHA:
        raise ValueError("dev ID set differs from the frozen 181-row roster")
    tasks = sorted({row["node"] for row in dev})
    if len(tasks) != 7:
        raise ValueError("expected seven primary tasks")
    summary = {
        "schema": SCHEMA,
        "roster_sha256": ROSTER_SHA,
        "train_inputs_sha256": TRAIN_INPUT_SHA,
        "dev_inputs_sha256": DEV_INPUT_SHA,
        "dev_ids_sha256": DEV_IDS_SHA,
        "qwen4_124_ids_sha256": QWEN4_124_IDS_SHA,
        "train_rows": len(train),
        "dev_rows": len(dev),
        "dev_search_starts": len({row["instance"] for row in dev}),
        "dev_by_task": {node: {
            "rows": sum(row["node"] == node for row in dev),
            "search_starts": len({row["instance"] for row in dev if row["node"] == node}),
        } for node in tasks},
        "prompt_serialization_sha256": prompt_digest(dev),
        "dev_starts_also_present_in_kev_phase1_count": len(manifest["dev_starts_also_present_in_kev_phase1"]),
        "exclusions": manifest["exclusions"],
        "targets_read": False,
        "target_hashes_verified_pre_freeze": False,
        "target_files_present": {name: (root / name).exists() for name in ("train.targets.jsonl", "dev.targets.jsonl")},
        "code": code_hashes(),
    }
    return manifest, train, dev, summary


def prompt_token_upper_bound(messages: list[dict]) -> int:
    # UTF-8 bytes plus chat-envelope headroom is a conservative offline bound;
    # it is used only for budget reservation, never as reported actual usage.
    return len(canonical_json(messages)) + 128


def request_cost(config: dict, usage: dict) -> float:
    prompt = int(usage["prompt_tokens"])
    completion = int(usage["completion_tokens"])
    cached = min(prompt, int(usage.get("cached_input_tokens", 0)))
    return ((prompt - cached) * config["input_price_per_million"]
            + cached * config["cached_input_price_per_million"]
            + completion * config["output_price_per_million"]) / 1_000_000.0


def usage_from_reply(reply: dict, messages: list[dict], config: dict) -> dict:
    usage = reply.get("usage") or {}
    prompt_actual = usage.get("prompt_tokens")
    completion_actual = usage.get("completion_tokens")
    cached = usage.get("prompt_cache_hit_tokens", usage.get("cached_tokens", 0)) or 0
    for value in (prompt_actual, completion_actual, cached):
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError("provider token usage must be nonnegative integers")
    prompt = prompt_actual if prompt_actual is not None else prompt_token_upper_bound(messages)
    completion = completion_actual if completion_actual is not None else config["max_tokens"]
    cached = min(prompt, int(cached))
    result = {
        "prompt_tokens": prompt,
        "completion_tokens": completion,
        "total_tokens": prompt + completion,
        "cached_input_tokens": cached,
        "usage_complete": prompt_actual is not None and completion_actual is not None,
        "cost_is_estimate": prompt_actual is None or completion_actual is None,
    }
    result["cost"] = request_cost(config, result)
    return result


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


class TransportFailure(Exception):
    def __init__(self, status: int | None, retryable: bool, error_class: str, retry_after: float = 0.0):
        super().__init__(error_class)
        self.status = status
        self.retryable = retryable
        self.error_class = error_class
        self.retry_after = retry_after


def post_chat(config: dict, messages: list[dict]) -> dict:
    key = os.environ.get("STEP_API_KEY")
    if not key:
        raise RuntimeError("STEP_API_KEY is absent from the process environment")
    body = {
        "model": config["requested_model"],
        "messages": messages,
        "temperature": config["temperature"],
        "top_p": config["top_p"],
        "max_tokens": config["max_tokens"],
        "reasoning_effort": config["reasoning_effort"],
        "stream": False,
    }
    request = urllib.request.Request(
        config["endpoint"].rstrip("/") + "/chat/completions",
        data=canonical_json(body),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    try:
        with OPENER.open(request, timeout=config["timeout_seconds"]) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as exc:
        retry_after = 0.0
        try:
            retry_after = float(exc.headers.get("Retry-After", "0"))
        except (TypeError, ValueError):
            retry_after = 0.0
        return_code = exc.code
        exc.close()
        raise TransportFailure(return_code, return_code in {408, 429} or 500 <= return_code <= 599,
                               "HTTPError", min(max(retry_after, 0.0), 30.0)) from None
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError,
            UnicodeDecodeError, http.client.IncompleteRead) as exc:
        raise TransportFailure(None, True, type(exc).__name__) from None


def interpret_reply(reply: dict, config: dict, messages: list[dict]) -> tuple[str, list[float] | None, dict]:
    choices = reply.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        return "invalid_output", None, {"finish_reason": None, "actual_model": reply.get("model")}
    choice = choices[0]
    message = choice.get("message") or {}
    finish = choice.get("finish_reason")
    metadata = {
        "finish_reason": finish,
        "actual_model": reply.get("model"),
        "reasoning_content_present": bool(message.get("reasoning_content")),
        "response_id": reply.get("id"),
        "system_fingerprint": reply.get("system_fingerprint"),
    }
    if finish == "length":
        return "truncated", None, metadata
    if finish != "stop":
        return "invalid_output", None, metadata
    text = message.get("content")
    if not isinstance(text, str):
        return "invalid_output", None, metadata
    try:
        vector = pilot.parse_teacher(text.strip())
    except (ValueError, json.JSONDecodeError):
        return "invalid_output", None, metadata
    return "valid", vector, metadata


class Budget:
    def __init__(self, config: dict, prior_cost: float = 0.0):
        self.config = config
        self.spent = prior_cost

    def reserve(self, messages: list[dict]) -> float:
        usage = {
            "prompt_tokens": prompt_token_upper_bound(messages),
            "completion_tokens": self.config["max_tokens"],
            "cached_input_tokens": 0,
        }
        return request_cost(self.config, usage)

    def check(self, messages: list[dict]) -> None:
        if self.spent + self.reserve(messages) > self.config["max_cost"] + 1e-12:
            raise RuntimeError("request would exceed the author's total cost cap")

    def add(self, cost: float) -> None:
        # The attempt is recorded before this method is called.  If a provider
        # bill surprises the reservation, the next check stops collection and
        # freeze refuses an over-cap run; the billed attempt is never lost.
        self.spent += cost


def transport_failure_usage(config: dict, messages: list[dict]) -> dict:
    prompt = prompt_token_upper_bound(messages)
    completion = config["max_tokens"]
    usage = {"prompt_tokens": prompt, "completion_tokens": completion, "total_tokens": prompt + completion,
             "cached_input_tokens": 0, "usage_complete": False, "cost_is_estimate": True}
    usage["cost"] = request_cost(config, usage)
    return usage


def _smoke_pending_path(out: Path) -> Path:
    return out.parent / (out.name + ".pending.json")


def smoke(args) -> None:
    config = load_config(args.config)
    digest = config_digest(config)
    messages = prompt_messages(synthetic_prompt())
    out = Path(args.out)
    pending_path = _smoke_pending_path(out)
    # A marker for a different --out is an unreconciled smoke that may have
    # been billed.  Refuse rather than silently starting a second sequence.
    orphans = sorted(path for path in out.parent.glob("*.pending.json")
                     if path != pending_path and path.name != PENDING_NAME)
    if orphans:
        raise ValueError(f"orphaned smoke pending marker for a different --out: {orphans[0]}")
    pending_cost = 0.0
    pending_attempt = None
    if pending_path.exists():
        # A marker proves that a previous smoke process may have sent a billed
        # request without writing its receipt.  Charge its reservation once
        # and count it against the two-attempt cap before any new send.
        pending = json.loads(pending_path.read_bytes())
        if pending.get("config_sha256") != digest:
            raise ValueError("pending smoke attempt belongs to a different config")
        pending_cost = float(pending["reserved_cost"])
        pending_prompt = int(pending["prompt_tokens"])
        pending_completion = int(pending["completion_tokens"])
        pending_attempt = {
            "attempt": int(pending.get("attempt", 1)), "request_sent": True,
            "outcome": "request_failed", "http_status": None,
            "error_class": "PendingAttemptLost", "retryable": True,
            "usage": {"prompt_tokens": pending_prompt, "completion_tokens": pending_completion,
                      "total_tokens": pending_prompt + pending_completion,
                      "cached_input_tokens": 0, "usage_complete": False,
                      "cost_is_estimate": True, "cost": pending_cost},
        }
        clear_pending(pending_path)
    prior_paths = [Path(path) for path in getattr(args, "prior_smoke", [])]
    prior_receipts = [json.loads(pilot.captured_bytes(path)) for path in prior_paths]
    if any(receipt.get("config_sha256") != digest for receipt in prior_receipts):
        raise ValueError("prior smoke receipt config differs from this smoke")
    prior_cost = sum(float(receipt["cost"]) for receipt in prior_receipts)
    budget = Budget(config, prior_cost + pending_cost)
    attempts = [pending_attempt] if pending_attempt else []
    outcome, vector, metadata = "request_failed", None, {}
    total_usage = Counter()
    total_cost = pending_cost
    cost_is_estimate = pending_attempt is not None
    first_attempt = pending_attempt["attempt"] + 1 if pending_attempt else 1
    for attempt in range(first_attempt, config["max_transport_attempts"] + 1):
        budget.check(messages)
        record = {"attempt": attempt, "request_sent": True}
        # Fsynced before the request can leave the process, exactly as in infer.
        write_pending(pending_path, {
            "config_sha256": digest, "attempt": attempt, "request_sent": True,
            "reserved_cost": budget.reserve(messages),
            "prompt_tokens": prompt_token_upper_bound(messages),
            "completion_tokens": config["max_tokens"], "currency": config["currency"],
            "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        })
        try:
            reply = post_chat(config, messages)
            try:
                usage = usage_from_reply(reply, messages, config)
                outcome, vector, metadata = interpret_reply(reply, config, messages)
            except (AttributeError, KeyError, TypeError, ValueError):
                raise TransportFailure(200, True, "MalformedUsage") from None
        except TransportFailure as exc:
            usage = transport_failure_usage(config, messages)
            record |= {"outcome": "request_failed", "http_status": exc.status,
                       "error_class": exc.error_class, "retryable": exc.retryable, "usage": usage}
            attempts.append(record)
            total_cost += usage["cost"]
            cost_is_estimate = True
            budget.add(usage["cost"])
            clear_pending(pending_path)
            if exc.retryable and attempt < config["max_transport_attempts"]:
                if exc.retry_after:
                    time.sleep(exc.retry_after)
                continue
            break
        record |= {"outcome": outcome, "http_status": 200, "actual_model": metadata.get("actual_model"),
                   "finish_reason": metadata.get("finish_reason"), "usage": usage}
        if outcome == "valid":
            record["probabilities"] = vector
        elif outcome in FAILURE_CODES:
            record["invalid"] = outcome
        attempts.append(record)
        total_cost += usage["cost"]
        cost_is_estimate = cost_is_estimate or usage["cost_is_estimate"]
        budget.add(usage["cost"])
        clear_pending(pending_path)
        break
    for record in attempts:
        for key in ("prompt_tokens", "completion_tokens", "total_tokens", "cached_input_tokens"):
            total_usage[key] += int(record["usage"].get(key, 0))
    usage = dict(total_usage) | {"usage_complete": not cost_is_estimate, "cost_is_estimate": cost_is_estimate,
                                 "cost": total_cost}
    actual_model = metadata.get("actual_model")
    receipt = {
        "schema": SCHEMA + "-smoke/1",
        "synthetic_label_free": True,
        "config": config,
        "config_sha256": digest,
        "requested_model": config["requested_model"],
        "served_model": actual_model,
        "output_valid": outcome == "valid",
        "outcome": outcome,
        "bin_count": len(vector) if vector is not None else 0,
        "probability_sum": sum(vector) if vector is not None else None,
        "attempts": attempts,
        "usage": usage,
        "cost": total_cost,
        "cost_is_estimate": cost_is_estimate,
        "usage_complete": usage["usage_complete"],
        "prior_smoke_receipts": [str(path.resolve()) for path in prior_paths],
        "prior_smoke_receipt_sha256": [file_sha256(path) for path in prior_paths],
        "prior_cost": prior_cost,
        "cumulative_cost": prior_cost + total_cost,
        "currency": config["currency"],
        "code": code_hashes(),
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    write_json(out, receipt)
    if outcome != "valid" or not actual_model:
        raise SystemExit("synthetic smoke failed; dev collection is not allowed")
    if budget.spent > config["max_cost"] + 1e-12:
        raise SystemExit("synthetic smoke exceeded the author's total cost cap; dev collection is not allowed")
    print(json.dumps({"smoke": "PASS", "served_model": actual_model, "cost": total_cost,
                      "currency": config["currency"], "usage": usage}, sort_keys=True))


def _load_smoke(paths: list[Path], digest: str) -> tuple[str, float, bool, int, int]:
    served, cost, estimated = set(), 0.0, False
    failed_receipts = api_requests = 0
    supplied = {file_sha256(path) for path in paths}
    for path in paths:
        receipt = json.loads(pilot.captured_bytes(path))
        if receipt.get("config_sha256") != digest:
            raise ValueError("smoke receipt does not match the frozen config")
        if not set(receipt.get("prior_smoke_receipt_sha256") or []) <= supplied:
            raise ValueError("infer must include every prior smoke receipt")
        cost += float(receipt["cost"])
        estimated = estimated or bool(receipt.get("cost_is_estimate"))
        api_requests += len(receipt.get("attempts", []))
        if receipt.get("output_valid"):
            if not receipt.get("served_model"):
                raise ValueError("passing smoke receipt has no served model ID")
            served.add(receipt["served_model"])
        else:
            failed_receipts += 1
    if len(served) != 1:
        raise ValueError("smoke receipts do not contain one consistent passing served model")
    return served.pop(), cost, estimated, failed_receipts, api_requests


def _prediction_rows(path: Path, expected: set[str]) -> tuple[dict, dict]:
    rows = read_jsonl(path)
    valid, invalid = pilot.predictions(rows, expected)
    return valid, invalid


def infer(args) -> None:
    config = load_config(args.config)
    digest = config_digest(config)
    _, _, dev, summary = load_roster(args.roster)
    if summary["prompt_serialization_sha256"] != args.prompt_sha256:
        raise ValueError("prompt serialization differs from the reviewed digest")
    served_model, smoke_cost, smoke_estimated, smoke_failed, smoke_api_requests = _load_smoke(args.smoke, digest)
    smoke_paths = [str(path.resolve()) for path in args.smoke]
    smoke_hashes = [file_sha256(path) for path in args.smoke]
    run_dir = args.run_dir
    freeze_path = run_dir / "FREEZE.json"
    if freeze_path.exists():
        raise ValueError("run is frozen; inference cannot resume or change it")
    if (run_dir / "RUN_STOPPED.json").exists():
        raise ValueError("run stopped on a non-retryable provider failure; resume refuses")
    if not run_dir.exists():
        run_dir.mkdir(parents=True, exist_ok=False)
        write_json(run_dir / "RUN.json", {
            "schema": SCHEMA + "-run/1", "config": config, "config_sha256": digest,
            "roster_sha256": ROSTER_SHA, "dev_inputs_sha256": DEV_INPUT_SHA,
            "prompt_serialization_sha256": summary["prompt_serialization_sha256"],
            "smoke_served_model": served_model, "smoke_cost": smoke_cost,
            "smoke_cost_is_estimate": smoke_estimated, "smoke_failed_receipts": smoke_failed,
            "smoke_api_requests": smoke_api_requests, "smoke_receipts": smoke_paths,
            "smoke_receipt_sha256": smoke_hashes,
            "code": code_hashes(), "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        })
    run = json.loads((run_dir / "RUN.json").read_text())
    if (run["config_sha256"] != digest or run["prompt_serialization_sha256"] != summary["prompt_serialization_sha256"]
            or run["smoke_receipts"] != smoke_paths or run["smoke_served_model"] != served_model
            or run.get("smoke_receipt_sha256") != smoke_hashes or float(run["smoke_cost"]) != smoke_cost):
        raise ValueError("resume config, prompt or smoke receipts differ from the original run")
    expected = {row["proposal_id"] for row in dev}
    predictions_path, attempts_path = run_dir / "predictions.jsonl", run_dir / "attempts.jsonl"
    predictions_path.touch(exist_ok=True)
    attempts_path.touch(exist_ok=True)
    recover_pending(run_dir, attempts_path, expected, config)
    existing = read_jsonl(predictions_path)
    valid, invalid = _prediction_rows(predictions_path, expected)
    if invalid.get("invalid_vector"):
        raise ValueError("existing prediction file contains an invalid vector")
    terminal = set(valid) | {row["proposal_id"] for row in existing if "invalid" in row}
    attempt_rows = read_jsonl(attempts_path)
    attempt_counts = Counter(row["proposal_id"] for row in attempt_rows)
    if set(attempt_counts) - expected:
        raise ValueError("attempt ledger contains an unexpected proposal ID")
    last_attempt = {}
    seen_attempts = Counter()
    for row in attempt_rows:
        pid = row["proposal_id"]
        seen_attempts[pid] += 1
        if row["attempt"] != seen_attempts[pid]:
            raise ValueError("attempt ledger is not sequential by proposal ID")
        last_attempt[pid] = row
    attempt_counts = seen_attempts
    # Recover a response whose attempt record was fsynced just before a crash
    # but whose separate prediction append did not complete.
    for pid, last in last_attempt.items():
        if pid in terminal:
            continue
        outcome = last["outcome"]
        if outcome != "request_failed" and last.get("actual_model") != served_model:
            raise ValueError("completed response has no matching served model ID; collection stopped before freeze")
        if outcome == "valid":
            append_jsonl(predictions_path, {"proposal_id": pid, "probabilities": last["probabilities"]})
            terminal.add(pid)
        elif outcome in {"invalid_output", "truncated"}:
            append_jsonl(predictions_path, {"proposal_id": pid, "invalid": outcome})
            terminal.add(pid)
        elif outcome == "request_failed" and last.get("retryable") is False:
            write_stop(run_dir, {"reason": "non_retryable_http_failure", "proposal_id": pid,
                                 "attempt": attempt_counts[pid], "http_status": last.get("http_status"),
                                 "terminal_rows": len(terminal), "planned_rows": len(expected),
                                 "cost": sum(float(row.get("usage", {}).get("cost", 0.0))
                                             for row in attempt_rows),
                                 "currency": config["currency"]})
            raise SystemExit("non-retryable provider failure; no freeze is permitted")
        elif outcome == "request_failed" and attempt_counts[pid] >= config["max_transport_attempts"]:
            append_jsonl(predictions_path, {"proposal_id": pid, "invalid": "request_failed"})
            terminal.add(pid)
    budget = Budget(config, smoke_cost + sum(float(row.get("usage", {}).get("cost", 0.0))
                                             for row in attempt_rows))
    pending_path = run_dir / PENDING_NAME
    for row in dev:
        pid = row["proposal_id"]
        if pid in terminal:
            continue
        messages = prompt_messages(row["prompt"])
        while attempt_counts[pid] < config["max_transport_attempts"]:
            try:
                budget.check(messages)
            except RuntimeError as exc:
                write_stop(run_dir, {"reason": "budget_exhausted", "terminal_rows": len(terminal),
                                     "planned_rows": len(expected), "cost": budget.spent,
                                     "currency": config["currency"]})
                raise SystemExit(str(exc)) from None
            attempt_counts[pid] += 1
            record = {"proposal_id": pid, "attempt": attempt_counts[pid], "request_sent": True}
            # The pending marker is fsynced before the request can leave the
            # process, so a crash after the send cannot hide a billed attempt.
            write_pending(pending_path, {
                "proposal_id": pid, "attempt": attempt_counts[pid], "request_sent": True,
                "reserved_cost": budget.reserve(messages),
                "prompt_tokens": prompt_token_upper_bound(messages),
                "completion_tokens": config["max_tokens"], "currency": config["currency"],
                "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            })
            try:
                reply = post_chat(config, messages)
                try:
                    usage = usage_from_reply(reply, messages, config)
                    outcome, vector, metadata = interpret_reply(reply, config, messages)
                except (AttributeError, KeyError, TypeError, ValueError):
                    raise TransportFailure(200, True, "MalformedUsage") from None
            except TransportFailure as exc:
                usage = transport_failure_usage(config, messages)
                record |= {"outcome": "request_failed", "http_status": exc.status,
                           "error_class": exc.error_class, "retryable": exc.retryable, "usage": usage}
                append_jsonl(attempts_path, record)
                clear_pending(pending_path)
                budget.add(usage["cost"])
                if exc.retryable and attempt_counts[pid] < config["max_transport_attempts"]:
                    if exc.retry_after:
                        time.sleep(exc.retry_after)
                    continue
                if exc.retryable is False:
                    # A non-retryable provider response ends the run with no
                    # terminal prediction and no freeze (protocol §4).
                    write_stop(run_dir, {"reason": "non_retryable_http_failure", "proposal_id": pid,
                                         "attempt": attempt_counts[pid], "http_status": exc.status,
                                         "terminal_rows": len(terminal), "planned_rows": len(expected),
                                         "cost": budget.spent, "currency": config["currency"]})
                    raise SystemExit("non-retryable provider failure; no freeze is permitted")
                append_jsonl(predictions_path, {"proposal_id": pid, "invalid": "request_failed"})
                terminal.add(pid)
                break
            actual_model = metadata.get("actual_model")
            record |= {"outcome": outcome, "http_status": 200, "actual_model": actual_model,
                       "finish_reason": metadata.get("finish_reason"),
                       "reasoning_content_present": metadata.get("reasoning_content_present"),
                       "response_id": metadata.get("response_id"),
                       "system_fingerprint": metadata.get("system_fingerprint"), "usage": usage}
            if outcome == "valid":
                record["probabilities"] = vector
            elif outcome in FAILURE_CODES:
                record["invalid"] = outcome
            append_jsonl(attempts_path, record)
            clear_pending(pending_path)
            budget.add(usage["cost"])
            if actual_model != served_model:
                raise ValueError("served model ID changed between smoke and dev; collection stopped before freeze")
            if outcome == "valid":
                append_jsonl(predictions_path, {"proposal_id": pid, "probabilities": vector})
            else:
                append_jsonl(predictions_path, {"proposal_id": pid, "invalid": outcome})
            terminal.add(pid)
            break
    if terminal != expected:
        write_stop(run_dir, {"reason": "budget_or_incomplete", "terminal_rows": len(terminal),
                             "planned_rows": len(expected), "cost": budget.spent,
                             "currency": config["currency"]})
        raise SystemExit("run incomplete; no freeze is permitted")
    if budget.spent > config["max_cost"] + 1e-12:
        write_stop(run_dir, {"reason": "budget_exceeded", "terminal_rows": len(terminal),
                             "planned_rows": len(expected), "cost": budget.spent,
                             "currency": config["currency"]})
        raise SystemExit("run exceeded the author's total cost cap; no freeze is permitted")
    ready_path = run_dir / "READY_FOR_FREEZE.json"
    ready = {"rows": len(expected), "cost": budget.spent, "currency": config["currency"],
             "served_model": served_model}
    if ready_path.exists():
        if json.loads(ready_path.read_text()) != ready:
            raise ValueError("existing ready receipt differs from the resumed run")
    else:
        write_json(ready_path, ready)
    print(json.dumps({"ready_for_freeze": True, "rows": len(expected), "cost": budget.spent,
                      "currency": config["currency"]}, sort_keys=True))


def freeze(args) -> None:
    run_dir = args.run_dir
    if (run_dir / "FREEZE.json").exists():
        raise ValueError("run already has a FREEZE.json")
    if (run_dir / "RUN_STOPPED.json").exists():
        raise ValueError("run stopped on a non-retryable provider failure; no freeze is permitted")
    if (run_dir / PENDING_NAME).exists():
        raise ValueError("run has an un-recovered pending attempt; resume inference before freeze")
    run_raw = (run_dir / "RUN.json").read_bytes()
    run = json.loads(run_raw)
    if config_digest(run["config"]) != run["config_sha256"]:
        raise ValueError("RUN.json config digest is inconsistent")
    if run.get("code") != code_hashes():
        raise ValueError("producer code changed between inference and freeze")
    _, _, dev, summary = load_roster(args.roster)
    if (run.get("schema") != SCHEMA + "-run/1" or run.get("roster_sha256") != ROSTER_SHA
            or run.get("dev_inputs_sha256") != DEV_INPUT_SHA
            or run.get("prompt_serialization_sha256") != summary["prompt_serialization_sha256"]):
        raise ValueError("RUN.json roster, input or prompt binding differs from the current audited inputs")
    expected = {row["proposal_id"] for row in dev}
    dev_by_id = {row["proposal_id"]: row for row in dev}
    predictions_path = run_dir / "predictions.jsonl"
    rows = read_jsonl(predictions_path)
    valid, invalid = _prediction_rows(predictions_path, expected)
    if invalid.get("missing") or invalid.get("invalid_vector") or len(rows) != len(expected):
        raise ValueError("freeze requires exactly one terminal row for every planned dev ID")
    by_id = pilot._indexed(rows)
    failures = [{"proposal_id": pid, "invalid": by_id[pid]["invalid"],
                 "attempts": sum(row["proposal_id"] == pid for row in read_jsonl(run_dir / "attempts.jsonl"))}
                for pid in sorted(expected - set(valid))]
    failures_path = run_dir / "failures.jsonl"
    if failures_path.exists():
        if read_jsonl(failures_path) != failures:
            raise ValueError("existing failure list differs from the sealed predictions")
    else:
        with failures_path.open("xb") as fh:
            for row in failures:
                fh.write(canonical_json(row))
    attempts = read_jsonl(run_dir / "attempts.jsonl")
    for row in attempts:
        status = row.get("http_status")
        if type(status) is int and 400 <= status < 500 and status not in (408, 429):
            raise ValueError("attempt ledger contains a non-retryable HTTP 4xx; no freeze is permitted")
        # Defence in depth: a refused redirect (3xx) and any other failure the
        # transport marked non-retryable must block freeze even if the stop
        # file was removed by hand.
        if row.get("retryable") is False:
            raise ValueError("attempt ledger contains a non-retryable transport failure; no freeze is permitted")
    attempts_by_id = defaultdict(list)
    for row in attempts:
        attempts_by_id[row["proposal_id"]].append(row)
    if set(attempts_by_id) != expected:
        raise ValueError("attempt ledger does not cover the exact dev ID set")
    for pid in expected:
        ledger = attempts_by_id[pid]
        if [row["attempt"] for row in ledger] != list(range(1, len(ledger) + 1)):
            raise ValueError("attempt ledger is not sequential by proposal ID")
        if not 1 <= len(ledger) <= run["config"]["max_transport_attempts"]:
            raise ValueError("attempt count outside the frozen transport policy")
        for row in ledger:
            if row["outcome"] != "request_failed" and row.get("actual_model") != run["smoke_served_model"]:
                raise ValueError("completed response has no matching served model ID")
            if row["outcome"] == "request_failed" and row.get("actual_model") not in (None, run["smoke_served_model"]):
                raise ValueError("transport failure has an inconsistent served model ID")
        last = ledger[-1]
        if pid in valid:
            if last["outcome"] != "valid" or sum(row["outcome"] == "valid" for row in ledger) != 1:
                raise ValueError("a valid forecast must have exactly one accepted request and no later attempt")
            if by_id[pid]["probabilities"] != last.get("probabilities"):
                raise ValueError("prediction vector differs from its accepted attempt")
        elif by_id[pid]["invalid"] in {"invalid_output", "truncated"}:
            if last["outcome"] != by_id[pid]["invalid"] or last.get("invalid") != by_id[pid]["invalid"]:
                raise ValueError("format failure was retried or differs from its terminal attempt")
        elif by_id[pid]["invalid"] == "request_failed":
            exhausted = (len(ledger) == run["config"]["max_transport_attempts"]
                         or ledger[-1].get("retryable") is False)
            if not exhausted or any(row["outcome"] != "request_failed" for row in ledger):
                raise ValueError("request_failed must be non-retryable or exhaust the capped transport attempts")
    smoke_raws = [Path(path).read_bytes() for path in run["smoke_receipts"]]
    smoke_receipts = [json.loads(raw) for raw in smoke_raws]
    if run.get("smoke_receipt_sha256") != [sha256_bytes(raw) for raw in smoke_raws]:
        raise ValueError("smoke receipt bytes changed before freeze")
    if any(receipt.get("config_sha256") != run["config_sha256"] for receipt in smoke_receipts):
        raise ValueError("smoke receipt config changed before freeze")
    passing = [receipt for receipt in smoke_receipts if receipt.get("output_valid")]
    if not passing or {receipt.get("served_model") for receipt in passing} != {run["smoke_served_model"]}:
        raise ValueError("smoke receipts do not establish the frozen served model")
    if sum(float(receipt["cost"]) for receipt in smoke_receipts) != float(run["smoke_cost"]):
        raise ValueError("smoke cost changed before freeze")
    smoke_tokens, dev_tokens = Counter(), Counter()
    for receipt in smoke_receipts:
        for key in ("prompt_tokens", "completion_tokens", "total_tokens", "cached_input_tokens"):
            smoke_tokens[key] += int(receipt["usage"].get(key, 0))
    cost = run["smoke_cost"]
    for row in attempts:
        usage = row.get("usage") or {}
        for key in ("prompt_tokens", "completion_tokens", "total_tokens", "cached_input_tokens"):
            dev_tokens[key] += int(usage.get(key, 0))
        cost += float(usage.get("cost", 0.0))
    if cost > run["config"]["max_cost"] + 1e-12:
        raise ValueError("freeze refuses a run above the author's total cost cap")
    usage_totals = smoke_tokens + dev_tokens
    receipt = {
        "schema": SCHEMA + "-freeze/1",
        "label_status": "development",
        "targets_read": False,
        "run_sha256": sha256_bytes(run_raw),
        "config": run["config"], "config_sha256": run["config_sha256"],
        "roster_sha256": ROSTER_SHA, "dev_inputs_sha256": DEV_INPUT_SHA,
        "dev_ids_sha256": DEV_IDS_SHA, "qwen4_124_ids_sha256": QWEN4_124_IDS_SHA,
        "prompt_serialization_sha256": summary["prompt_serialization_sha256"],
        "predictions_sha256": file_sha256(predictions_path),
        "failures_sha256": file_sha256(failures_path),
        "attempts_sha256": file_sha256(run_dir / "attempts.jsonl"),
        "rows": len(rows), "valid": len(valid), "failures": dict(Counter(row["invalid"] for row in failures)),
        "row_failure_rate": len(failures) / len(expected),
        "valid_by_task": {node: sum(dev_by_id[pid]["node"] == node for pid in valid) for node in summary["dev_by_task"]},
        "api_requests": len(attempts),
        "total_api_requests": len(attempts) + sum(len(receipt.get("attempts", [])) for receipt in smoke_receipts),
        "transport_retries": len(attempts) - len(expected), "smoke_requests": run["smoke_api_requests"],
        "smoke_failed_receipts": run["smoke_failed_receipts"],
        "smoke_transport_retries": run["smoke_api_requests"] - len(smoke_receipts),
        "tokens": dict(usage_totals), "dev_tokens": dict(dev_tokens), "smoke_tokens": dict(smoke_tokens),
        "usage_complete": all(receipt["usage"].get("usage_complete", False) for receipt in smoke_receipts)
                          and all(row.get("usage", {}).get("usage_complete", False) for row in attempts),
        "cost": cost, "cost_is_estimate": any(receipt.get("cost_is_estimate") for receipt in smoke_receipts)
                                   or any(row.get("usage", {}).get("cost_is_estimate", False) for row in attempts)
                                   or any(row["outcome"] == "request_failed" for row in attempts),
        "currency": run["config"]["currency"], "budget": run["config"]["max_cost"],
        "requested_model": run["config"]["requested_model"], "served_model": run["smoke_served_model"],
        "code": code_hashes(), "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    write_json(run_dir / "FREEZE.json", receipt)
    print(json.dumps({"frozen": True, "predictions_sha256": receipt["predictions_sha256"],
                      "failures_sha256": receipt["failures_sha256"], "valid": len(valid),
                      "failures": receipt["failures"]}, sort_keys=True))


def _coverage(rows: list[dict], expected: set[str], dev_by_id: dict) -> dict:
    valid, invalid = pilot.predictions(rows, expected)
    return {
        "valid": len(valid), "invalid_or_missing": invalid,
        "valid_by_task": {node: sum(dev_by_id[pid]["node"] == node for pid in valid)
                          for node in sorted({row["node"] for row in dev_by_id.values()})},
    }


def _rps_comparison(left_name: str, right_name: str, left: dict, right: dict,
                    ids: set[str], dev: dict, draws: int) -> dict:
    values = defaultdict(lambda: defaultdict(list))
    count = 0
    for pid in sorted(ids):
        row = dev[pid]
        y = pilot.probability(row["y"])
        lp, rp = left[pid], right[pid]
        ls, rs = float(metrics.rps(lp, y)), float(metrics.rps(rp, y))
        values[row["node"]][row["instance"]].append([ls, rs, ls - rs])
        count += 1
    if not count:
        raise ValueError(f"no valid paired rows for {left_name} vs {right_name}")
    task, pooled, equal = pilot._estimate(values, draws, np.random.default_rng(BOOTSTRAP_SEED))
    return {"left": left_name, "right": right_name, "paired_rows": count,
            "paired_search_starts": len({dev[pid]["instance"] for pid in ids}),
            "tasks_in_estimate": sorted(values), "columns": ["left_rps", "right_rps", "left_minus_right_rps"],
            "by_task": task, "pooled": pooled, "equal_task": equal,
            "single_start_tasks": [node for node, groups in values.items() if len(groups) == 1]}


def decision_outcome(run_left, run_right, keep_left, keep_right, gain: float):
    """Left-minus-right one-step value in node-noise units."""
    rl, rr = int(run_left), int(run_right)
    kl, kr = int(keep_left), int(keep_right)
    net_runs = rl - rr
    retained = gain * (rl * kl - rr * kr)
    utility = retained - RUN_PRICE_Z * net_runs
    if net_runs:
        group = "left_only_runs" if rl else "right_only_runs"
    elif rl and kl != kr:
        group = "left_only_keeps" if kl else "right_only_keeps"
    else:
        group = "agree"
    return group, [net_runs, retained, utility]


def _decision_comparison(left_name: str, right_name: str, left: dict, right: dict,
                         ids: set[str], dev: dict, labels: dict, draws: int) -> dict:
    values = defaultdict(lambda: defaultdict(list))
    counts = Counter()
    run_table = Counter({"both_run": 0, "left_only_run": 0, "right_only_run": 0, "both_skip": 0})
    keep_table = Counter({"both_keep": 0, "left_only_keep": 0, "right_only_keep": 0, "both_discard": 0})
    directions = {name: Counter() for name in ("agree", "left_only_runs", "right_only_runs",
                                               "left_only_keeps", "right_only_keeps")}
    rows_private = []
    for pid in sorted(ids):
        row = dev[pid]
        sigma = float(row["sigma_node"])
        sigma_cmp = float(row["sigma_cmp"])
        delta_hat = float(row["delta_hat"])
        if not math.isfinite(sigma) or sigma <= 0:
            raise ValueError("invalid node noise scale")
        if not math.isfinite(sigma_cmp) or sigma_cmp <= 0 or not math.isfinite(delta_hat):
            raise ValueError("invalid comparison noise or current-trial observation")
        vectors = np.stack((left[pid], right[pid]))
        pi, mu, tau = prior_moments(vectors, [row, row])
        run = rules.execute(pi, mu, tau, row["sigma_cmp"], RUN_PRICE_Z * sigma)
        keep = rules.keep(row["delta_hat"], mu, tau, row["sigma_cmp"])
        label = labels[pid]
        k_label = label["soft_parameters"]["k_label"]
        if type(k_label) is not int or k_label < 1:
            raise ValueError("invalid fresh-seed label count")
        gain = float(label["delta_label"]) / sigma
        if not math.isfinite(gain):
            raise ValueError("invalid fresh-seed measured gain")
        group, outcome = decision_outcome(run[0], run[1], keep[0], keep[1], gain)
        both_run = bool(run.all())
        run_flip = bool(run[0] != run[1])
        keep_flip = bool(both_run and keep[0] != keep[1])
        both_actual_keep = bool(run[0] and keep[0]) and bool(run[1] and keep[1])
        counts.update({"paired_rows": 1, "both_run": both_run, "run_flips": run_flip,
                       "keep_flips_given_both_run": keep_flip,
                       "left_runs": int(run[0]), "right_runs": int(run[1]),
                       "left_skips": int(not run[0]), "right_skips": int(not run[1]),
                       "left_actual_keeps": int(run[0] and keep[0]),
                       "right_actual_keeps": int(run[1] and keep[1]),
                       "both_actual_keeps": int(both_actual_keep),
                       "left_actual_discards": int(run[0] and not keep[0]),
                       "right_actual_discards": int(run[1] and not keep[1]),
                       "partial_label_rows": int(k_label < 5)})
        run_table["both_run" if run.all() else "left_only_run" if run[0] else
                  "right_only_run" if run[1] else "both_skip"] += 1
        if both_run:
            keep_table["both_keep" if keep.all() else "left_only_keep" if keep[0] else
                       "right_only_keep" if keep[1] else "both_discard"] += 1
        directions[group].update(dict(zip(("net_runs", "retained_gain", "net_utility"), outcome)))
        directions[group].update(rows=1, candidate_gain=gain)
        values[row["node"]][row["instance"]].append(outcome)
        rows_private.append({"proposal_id": pid, "instance": row["instance"], "node": row["node"],
                             "left_run": bool(run[0]), "right_run": bool(run[1]),
                             "left_keep": bool(keep[0]), "right_keep": bool(keep[1]),
                             "direction": group, "gain_z": gain,
                             **dict(zip(("net_runs", "retained_gain", "net_utility"), outcome))})
    if not rows_private:
        raise ValueError(f"no valid paired decision rows for {left_name} vs {right_name}")
    task, pooled, equal = pilot._estimate(values, draws, np.random.default_rng(BOOTSTRAP_SEED))
    ordered = sorted(rows_private, key=lambda row: row["net_utility"])
    xor_keep_rows = sum(bool(row["left_run"] and row["left_keep"])
                        != bool(row["right_run"] and row["right_keep"])
                        for row in rows_private)
    def utility_bin(value):
        if value <= -1.0:
            return "<= -1"
        if value <= -0.1:
            return "(-1, -0.1]"
        if value < 0.0:
            return "(-0.1, 0)"
        if value < 0.1:
            return "[0, 0.1)"
        if value < 1.0:
            return "[0.1, 1)"
        return ">= 1"
    def sensitivity(case):
        return {"task": case["node"], "direction": case["direction"],
                "net_utility_bin": utility_bin(case["net_utility"])}
    return {
        "left": left_name, "right": right_name, "paired_rows": len(rows_private),
        "paired_search_starts": len({row["instance"] for row in rows_private}),
        "tasks_in_estimate": sorted(values), "columns": ["net_runs", "retained_gain", "net_utility"],
        "counts": dict(counts), "run_table": dict(run_table),
        "keep_table_given_both_run": dict(keep_table),
        "xor_keep_rows": xor_keep_rows,
        "totals_by_direction": {name: dict(directions[name]) for name in directions},
        "by_task": task, "pooled": pooled, "equal_task": equal,
        "single_start_tasks": [node for node, groups in values.items() if len(groups) == 1],
        "largest_negative_cases": ordered[:3], "largest_positive_cases": list(reversed(ordered[-3:])),
        "case_sensitivity": {"largest_negative": sensitivity(ordered[0]),
                             "largest_positive": sensitivity(ordered[-1])},
        "rows_private": rows_private,
    }


def _comparison(left_name: str, right_name: str, left_rows: list[dict], right_rows: list[dict],
                ids: set[str], dev_rows: list[dict], labels: dict, draws: int) -> dict:
    dev = pilot._indexed(dev_rows)
    left, _ = pilot.predictions(left_rows, set(dev))
    right, _ = pilot.predictions(right_rows, set(dev))
    paired = ids & set(left) & set(right)
    if not paired:
        return {"paired_rows": 0, "rps": None, "decisions": None,
                "note": "no valid paired rows; coverage loss is reported, not imputed"}
    return {"paired_rows": len(paired),
            "rps": _rps_comparison(left_name, right_name, left, right, paired, dev, draws),
            "decisions": _decision_comparison(left_name, right_name, left, right, paired, dev, labels, draws)}


def score_rosters(train: list[dict], dev_rows: list[dict], step5_rows: list[dict],
                  qwen4_rows: list[dict], kev4b_rows: list[dict], labels: list[dict], *,
                  draws: int = BOOTSTRAP_DRAWS) -> dict:
    dev = pilot._indexed(dev_rows)
    expected = set(dev)
    training = defaultdict(list)
    for row in train:
        training[row["node"]].append(pilot.probability(row["y"]))
    base = {node: metrics.base_rate(ys) for node, ys in training.items()}
    mean_rows = [{"proposal_id": pid, "probabilities": base[row["node"]].tolist()} for pid, row in dev.items()]
    label_by_id = pilot._indexed(labels)
    if not expected <= set(label_by_id):
        raise ValueError("fresh-seed labels do not cover the frozen dev roster")
    label_by_id = {pid: label_by_id[pid] for pid in expected}
    coverage = {
        "step5": _coverage(step5_rows, expected, dev),
        "qwen4": _coverage(qwen4_rows, expected, dev),
        "kev-4b": _coverage(kev4b_rows, expected, dev),
        "train_mean": {"valid": len(dev), "invalid_or_missing": {}, "valid_by_task": {
            node: sum(row["node"] == node for row in dev_rows) for node in sorted(base)}},
    }
    step5_valid = set(pilot.predictions(step5_rows, expected)[0])
    qwen4_valid = set(pilot.predictions(qwen4_rows, expected)[0])
    kev4b_valid = set(pilot.predictions(kev4b_rows, expected)[0])
    if len(qwen4_valid) != 124 or id_set_digest(qwen4_valid) != QWEN4_124_IDS_SHA:
        raise ValueError("the frozen Qwen4 comparison must reproduce its original 124 valid IDs")
    if len(kev4b_valid) != 181 or id_set_digest(kev4b_valid) != DEV_IDS_SHA:
        raise ValueError("the frozen Kev-4B comparison must cover the original 181 dev IDs")
    full = {
        "step5_vs_train_mean": _comparison("step5", "train_mean", step5_rows, mean_rows, expected, dev_rows, label_by_id, draws),
        "step5_vs_kev-4b": _comparison("step5", "kev-4b", step5_rows, kev4b_rows, expected, dev_rows, label_by_id, draws),
        "reference_kev-4b_vs_train_mean": _comparison("kev-4b", "train_mean", kev4b_rows, mean_rows,
                                                       kev4b_valid, dev_rows, label_by_id, draws),
    }
    common = {
        "step5_vs_qwen4": _comparison("step5", "qwen4", step5_rows, qwen4_rows, qwen4_valid, dev_rows, label_by_id, draws),
        "step5_vs_kev-4b": _comparison("step5", "kev-4b", step5_rows, kev4b_rows, qwen4_valid, dev_rows, label_by_id, draws),
        "step5_vs_train_mean": _comparison("step5", "train_mean", step5_rows, mean_rows, qwen4_valid, dev_rows, label_by_id, draws),
    }
    return {
        "schema": SCHEMA + "-score/1", "label_status": "development",
        "contrast_sign": "left minus right; negative RPS favours left; positive utility favours left",
        "roster_rows": len(dev), "roster_search_starts": len({row["instance"] for row in dev_rows}),
        "roster_by_task": {node: {"rows": sum(row["node"] == node for row in dev_rows),
                                  "search_starts": len({row["instance"] for row in dev_rows if row["node"] == node})}
                           for node in sorted({row["node"] for row in dev_rows})},
        "coverage": coverage, "full_181": full,
        "qwen4_124": {"roster_rows": 124, "step5_valid": len(step5_valid & qwen4_valid),
                      "step5_missing": len(qwen4_valid - step5_valid),
                      "step5_missing_by_task": {node: sum(dev[pid]["node"] == node for pid in qwen4_valid - step5_valid)
                                                for node in sorted({row["node"] for row in dev_rows})},
                      "comparisons": common},
        "bootstrap_draws": draws, "bootstrap_seed": BOOTSTRAP_SEED,
        "run_price": "0.1 * sigma_node", "keep_observation": "delta_hat, used only after prediction freeze",
        "retained_gain": "fresh-seed delta_label / sigma_node",
        "test_or_evaluation_rows_read": 0,
    }


def _public_estimate(estimate: dict, rows: int, *, suppress: bool = False) -> dict:
    if suppress or rows < MIN_CELL_ROWS:
        return {"rows": rows, "suppressed": True}
    return {"rows": rows, "suppressed": False, "estimate": estimate["estimate"], "ci95": estimate["ci95"]}


def _public_task(task: dict, *, suppress: bool = False) -> dict:
    public = {}
    for node, value in task.items():
        cell = {"rows": value["rows"], "search_starts": value["search_starts"]}
        if suppress or value["rows"] < MIN_CELL_ROWS:
            cell["suppressed"] = True
        else:
            cell |= {"suppressed": False, "estimate": value["estimate"], "ci95": value["ci95"]}
        public[node] = cell
    return public


def _decision_support(decisions: dict) -> int:
    """Rows where exactly one arm actually keeps.

    ``net_utility`` and ``retained_gain`` are structurally zero on all other
    rows, so this xor-actual-keep count is the effective support of the pooled
    decision value.  It is read from the private score, never published as a
    row-level quantity.
    """
    if "xor_keep_rows" in decisions:
        return int(decisions["xor_keep_rows"])
    counts = decisions.get("counts") or {}
    if "both_actual_keeps" in counts:
        return (int(counts.get("left_actual_keeps", 0))
                + int(counts.get("right_actual_keeps", 0))
                - 2 * int(counts["both_actual_keeps"]))
    return sum(bool(row.get("left_run") and row.get("left_keep"))
               != bool(row.get("right_run") and row.get("right_keep"))
               for row in decisions.get("rows_private") or [])


def _right_actual_keep_by_row(decisions: dict) -> dict:
    """Each row's right-arm actual keep (run AND keep), from the private score."""
    rows = decisions.get("rows_private") or []
    return {row["proposal_id"]: bool(row.get("right_run") and row.get("right_keep"))
            for row in rows if "proposal_id" in row}


def _derived_decision_support(left: dict, right: dict) -> int:
    """Rows on which the two comparisons' right-arm actual keeps differ.

    Comparisons in one scope share rows, so a reader can form the additive
    contrast ``c1 - c2`` from the two published pooled values.  Its gain
    coefficient on a row is the difference of the right arms' actual keeps
    (run AND keep); the known ``-0.1 * net_runs`` term does not carry a label
    gain and must not inflate this support.  The contrast is useful only if
    that gain-level support is large enough; otherwise the scope suppresses
    decisions.
    """
    left_rows = _right_actual_keep_by_row(left)
    right_rows = _right_actual_keep_by_row(right)
    shared = set(left_rows) & set(right_rows)
    return sum(left_rows[pid] != right_rows[pid] for pid in shared)


def _net_utility_estimate(estimate) -> float:
    """The net-utility column of a pilot estimate (index 2 of the 3-column vector)."""
    if isinstance(estimate, (list, tuple)):
        return float(estimate[2]) if len(estimate) >= 3 else float(estimate[-1])
    return float(estimate)


def _net_utility_ci(ci95) -> list[float]:
    """The net-utility column of a pilot interval.

    ``pilot._estimate`` stores ``np.quantile(...).T``, a 3 x 2 list holding one
    ``[low, high]`` pair per estimate column, so the net-utility endpoints are
    ``ci95[2][0]`` and ``ci95[2][1]``.  The older 2 x 3 layout (a low vector
    followed by a high vector) is still read for any hand-built record.
    """
    seq = list(ci95)
    if len(seq) == 3 and all(isinstance(bound, (list, tuple)) and len(bound) == 2
                             for bound in seq):
        return [float(seq[2][0]), float(seq[2][1])]
    if (len(seq) == 2 and all(isinstance(bound, (list, tuple)) for bound in seq)):
        return [float(seq[0][2]), float(seq[1][2])]
    return [float(seq[0]), float(seq[1])]


def _hidden_cell_rows(cells: dict) -> int:
    """Rows held by suppressed cells that actually contain data.

    Empty partitions (for example unused decision directions) are always
    suppressed at zero rows and expose nothing, so they do not require a
    complementary suppression.
    """
    return sum(int(cell.get("rows", 0)) for cell in cells.values()
               if cell.get("suppressed") and int(cell.get("rows", 0)) > 0)


def _needs_complement(cells: dict) -> bool:
    """True when a suppressed remainder of 1..4 rows could be differenced out."""
    hidden = _hidden_cell_rows(cells)
    return 0 < hidden < MIN_CELL_ROWS


def _comparison_hidden(comparison: dict) -> bool:
    """True when this comparison must hide its RPS values to block subtraction."""
    if comparison.get("rps") is None:
        return False
    return _needs_complement(_public_task(comparison["rps"]["by_task"]))


def _public_comparison(comparison: dict, *, suppress_rps: bool = False,
                       suppress_decisions: bool = False,
                       derived_min_rows: int | None = None) -> dict:
    if comparison["rps"] is None:
        return {"paired_rows": 0, "paired_search_starts": 0, "tasks_in_estimate": [],
                "single_start_tasks": [], "rps": None, "decisions": None, "note": comparison["note"]}
    rps, dec = comparison["rps"], comparison["decisions"]
    # Complementary suppression for the RPS partition only.  Decisions no
    # longer publish cells, so the task/direction subtraction channel does not
    # exist there (see the minimal decision publication below).
    hide_rps_aggregates = suppress_rps or _needs_complement(_public_task(rps["by_task"]))
    rps_tasks = _public_task(rps["by_task"], suppress=suppress_rps)
    # Option (b): decisions publish only the counts and one pooled net-utility
    # estimate.  Per-task cells, the equal-task value, all direction value
    # fields and the per-case entries stay in the private score.  The pooled
    # estimate is published only when its xor-actual-keep support and every
    # derived additive contrast in the scope reach MIN_CELL_ROWS; otherwise
    # the whole scope suppresses its decision values.
    decisions = {"counts": dec["counts"], "run_table": dec["run_table"],
                 "keep_table_given_both_run": dec["keep_table_given_both_run"],
                 "pooled": {"rows": dec["paired_rows"], "suppressed": True}}
    support = _decision_support(dec)
    hide_decision = (suppress_decisions or support < MIN_CELL_ROWS
                     or (derived_min_rows is not None and derived_min_rows < MIN_CELL_ROWS))
    if not hide_decision:
        decisions["pooled"] = {
            "rows": dec["paired_rows"], "suppressed": False,
            "estimate": _net_utility_estimate(dec["pooled"]["estimate"]),
            "ci95": _net_utility_ci(dec["pooled"]["ci95"]),
        }
        decisions["support"] = {"xor_actual_keep_rows": support,
                                "derived_min_rows": derived_min_rows}
    return {
        "paired_rows": rps["paired_rows"], "paired_search_starts": rps["paired_search_starts"],
        "tasks_in_estimate": rps["tasks_in_estimate"], "single_start_tasks": rps["single_start_tasks"],
        "rps": {"left": rps["left"], "right": rps["right"], "columns": rps["columns"],
                "by_task": rps_tasks,
                "pooled": _public_estimate(rps["pooled"], rps["paired_rows"], suppress=hide_rps_aggregates),
                "equal_task": _public_estimate(rps["equal_task"], rps["paired_rows"],
                                               suppress=hide_rps_aggregates)},
        "decisions": decisions,
    }


def _public_comparisons(comparisons: dict, scope: str) -> dict:
    """Build one scope's public comparisons under the minimal-publication rule.

    RPS keeps the earlier per-scope complementary suppression.  Decisions
    publish only the comparisons listed in ``DECISION_PUBLICATION_ALLOWLIST``
    for this scope; every other comparison publishes counts only.  The pooled
    net-utility values of the allowlisted comparisons are published only when
    both xor-actual-keep supports and the derived gain-level contrast
    ``c1 - c2`` (the difference of the two right arms' actual keeps) each have
    at least ``MIN_CELL_ROWS`` rows.  The allowlisted comparisons share their
    paired row set, so those three directions are the only ones in which a
    nonzero per-row gain pattern can cancel; ``c1 + c2`` is implied because it
    is the union of the other supports.
    """
    hide_rps = any(_comparison_hidden(comparison) for comparison in comparisons.values())
    allowed = tuple(DECISION_PUBLICATION_ALLOWLIST.get(scope, ()))
    blocks = {name: comparison["decisions"] for name, comparison in comparisons.items()
              if comparison.get("decisions")}
    publish = bool(allowed) and all(name in blocks for name in allowed)
    derived_min = None
    if publish:
        pair = [blocks[name] for name in allowed]
        supports = [_decision_support(block) for block in pair]
        contrasts = []
        if len(pair) == 2:
            contrasts = [_derived_decision_support(pair[0], pair[1])]
            derived_min = min(contrasts)
        publish = (bool(contrasts)
                   and all(support >= MIN_CELL_ROWS for support in supports)
                   and all(support >= MIN_CELL_ROWS for support in contrasts))
    return {name: _public_comparison(
                comparison, suppress_rps=hide_rps,
                suppress_decisions=(not publish or name not in allowed),
                derived_min_rows=derived_min)
            for name, comparison in comparisons.items()}


def _block_fully_suppressed(block: dict, metric: str = "rps") -> bool:
    if metric != "rps":
        raise ValueError("only the RPS partition has cell-level suppression")
    cells = list(block["by_task"].values())
    aggregates = [block["pooled"], block["equal_task"]]
    values = [cell for cell in cells if int(cell.get("rows", 0)) > 0]
    return (all(cell.get("suppressed") for cell in values)
            and all(value.get("suppressed") for value in aggregates))


def _block_fully_published(block: dict, metric: str = "rps") -> bool:
    if metric != "rps":
        raise ValueError("only the RPS partition has cell-level suppression")
    cells = list(block["by_task"].values())
    aggregates = [block["pooled"], block["equal_task"]]
    values = [cell for cell in cells if int(cell.get("rows", 0)) > 0]
    return (all(not cell.get("suppressed") for cell in values)
            and all(not value.get("suppressed") for value in aggregates))


def _decision_published(block: dict) -> bool:
    pooled = block.get("pooled") or {}
    return "support" in block and pooled.get("suppressed") is False


def _decision_suppressed(block: dict) -> bool:
    allowed = {"counts", "run_table", "keep_table_given_both_run", "pooled"}
    return set(block) <= allowed and (block.get("pooled") or {}).get("suppressed") is True


def _assert_publication_guard(public: dict) -> None:
    """Refuse a public summary outside the pre-declared minimal allowlist.

    RPS keeps the per-scope complementary-suppression invariant.  Decisions
    publish only counts plus one pooled net-utility estimate, only for the
    comparisons listed in ``DECISION_PUBLICATION_ALLOWLIST``, and only when
    both xor-actual-keep supports and the ``c1 - c2`` gain-level
    (right-arm actual-keep) support reach ``MIN_CELL_ROWS``.  Every other
    comparison is fully suppressed; a scope either publishes exactly its
    allowlist or nothing.
    """
    scopes = (("full_181", public.get("full_181") or {}),
              ("qwen4_124", (public.get("qwen4_124") or {}).get("comparisons") or {}))
    for scope, comparisons in scopes:
        rps_states = []
        decision_states = []
        for name, comparison in comparisons.items():
            if int(comparison.get("paired_rows", 0)) <= 0:
                continue
            rps = comparison.get("rps")
            if rps is not None:
                if _block_fully_suppressed(rps, "rps"):
                    rps_states.append((name, "suppressed"))
                elif _block_fully_published(rps, "rps"):
                    rps_states.append((name, "published"))
                else:
                    raise ValueError(
                        f"publication guard: {scope}/rps/{name} is partially published")
            decisions = comparison.get("decisions")
            if not decisions:
                continue
            if _decision_published(decisions):
                if set(decisions) - {"counts", "run_table", "keep_table_given_both_run",
                                     "pooled", "support"}:
                    raise ValueError(
                        f"publication guard: {scope}/decisions/{name} publishes fields "
                        f"outside the minimal allowlist")
                pooled = decisions["pooled"]
                if set(pooled) != {"rows", "suppressed", "estimate", "ci95"}:
                    raise ValueError(
                        f"publication guard: {scope}/decisions/{name} pooled block is malformed")
                support = decisions.get("support") or {}
                if int(support.get("xor_actual_keep_rows", 0)) < MIN_CELL_ROWS:
                    raise ValueError(
                        f"publication guard: {scope}/decisions/{name} support below "
                        f"{MIN_CELL_ROWS} rows")
                if (support.get("derived_min_rows") is not None
                        and int(support["derived_min_rows"]) < MIN_CELL_ROWS):
                    raise ValueError(
                        f"publication guard: {scope}/decisions/{name} derived contrast "
                        f"support below {MIN_CELL_ROWS} rows")
                if not (math.isfinite(float(pooled["estimate"]))
                        and all(math.isfinite(float(bound)) for bound in pooled["ci95"])):
                    raise ValueError(
                        f"publication guard: {scope}/decisions/{name} non-finite value")
                decision_states.append((name, "published"))
            elif _decision_suppressed(decisions):
                decision_states.append((name, "suppressed"))
            else:
                raise ValueError(
                    f"publication guard: {scope}/decisions/{name} is partially published")
        if len({state for _, state in rps_states}) > 1:
            raise ValueError(
                f"publication guard: {scope}/rps mixes suppressed and published "
                f"comparisons: {rps_states}")
        published = {name for name, state in decision_states if state == "published"}
        allowed = set(DECISION_PUBLICATION_ALLOWLIST.get(scope, ()))
        if published and published != allowed:
            raise ValueError(
                f"publication guard: {scope}/decisions publishes {sorted(published)} "
                f"but the allowlist is {sorted(allowed)}")


def public_summary(private: dict, freeze: dict) -> dict:
    public = {
        "schema": SCHEMA + "-public-score/1", "label_status": "development",
        "roster_sha256": private["roster_sha256"], "predictions_sha256": private["predictions_sha256"],
        "failures_sha256": freeze["failures_sha256"], "freeze_sha256": private["freeze_sha256"],
        "input_hashes": {"manifest": ROSTER_SHA, "train_inputs": TRAIN_INPUT_SHA, "dev_inputs": DEV_INPUT_SHA,
                         "dev_ids": DEV_IDS_SHA, "qwen4_124_ids": QWEN4_124_IDS_SHA,
                         "prompt_serialization": freeze["prompt_serialization_sha256"]},
        "model": {"requested_model": freeze["requested_model"], "served_model": freeze["served_model"],
                  "settings": {key: freeze["config"][key] for key in
                               ("reasoning_effort", "max_tokens", "temperature", "top_p", "timeout_seconds",
                                "max_transport_attempts")}},
        "cost": {key: freeze[key] for key in ("api_requests", "total_api_requests", "transport_retries",
                                              "smoke_requests", "smoke_failed_receipts", "smoke_transport_retries",
                                              "tokens", "dev_tokens", "smoke_tokens", "usage_complete",
                                              "cost", "cost_is_estimate", "currency", "budget", "row_failure_rate")}
                | {"rates_per_million": {key: freeze["config"][key] for key in
                                         ("input_price_per_million", "cached_input_price_per_million",
                                          "output_price_per_million")}},
        "coverage": private["coverage"], "roster_rows": private["roster_rows"],
        "roster_search_starts": private["roster_search_starts"], "roster_by_task": private["roster_by_task"],
        "full_181": _public_comparisons(private["full_181"], "full_181"),
        "qwen4_124": {key: value for key, value in private["qwen4_124"].items() if key != "comparisons"}
                     | {"comparisons": _public_comparisons(private["qwen4_124"]["comparisons"], "qwen4_124")},
        "reference_check": private.get("reference_check"),
        "bootstrap_draws": private["bootstrap_draws"], "bootstrap_seed": private["bootstrap_seed"],
        "run_price": private["run_price"], "keep_observation": private["keep_observation"],
        "retained_gain": private["retained_gain"], "test_or_evaluation_rows_read": 0,
        "dev_starts_also_present_in_kev_phase1_count": private["dev_starts_also_present_in_kev_phase1_count"],
        "exclusions": private["exclusions"], "code": private["code"],
        "privacy": "aggregate only; no proposal IDs, search-start IDs, prompts, predictions or label vectors",
    }
    _assert_publication_guard(public)
    return public


def score(args) -> None:
    run_dir = args.run_dir
    freeze_raw = pilot.captured_bytes(run_dir / "FREEZE.json")
    if sha256_bytes(freeze_raw) != args.freeze_sha256:
        raise ValueError("FREEZE.json differs from the independently accepted digest")
    freeze = json.loads(freeze_raw)
    if freeze.get("schema") != SCHEMA + "-freeze/1" or freeze.get("targets_read") is not False:
        raise ValueError("a valid pre-label freeze receipt is required")
    if freeze.get("code") != code_hashes():
        raise ValueError("scorer code differs from the frozen producer code")
    pilot.captured_bytes(run_dir / "RUN.json", freeze["run_sha256"])
    prediction_raw = pilot.captured_bytes(run_dir / "predictions.jsonl", freeze["predictions_sha256"])
    pilot.captured_bytes(run_dir / "failures.jsonl", freeze["failures_sha256"])
    pilot.captured_bytes(run_dir / "attempts.jsonl", freeze["attempts_sha256"])
    step5_rows = rows_from_bytes(prediction_raw)
    qwen4_rows = rows_from_bytes(pilot.captured_bytes(args.qwen4, QWEN4_DEV_SHA))
    kev4b_rows = rows_from_bytes(pilot.captured_bytes(args.kev4b, KEV4B_DEV_SHA))
    manifest, train, dev, summary = load_roster(args.roster)
    if summary["prompt_serialization_sha256"] != freeze["prompt_serialization_sha256"]:
        raise ValueError("prompt bytes changed after freeze")
    expected = {row["proposal_id"] for row in dev}
    step5_valid = set(pilot.predictions(step5_rows, expected)[0])
    qwen4_valid = set(pilot.predictions(qwen4_rows, expected)[0])
    kev4b_valid = set(pilot.predictions(kev4b_rows, expected)[0])
    if len(qwen4_valid) != 124 or id_set_digest(qwen4_valid) != QWEN4_124_IDS_SHA:
        raise ValueError("Qwen4 predictions do not reproduce the frozen 124-ID subset")
    if len(kev4b_valid) != 181 or id_set_digest(kev4b_valid) != DEV_IDS_SHA:
        raise ValueError("Kev-4B predictions do not cover the frozen 181-ID roster")
    # All prediction bytes and ID contracts are accepted before this first
    # target/label read.  The parsed rows above are the exact accepted bytes.
    train_targets = pilot.read_rows(args.roster / "train.targets.jsonl", manifest["files"]["train.targets.jsonl"])
    dev_targets = pilot.read_rows(args.roster / "dev.targets.jsonl", manifest["files"]["dev.targets.jsonl"])
    root = pilot._safe_path(args.release_root)
    part = root / "sweep2" / "traindev"
    pilot._safe_path(part / "RECEIPT.json")
    labels_path = part / "label_block.traindev.jsonl"
    if labels_path.resolve() != labels_path:
        raise ValueError("unexpected label partition alias")
    labels, _ = arms_freeze.load_traindev(root, "sweep2", pilot.SWEEP2_RECEIPT)
    result = score_rosters(train_targets, dev_targets, step5_rows, qwen4_rows, kev4b_rows, labels)
    reference = result["full_181"]["reference_kev-4b_vs_train_mean"]
    reference_pooled = ((reference.get("rps") or {}).get("pooled") or {}).get("estimate")
    if isinstance(reference_pooled, (list, tuple)):
        reference_pooled = reference_pooled[-1]
    reference_ok = (reference_pooled is not None
                    and abs(float(reference_pooled) - KEV_REFERENCE_POOLED_RPS) <= 1e-6)
    result["reference_check"] = {
        "contrast": reference["rps"]["left"] + " minus " + reference["rps"]["right"],
        "expected_pooled_rps": KEV_REFERENCE_POOLED_RPS,
        "observed_pooled_rps": reference_pooled,
        "abs_diff": (abs(float(reference_pooled) - KEV_REFERENCE_POOLED_RPS)
                     if reference_pooled is not None else None),
        "ok": reference_ok,
    }
    result |= {
        "roster_sha256": ROSTER_SHA, "predictions_sha256": freeze["predictions_sha256"],
        "freeze_sha256": args.freeze_sha256,
        "qwen4_predictions_sha256": QWEN4_DEV_SHA, "kev4b_predictions_sha256": KEV4B_DEV_SHA,
        "dev_ids_sha256": DEV_IDS_SHA, "qwen4_124_ids_sha256": QWEN4_124_IDS_SHA,
        "release_sha256": pilot.SWEEP2_RECEIPT,
        "dev_starts_also_present_in_kev_phase1_count": len(manifest["dev_starts_also_present_in_kev_phase1"]),
        "exclusions": manifest["exclusions"], "code": code_hashes(),
    }
    write_json(args.out, result)
    write_json(args.public_out, public_summary(result, freeze))
    denominators = {scope: {name: (value["rps"]["paired_rows"] if value["rps"] is not None else 0)
                            for name, value in comparisons.items()}
                    for scope, comparisons in (("full_181", result["full_181"]),
                                               ("qwen4_124", result["qwen4_124"]["comparisons"]))}
    print(json.dumps({"scored": True, "private_sha256": file_sha256(args.out),
                      "public_sha256": file_sha256(args.public_out),
                      "qwen4_roster_rows": result["qwen4_124"]["roster_rows"],
                      "step5_valid": len(step5_valid), "pair_denominators": denominators,
                      "reference_check": result["reference_check"]}, sort_keys=True))


def estimate(args) -> None:
    config = load_config(args.config)
    _, _, dev, summary = load_roster(args.roster)
    bounds = [prompt_token_upper_bound(prompt_messages(row["prompt"])) for row in dev]
    smoke_bound = prompt_token_upper_bound(prompt_messages(synthetic_prompt()))
    smoke_attempts = config["max_transport_attempts"]
    requests = smoke_attempts + len(dev) * config["max_transport_attempts"]
    prompt_tokens = smoke_bound * smoke_attempts + sum(bounds) * config["max_transport_attempts"]
    completion_tokens = requests * config["max_tokens"]
    cost = request_cost(config, {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens,
                                  "cached_input_tokens": 0})
    result = summary | {
        "config_sha256": config_digest(config), "currency": config["currency"],
        "worst_case": {"requests": requests, "smoke_requests": smoke_attempts, "dev_rows": len(dev),
                       "transport_attempts_per_row": config["max_transport_attempts"],
                       "prompt_token_upper_bound": prompt_tokens, "completion_token_upper_bound": completion_tokens,
                       "cost": cost, "recommended_cap_with_20pct_headroom": math.ceil(cost * 1.2 * 100) / 100},
        "pricing_basis": "author-supplied rates; cache hits conservatively treated as misses",
        "paid_requests_sent": 0,
    }
    write_json(args.out, result)
    print(json.dumps(result["worst_case"], indent=1, sort_keys=True))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    audit = commands.add_parser("audit", help="verify inputs without reading targets")
    audit.add_argument("--roster", type=Path, required=True)
    audit.add_argument("--out", type=Path, required=True)
    audit.set_defaults(func=lambda args: write_json(args.out, load_roster(args.roster)[3]))
    est = commands.add_parser("estimate", help="offline worst-case cost estimate")
    est.add_argument("--roster", type=Path, required=True)
    est.add_argument("--config", type=Path, required=True)
    est.add_argument("--out", type=Path, required=True)
    est.set_defaults(func=estimate)
    smoke_parser = commands.add_parser("smoke", help="one synthetic label-free paid request")
    smoke_parser.add_argument("--config", type=Path, required=True)
    smoke_parser.add_argument("--out", type=Path, required=True)
    smoke_parser.add_argument("--prior-smoke", type=Path, action="append", default=[])
    smoke_parser.add_argument("--allow-paid", action="store_true", required=True)
    smoke_parser.set_defaults(func=smoke)
    infer_parser = commands.add_parser("infer", help="resumable dev-only prediction collection")
    infer_parser.add_argument("--roster", type=Path, required=True)
    infer_parser.add_argument("--config", type=Path, required=True)
    infer_parser.add_argument("--prompt-sha256", required=True)
    infer_parser.add_argument("--smoke", type=Path, action="append", required=True)
    infer_parser.add_argument("--run-dir", type=Path, required=True)
    infer_parser.add_argument("--allow-paid", action="store_true", required=True)
    infer_parser.set_defaults(func=infer)
    freeze_parser = commands.add_parser("freeze", help="seal predictions and failures before labels")
    freeze_parser.add_argument("--roster", type=Path, required=True)
    freeze_parser.add_argument("--run-dir", type=Path, required=True)
    freeze_parser.set_defaults(func=freeze)
    score_parser = commands.add_parser("score", help="score only a frozen run")
    for name in ("roster", "run-dir", "release-root", "qwen4", "kev4b", "out", "public-out"):
        score_parser.add_argument(f"--{name}", type=Path, required=True)
    score_parser.add_argument("--freeze-sha256", required=True)
    score_parser.set_defaults(func=score)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
