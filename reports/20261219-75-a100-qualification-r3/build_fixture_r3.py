#!/usr/bin/env python3
"""compute/20261219-75 addendum 22 r3: build the frozen cleared qualification fixture.

Builds production serialize_view states/proposals for the pre-declared seeded
stratified sample of 8 cleared T0 rows (seed 20261219, 2 per node) and checks
every fixture state tokenizes to <=1024 tokens with the pinned sidecar tokenizer.
CPU only; no GPU, no §4A/§4F campaign outcomes.
"""
from __future__ import annotations
import hashlib, json, os, random, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(".")
OUT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT / "replay_fixture.json"
SUMMARY = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else ROOT / "fixture_preflight.json"

code = ROOT / "code"
if str(code) not in sys.path:
    sys.path.insert(0, str(code))

from r1.c3.features import NodeContext, ReplayProposal, ReplayView
from r1.c3.train.serialize import pool_tokenizers, serialize_view

INP = ROOT / "inputs"
SEED = 20261219
NODE_ORDER = ["digits_mlp", "openml_breast_w", "openml_ionosphere", "tabular_mlp"]
RATIOS = [0.0, 0.5, -0.5, 1.0, -1.0, 0.25, -0.25, 0.75]
EXPECTED_ROWS = [
    "digits_mlp__s114-trial-002", "digits_mlp__s104-trial-007",
    "openml_breast_w__s105-trial-011", "openml_breast_w__s105-trial-013",
    "openml_ionosphere__s103-trial-010", "openml_ionosphere__s103-trial-013",
    "tabular_mlp__s102-trial-007", "tabular_mlp__s102-trial-010",
]
PROMPTS_SHA = "70872a7702a36dc13b5612abd7a8580414f01c43bb8e19179942ca70a2ed510a"
CONSTANTS_SHA = "4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93"
A1_A2_SHA = "6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c"
PROMPTS_COMMIT = "d4f06c705067cbaa4ac9065ef2af6444ad79fc75"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256(path: Path) -> str:
    return sha256_bytes(Path(path).read_bytes())


_SPECIAL_RE = re.compile(r"<\|([A-Za-z0-9_]+)\|>")


def user_tokens(tok, text):
    # Same normalization as kev.model.user_tokens; add_special_tokens=False.
    return tok(_SPECIAL_RE.sub(r"<¦\1¦>", text), add_special_tokens=False).input_ids


