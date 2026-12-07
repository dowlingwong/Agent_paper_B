#!/usr/bin/env python3
"""Synthetic v2-diff endpoint smoke for one Exp 3 proposer arm."""
import argparse, hashlib, json, sys, time
from pathlib import Path


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--harness", required=True)
    ap.add_argument("--incumbent", required=True)
    ap.add_argument("--arm", required=True, choices=("qwen4_35b_a3b", "gemma4_31b"))
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    sys.path.insert(0, str(Path(args.harness) / "src"))
    from autoresearch.trackg.manager_v2_diff import V2DiffManager, openai_compatible_chat, PROMPT_VERSION
    from autoresearch.trackg.node_template import load_trackg_node_spec

    spec = json.loads(Path(args.spec).read_bytes())
    node = load_trackg_node_spec(Path(args.harness) / "configs/trackg/nodes/mlab_cifar10.yaml")
    settings = spec["settings"]
    manager = V2DiffManager(
        chat=openai_compatible_chat(args.base_url),
        model=args.arm,
        seed=20261206,
        max_tokens=settings["max_tokens"],
        temperature=settings["temperature"],
        include_history=settings["include_history"],
        extra_payload={"cache_prompt": False},
    )
    history = [{"step": 0, "summary": "synthetic endpoint smoke (no campaign)", "decision": "keep", "metric": 0.5}]
    started = time.monotonic()
    record = {
        "schema": "qwen4-cifar10-synthetic-smoke/1",
        "arm": args.arm,
        "base_url": args.base_url,
        "prompt_version": PROMPT_VERSION,
        "spec_sha256": sha_bytes(Path(args.spec).read_bytes()),
        "settings": settings,
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    try:
        proposal, call = manager.propose(node, Path(args.incumbent), history, step=0)
        record.update({
            "prompt_sha256": call.get("prompt_sha256"),
            "request": call.get("request"),
            "usage": call.get("usage"),
            "raw_reply_sha256": call.get("raw_reply_sha256"),
            "raw_reply": call.get("raw_reply"),
            "parse_error": call.get("parse_error"),
            "diff_present": bool(proposal and proposal.diff),
            "diff_sha256": sha_bytes(proposal.diff.encode()) if proposal and proposal.diff else None,
            "pass": bool(proposal is not None and proposal.diff),
        })
    except Exception as exc:
        record.update({"pass": False, "error": f"{type(exc).__name__}: {exc}"})
    record["wall_seconds"] = round(time.monotonic() - started, 3)
    Path(args.out).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: record.get(k) for k in ("arm", "pass", "parse_error", "usage", "wall_seconds",
                                                 "diff_sha256", "error")}, indent=2))
    return 0 if record["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
