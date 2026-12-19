#!/usr/bin/env python3
"""compute/20261219-75 addendum 22 r3: fail-closed CPU preflight for the frozen fixture.

Rebuilds every sampled state/proposal from the cleared inputs with the production
serialize_view builder, tokenizes every state with the pinned sidecar tokenizer
using user_tokens(...) + 1, checks digests/required fields, and fails closed on any
mismatch or any state > 1024 tokens. CPU only; no GPU.
"""
from __future__ import annotations
import hashlib, json, os, random, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(".")
FIXTURE = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT / "replay_fixture.json"
OUT = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else ROOT / "preflight.json"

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
REQUIRED_STEP_KEYS = {
    "index", "trial_id", "node", "instance", "instance_seed", "trial_step", "seed",
    "prompt", "prompt_chars", "prompt_sha256", "sidecar_state", "sidecar_state_chars",
    "sidecar_state_sha256", "sidecar_state_tokens", "sidecar_history_total",
    "sidecar_history_dropped", "sidecar_proposal", "sidecar_proposal_sha256",
    "sigma_node", "a1_vector", "ladder_c", "ladder_eta", "delta_hat_over_sigma", "delta_hat",
}
_SPECIAL_RE = re.compile(r"<\|([A-Za-z0-9_]+)\|>")
def user_tokens(tok, text):
    return tok(_SPECIAL_RE.sub(r"<¦\1¦>", text), add_special_tokens=False).input_ids
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
def sha256(path: Path) -> str:
    return sha256_bytes(Path(path).read_bytes())