def main():
    toks = pool_tokenizers(local_files_only=True)
    if set(toks) != {"qwen3.5-0.8b-base", "qwen3.5-4b-base", "laya-typed-decisions",
                     "startlux-0.8b-instant", "startlux-2b-instant", "startlux-4b-instant"}:
        raise SystemExit("unexpected tokenizer pool: " + repr(sorted(toks)))
    qwen = toks["qwen3.5-4b-base"]

    prompts_path = INP / "prompts.jsonl"
    prompts_sha = sha256(prompts_path)
    if prompts_sha != PROMPTS_SHA:
        raise SystemExit(f"prompts sha256 differs: {prompts_sha}")
    constants_path = INP / "d3_constants.json"
    constants_sha = sha256(constants_path)
    if constants_sha != CONSTANTS_SHA:
        raise SystemExit(f"d3_constants sha256 differs: {constants_sha}")
    constants = json.loads(constants_path.read_text())
    rows = [json.loads(l) for l in prompts_path.read_text().splitlines() if l.strip()]
    if len(rows) != 50:
        raise SystemExit(f"expected 50 prompts rows, got {len(rows)}")

    by_node = {}
    for r in rows:
        by_node.setdefault(r["node"], []).append(r)
    if sorted(by_node) != NODE_ORDER:
        raise SystemExit("unexpected node set: " + repr(sorted(by_node)))
    rng = random.Random(SEED)
    selected = []
    for node in NODE_ORDER:
        ordered = sorted(by_node[node], key=lambda r: (r["trial_id"], r["ledger_sha256"]))
        selected.extend(rng.sample(ordered, 2))
    sel_ids = [r["trial_id"] for r in selected]
    if sel_ids != EXPECTED_ROWS:
        raise SystemExit(f"selection differs from accepted list: {sel_ids}")

    ledgers = {}
    ledger_hashes = {}
    for p in sorted((INP / "ledgers").glob("*.jsonl")):
        ledgers[p.stem] = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
        ledger_hashes[p.name] = sha256(p)
    root_doc = json.loads((INP / "start_files.json").read_text())
    start_files = {inst: rec["start_files"] for inst, rec in root_doc.items()}
    sigma = {n: constants["nodes"][n]["sigma_node"] for n in NODE_ORDER}

    steps = []
    for idx, p in enumerate(selected):
        inst = Path(p["ledger_path"]).stem
        lrows = ledgers[inst]
        ledger_sha = ledger_hashes[inst + ".jsonl"]
        if ledger_sha != p["ledger_sha256"]:
            raise SystemExit(f"ledger sha256 mismatch for {inst}: {ledger_sha} != {p['ledger_sha256']}")
        matches = [i for i, r in enumerate(lrows) if r.get("trial_id") == p["trial_id"]]
        if len(matches) != 1:
            raise SystemExit(f"trial {p['trial_id']} matches {len(matches)} ledger rows")
        i = matches[0]
        row = lrows[i]
        edit = ((row.get("extra") or {}).get("manager") or {}).get("structured_edit")
        ctx = NodeContext(node=p["node"], start_files=start_files[inst], sigma_node=sigma[p["node"]],
                          runs_total=20, memory_mode=p["memory_mode"])
        view = ReplayView(budget_index=int(row["budget_index"]), ledger_prefix=tuple(lrows[:i]),
                          current_best=row.get("current_best_before"),
                          proposal=ReplayProposal(extra={"structured_edit": edit}))
        prompt = serialize_view(view, ctx, tokenizers=toks)
        if prompt is None:
            raise SystemExit(f"serialize_view returned None for {p['trial_id']}")
        state = prompt.state
        state_tokens = len(user_tokens(qwen, state)) + 1  # kev.model.encode counts <state>
        if state_tokens > 1024:
            raise SystemExit(f"fixture state overflow for {p['trial_id']}: {state_tokens} > 1024")
        per_tok = {name: len(tok(state, add_special_tokens=False)["input_ids"]) for name, tok in toks.items()}
        trial_step = int(p["trial_id"].rsplit("-trial-", 1)[1])
        instance_seed = int(p["trial_id"].split("__s", 1)[1].split("-trial-", 1)[0])
        node = p["node"]
        ratio = RATIOS[idx]
        sig = float(sigma[node])
        raw_seed = hashlib.sha256(f"{instance_seed}:{trial_step}".encode()).hexdigest()
        seed = int(raw_seed[:8], 16)
        a1 = [float(x) for x in constants["nodes"][node]["A1"]]
        ladder_c = float(constants["nodes"][node]["LADDER"]["c"])
        steps.append({
            "index": idx,
            "trial_id": p["trial_id"],
            "node": node,
            "instance": inst,
            "instance_seed": instance_seed,
            "trial_step": trial_step,
            "seed": seed,
            "seed_law": "int(sha256(f'{instance_seed}:{trial_step}').hexdigest()[:8], 16)",
            "prompt": p["prompt"],
            "prompt_chars": len(p["prompt"]),
            "prompt_sha256": sha256_bytes(p["prompt"].encode()),
            "sidecar_state": state,
            "sidecar_state_chars": len(state),
            "sidecar_state_sha256": sha256_bytes(state.encode()),
            "sidecar_state_tokens": state_tokens,
            "sidecar_state_tokens_per_tokenizer": per_tok,
            "sidecar_history_total": prompt.meta.get("history_total"),
            "sidecar_history_dropped": prompt.meta.get("history_dropped"),
            "sidecar_proposal": prompt.proposal,
            "sidecar_proposal_sha256": sha256_bytes(prompt.proposal.encode()),
            "sigma_node": sig,
            "a1_vector": a1,
            "ladder_c": ladder_c,
            "ladder_eta": ladder_c * sig,
            "delta_hat_over_sigma": ratio,
            "delta_hat": ratio * sig,
        })

    fixture = {
        "task": "compute/20261219-75 addendum 22 r3 qualification fixture",
        "schema": "pbc_4f_a100_qualification_fixture/v2",
        "source_prompts": {
            "commit": PROMPTS_COMMIT,
            "path": "sweep2/s2_c3_inputs/prompts.jsonl",
            "sha256": prompts_sha,
            "selection": ("pre-declared seed 20261219; stratified 2 per node from 50 cleared T0 rows "
                          "ordered by (node, trial_id, ledger_sha256) using random.Random(20261219).sample "
                          "sequentially across nodes in sorted node order; states/proposals built by the "
                          "production serialize_view path (never the T0 manager prompt as sidecar state)"),
            "seed": SEED,
            "selected_trial_ids": sel_ids,
        },
        "source_constants": {
            "a1_a2_constants": {
                "commit": "d4f06c705067cbaa4ac9065ef2af6444ad79fc75",
                "path": "docs/r1/reports/arms_t1_20261206/a1_a2_constants.json",
                "sha256": A1_A2_SHA,
            },
            "d3_constants": {
                "commit": "d4f06c705067cbaa4ac9065ef2af6444ad79fc75",
                "path": "docs/r1/reports/d3_g2_20261127/d3_constants.json",
                "sha256": constants_sha,
            },
        },
        "release_workload": {
            "completion_tokens_sample": 2724,
            "manager_calls_per_campaign": 20,
            "note": "6 per K/P campaign rounded up from cleared D3c smoke 47 A5 forecasts / 8 campaigns = 5.875; L/X 0 sidecar forecasts",
            "prompt_tokens_sample": 23806,
            "sidecar_forecasts_per_sidecar_arm_campaign": 6,
            "source_d3_smoke_summary": "docs/r1/reports/d3_smoke_20261127/captures/run-d/chunks/A0/campaigns/digits_mlp__s6301/summary.json",
            "source_d3c_smoke_summary": "docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md",
            "wall_seconds_sample": 132.69153078005183,
            "worker_runs_per_campaign": 20,
            "worker_seconds_per_campaign": 32.27698792645242,
        },
        "arm_weights": {"K": 0.25, "L": 0.25, "P": 0.25, "X": 0.25},
        "delta_hat_over_sigma_grid": RATIOS,
        "steps": steps,
    }
    OUT.write_text(json.dumps(fixture, indent=2, sort_keys=True) + "\n")
    OUT_SHA = sha256(OUT)
    counts = [s["sidecar_state_tokens"] for s in steps]
    summary = {
        "schema": "pbc_4f_a100_qualification_fixture_preflight/v1",
        "status": "PASS",
        "seed": SEED,
        "selected_trial_ids": sel_ids,
        "n_rows": len(steps),
        "prompts_sha256": prompts_sha,
        "d3_constants_sha256": constants_sha,
        "ledger_hashes": ledger_hashes,
        "start_files_sha256": sha256(INP / "start_files.json"),
        "fixture_path": str(OUT),
        "fixture_sha256": OUT_SHA,
        "state_tokens": {"min": min(counts), "max": max(counts),
                         "per_row": {s["trial_id"]: s["sidecar_state_tokens"] for s in steps},
                         "all_le_1024": all(c <= 1024 for c in counts)},
        "history_dropped": {s["trial_id"]: s["sidecar_history_dropped"] for s in steps},
        "proposal_values": {s["trial_id"]: s["sidecar_proposal"] for s in steps},
    }
    SUMMARY.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