def main():
    checks = []
    def fail(msg):
        checks.append({"check": msg, "ok": False})
        raise SystemExit("PREFLIGHT FAIL: " + msg)
    fixture_sha = sha256(FIXTURE)
    fixture = json.loads(FIXTURE.read_text())
    if fixture.get("schema") != "pbc_4f_a100_qualification_fixture/v2":
        fail("fixture schema")
    steps = fixture.get("steps") or []
    if len(steps) != 8:
        fail("fixture must have 8 steps")
    if [s.get("index") for s in steps] != list(range(8)):
        fail("step indices")
    sel = [s.get("trial_id") for s in steps]
    if sel != EXPECTED_ROWS:
        fail(f"selected trial ids differ: {sel}")
    if fixture.get("delta_hat_over_sigma_grid") != RATIOS:
        fail("delta_hat_over_sigma_grid")
    if fixture.get("source_prompts", {}).get("sha256") != PROMPTS_SHA:
        fail("source_prompts sha256 field")
    if fixture.get("source_constants", {}).get("d3_constants", {}).get("sha256") != CONSTANTS_SHA:
        fail("d3_constants sha256 field")
    if fixture.get("source_constants", {}).get("a1_a2_constants", {}).get("sha256") != A1_A2_SHA:
        fail("a1_a2_constants sha256 field")
    for i, s in enumerate(steps):
        missing = REQUIRED_STEP_KEYS - set(s)
        if missing:
            fail(f"missing fixture fields step {i}: {sorted(missing)}")
        if s["delta_hat_over_sigma"] != RATIOS[i]:
            fail(f"ratio grid step {i}")
        if abs(s["delta_hat"] - float(s["sigma_node"]) * float(s["delta_hat_over_sigma"])) > 1e-18:
            fail(f"delta_hat formula step {i}")
        if abs(s["ladder_eta"] - float(s["ladder_c"]) * float(s["sigma_node"])) > 1e-18:
            fail(f"ladder_eta formula step {i}")

    toks = pool_tokenizers(local_files_only=True)
    if set(toks) != {"qwen3.5-0.8b-base", "qwen3.5-4b-base", "laya-typed-decisions",
                     "startlux-0.8b-instant", "startlux-2b-instant", "startlux-4b-instant"}:
        fail("tokenizer pool")
    qwen = toks["qwen3.5-4b-base"]
    # Verify pinned tokenizer files (the 5 in the HF cache; the other 2 optional files from tokenizer_extra).
    result = json.loads((INP / "result_r2.json").read_text())
    expected = result["hashes"]
    tok_check = {}
    qdir = Path(qwen.name_or_path)
    extra_dir = INP / "tokenizer_extra" / "qwen3.5-4b-base"
    for fn in ("config.json", "merges.txt", "tokenizer.json", "tokenizer_config.json", "vocab.json"):
        p = qdir / fn
        got = sha256(p) if p.exists() else None
        tok_check[fn] = {"present": p.exists(), "sha256": got, "expected": expected.get(fn), "match": got == expected.get(fn)}
        if not tok_check[fn]["match"]:
            fail(f"tokenizer file mismatch {fn}")
    for fn in ("preprocessor_config.json", "video_preprocessor_config.json"):
        p = extra_dir / fn
        got = sha256(p) if p.exists() else None
        tok_check[fn] = {"present": p.exists(), "sha256": got, "expected": expected.get(fn), "match": got == expected.get(fn)}
        if not tok_check[fn]["match"]:
            fail(f"tokenizer extra file mismatch {fn}")

    prompts_path = INP / "prompts.jsonl"
    if sha256(prompts_path) != PROMPTS_SHA:
        fail("prompts.jsonl digest")
    constants_path = INP / "d3_constants.json"
    if sha256(constants_path) != CONSTANTS_SHA:
        fail("d3_constants.json digest")
    constants = json.loads(constants_path.read_text())
    rows = [json.loads(l) for l in prompts_path.read_text().splitlines() if l.strip()]
    by_node = {}
    for r in rows:
        by_node.setdefault(r["node"], []).append(r)
    rng = random.Random(SEED)
    selected = []
    for node in NODE_ORDER:
        ordered = sorted(by_node[node], key=lambda r: (r["trial_id"], r["ledger_sha256"]))
        selected.extend(rng.sample(ordered, 2))
    if [r["trial_id"] for r in selected] != sel:
        fail("reproduced selection")
    ledgers = {}
    ledger_hashes = {}
    for p in sorted((INP / "ledgers").glob("*.jsonl")):
        ledgers[p.stem] = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
        ledger_hashes[p.name] = sha256(p)
    root_doc = json.loads((INP / "start_files.json").read_text())
    start_files = {inst: rec["start_files"] for inst, rec in root_doc.items()}
    sigma = {n: constants["nodes"][n]["sigma_node"] for n in NODE_ORDER}

    token_summary = []
    for i, (s, p) in enumerate(zip(steps, selected)):
        if p["trial_id"] != s["trial_id"] or p["node"] != s["node"]:
            fail(f"row identity step {i}")
        if s["prompt"] != p["prompt"] or sha256_bytes(s["prompt"].encode()) != s["prompt_sha256"] or len(s["prompt"]) != s["prompt_chars"]:
            fail(f"manager prompt step {i}")
        inst = Path(p["ledger_path"]).stem
        lrows = ledgers[inst]
        ledger_sha = ledger_hashes[inst + ".jsonl"]
        if ledger_sha != p["ledger_sha256"] or s["instance"] != inst:
            fail(f"ledger digest/instance step {i}")
        matches = [j for j, r in enumerate(lrows) if r.get("trial_id") == s["trial_id"]]
        if len(matches) != 1:
            fail(f"ledger trial lookup step {i}")
        j = matches[0]
        row = lrows[j]
        edit = ((row.get("extra") or {}).get("manager") or {}).get("structured_edit")
        ctx = NodeContext(node=s["node"], start_files=start_files[inst], sigma_node=sigma[s["node"]],
                          runs_total=20, memory_mode=p["memory_mode"])
        view = ReplayView(budget_index=int(row["budget_index"]), ledger_prefix=tuple(lrows[:j]),
                          current_best=row.get("current_best_before"),
                          proposal=ReplayProposal(extra={"structured_edit": edit}))
        prompt = serialize_view(view, ctx, tokenizers=toks)
        if prompt is None:
            fail(f"production builder None step {i}")
        if prompt.state != s["sidecar_state"] or sha256_bytes(prompt.state.encode()) != s["sidecar_state_sha256"]:
            fail(f"production state differs step {i}")
        if prompt.proposal != s["sidecar_proposal"] or sha256_bytes(prompt.proposal.encode()) != s["sidecar_proposal_sha256"]:
            fail(f"production proposal differs step {i}")
        tok_count = len(user_tokens(qwen, prompt.state)) + 1
        if tok_count > 1024:
            fail(f"state >1024 tokens step {i}: {tok_count}")
        if tok_count != s["sidecar_state_tokens"]:
            fail(f"token count differs step {i}: {tok_count} != {s['sidecar_state_tokens']}")
        if prompt.meta.get("history_dropped") != s["sidecar_history_dropped"] or prompt.meta.get("history_total") != s["sidecar_history_total"]:
            fail(f"history metadata differs step {i}")
        trial_step = int(s["trial_id"].rsplit("-trial-", 1)[1])
        instance_seed = int(s["trial_id"].split("__s", 1)[1].split("-trial-", 1)[0])
        if s["trial_step"] != trial_step or s["instance_seed"] != instance_seed:
            fail(f"trial/instance seed step {i}")
        if s["seed"] != int(hashlib.sha256(f"{instance_seed}:{trial_step}".encode()).hexdigest()[:8], 16):
            fail(f"seed law step {i}")
        if s["a1_vector"] != [float(x) for x in constants["nodes"][s["node"]]["A1"]]:
            fail(f"a1_vector step {i}")
        if s["ladder_c"] != float(constants["nodes"][s["node"]]["LADDER"]["c"]) or s["sigma_node"] != sigma[s["node"]]:
            fail(f"ladder/sigma step {i}")
        token_summary.append({"step": i, "trial_id": s["trial_id"], "state_tokens": tok_count,
                              "history_dropped": prompt.meta.get("history_dropped")})

    checks.append({"check": "all_preflight_checks", "ok": True})
    out = {
        "schema": "pbc_4f_a100_qualification_preflight/v1",
        "status": "PASS",
        "fixture_sha256": fixture_sha,
        "prompts_sha256": PROMPTS_SHA,
        "d3_constants_sha256": CONSTANTS_SHA,
        "a1_a2_constants_sha256": A1_A2_SHA,
        "qwen_tokenizer_file_check": tok_check,
        "ledger_hashes": ledger_hashes,
        "start_files_sha256": sha256(INP / "start_files.json"),
        "selected_trial_ids": sel,
        "token_check": {"rule": "len(user_tokens(qwen, state)) + 1 <= 1024",
                        "max": max(x["state_tokens"] for x in token_summary),
                        "all_le_1024": all(x["state_tokens"] <= 1024 for x in token_summary),
                        "per_step": token_summary},
        "model_side_check": {
            "rule": "production serialize_view state/proposal exactly matches frozen fixture; prompt sha, seed law, ladder/sigma/a1 constants match",
            "all_match": True,
        },
        "checks": checks,
    }
    OUT.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
