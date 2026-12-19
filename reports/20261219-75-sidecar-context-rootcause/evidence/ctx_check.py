#!/usr/bin/env python3
"""-75 addendum 21 steps 1-2: production sidecar state distribution over cleared T0 rows."""
import hashlib, json, os, re, statistics, sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("/tmp/pbc-75-check-WePzKD/rootcause-ctx-20261219")
code = ROOT / "code"
if str(code) not in sys.path:
    sys.path.insert(0, str(code))

from r1.c3.features import NodeContext, ReplayProposal, ReplayView
from r1.c3.train.serialize import pool_tokenizers, serialize_view

INP = ROOT / "inputs"
def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

# 1. Load all pinned pool tokenizers from the local HF cache (no network) and verify Qwen3.5-4B tokenizer files.
toks = pool_tokenizers(local_files_only=True)
result = json.loads((INP / "result_r2.json").read_text())
expected = result["hashes"]
qwen = toks["qwen3.5-4b-base"]
qwen_dir = Path(qwen.name_or_path)
qwen_files = ["config.json", "merges.txt", "tokenizer.json", "tokenizer_config.json", "vocab.json",
              "preprocessor_config.json", "video_preprocessor_config.json"]
qwen_check = {}
for fn in qwen_files:
    p = qwen_dir / fn
    got = sha256(p) if p.exists() else None
    qwen_check[fn] = {"present": p.exists(), "sha256": got, "expected": expected.get(fn),
                      "match": got == expected.get(fn)}

prompts_path = INP / "prompts.jsonl"
prompts_sha = sha256(prompts_path)
assert prompts_sha == "70872a7702a36dc13b5612abd7a8580414f01c43bb8e19179942ca70a2ed510a", prompts_sha
rows = [json.loads(l) for l in prompts_path.read_text().splitlines() if l.strip()]
constants = json.loads((INP / "d3_constants.json").read_text())
sigma = {n: constants["nodes"][n]["sigma_node"] for n in ["digits_mlp", "openml_breast_w", "openml_ionosphere", "tabular_mlp"]}

ledgers = {}
ledger_hashes = {}
for p in sorted((INP / "ledgers").glob("*.jsonl")):
    ledgers[p.stem] = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    ledger_hashes[p.name] = sha256(p)

root_meta = {}
start_files = {}
sf_doc = json.loads((INP / "start_files.json").read_text())
for inst, rec in sorted(sf_doc.items()):
    start_files[inst] = rec["start_files"]
    root_meta[inst] = {"source": rec["source"], "files": sorted(rec["start_files"].keys())}

# Production tokenizer normalization from kev.model.user_tokens (same regex).
_SPECIAL_RE = re.compile(r"<\|([A-Za-z0-9_]+)\|>")
def user_tokens(tok, text):
    return tok(_SPECIAL_RE.sub(r"<¦\1¦>", text), add_special_tokens=False).input_ids

out_rows = []
for p in rows:
    inst = os.path.basename(p["ledger_path"]).replace(".jsonl", "")
    lrows = ledgers[inst]
    ledger_sha = ledger_hashes[inst + ".jsonl"]
    assert ledger_sha == p["ledger_sha256"], (inst, ledger_sha, p["ledger_sha256"])
    matches = [i for i, r in enumerate(lrows) if r.get("trial_id") == p["trial_id"]]
    assert len(matches) == 1, (p["trial_id"], matches)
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
        out_rows.append({"trial_id": p["trial_id"], "node": p["node"], "state": None,
                         "reason": "serialize_view_none"})
        continue
    state = prompt.state
    state_tokens = len(user_tokens(qwen, state)) + 1  # kev.model.encode counts <state> token too
    raw_tokens = len(qwen(state, add_special_tokens=False)["input_ids"])
    # Production manager prompt (what fixture put into state) tokenized with the same sidecar tokenizer
    manager_tokens = len(user_tokens(qwen, p["prompt"])) + 1
    per_tok = {name: len(tok(state, add_special_tokens=False)["input_ids"]) for name, tok in toks.items()}
    out_rows.append({
        "trial_id": p["trial_id"], "node": p["node"], "memory_mode": p["memory_mode"],
        "budget_index": int(row["budget_index"]), "instance": inst,
        "prompt_chars": len(p["prompt"]), "state_chars": len(state),
        "state_tokens": state_tokens, "state_tokens_raw": raw_tokens,
        "manager_prompt_tokens": manager_tokens,
        "history_total": prompt.meta.get("history_total"), "history_dropped": prompt.meta.get("history_dropped"),
        "per_tokenizer_state_tokens": per_tok,
        "state_sha256": hashlib.sha256(state.encode()).hexdigest(),
    })

valid = [r for r in out_rows if "state_tokens" in r]
def quantile(vals, q):
    vals = sorted(vals)
    if not vals: return None
    # nearest-rank linear interpolation (numpy default linear) for transparency
    pos = (len(vals) - 1) * q
    lo, hi = int(pos), min(int(pos) + 1, len(vals) - 1)
    frac = pos - lo
    return vals[lo] * (1 - frac) + vals[hi] * frac

counts = [r["state_tokens"] for r in valid]
manager_counts = [r["manager_prompt_tokens"] for r in valid]
summary = {
    "schema": "pbc_4f_sidecar_state_distribution/v1",
    "task": "compute/20261219-75 addendum 21 steps 1-2 (CPU only, no GPU, no §4A/§4F campaign/outcome)",
    "inputs": {
        "prompts_path": "sweep2/s2_c3_inputs/prompts.jsonl", "prompts_sha256": prompts_sha,
        "n_rows": len(rows), "ledger_hashes": ledger_hashes, "root_records": root_meta,
        "d3_constants_sha256": sha256(INP / "d3_constants.json"),
        "sigma_node": sigma,
        "tokenizer_pool": {k: getattr(v, "name_or_path", None) for k, v in toks.items()},
        "qwen_tokenizer_file_check": qwen_check,
        "pin_check_all_match": all(v["match"] for v in qwen_check.values()),
    },
    "production_path": {
        "controller": "r1/c3/d3_sidecar.py:225-231 D3SidecarRuleController._forecast",
        "builder": "r1/c3/train/serialize.py:180-221 serialize_view -> DecisionPrompt(state=state_text(head, kept), proposal=proposal)",
        "state_builder": "r1/c3/train/serialize.py:94-139 node_lines + budget_line + incumbent_lines + state_text; history lines from r1/c3/train/serialize.py:127-134",
        "truncation": "fit_history r1/c3/train/serialize.py:148-165 keeps largest suffix fitting render_text <= MAX_TOKENS - FRAMING_RESERVE = 1024 - 128 = 896 tokens under every tokenizer in POOL",
        "sidecar_limit": "kev.model.encode strict=True: len(user_tokens(tok, state)) + 1 <= max_state=1024 (r1/c3/train/model.py:348)",
        "proposal_only": "proposal is sent separately as prompt.proposal; kev counts state only against max_state",
    },
    "n": len(valid),
    "state_tokens": {
        "min": min(counts), "median": quantile(counts, 0.5), "p95": quantile(counts, 0.95),
        "p99": quantile(counts, 0.99), "max": max(counts),
        "mean": sum(counts) / len(counts),
        "share_above_1024": sum(1 for x in counts if x > 1024) / len(counts),
        "n_above_1024": sum(1 for x in counts if x > 1024),
        "share_above_1023": sum(1 for x in counts if x >= 1024) / len(counts),
        "n_above_1023": sum(1 for x in counts if x >= 1024),
    },
    "manager_prompt_as_state_tokens": {
        "min": min(manager_counts), "median": quantile(manager_counts, 0.5),
        "p95": quantile(manager_counts, 0.95), "p99": quantile(manager_counts, 0.99),
        "max": max(manager_counts),
        "n_above_1024": sum(1 for x in manager_counts if x > 1024),
        "share_above_1024": sum(1 for x in manager_counts if x > 1024) / len(manager_counts),
    },
    "history_dropped_counts": {str(k): sum(1 for r in valid if r.get("history_dropped") == k)
                               for k in sorted({r.get("history_dropped") for r in valid})},
    "rows": out_rows,
}
print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=2, sort_keys=True))
if len(sys.argv) > 2:
    Path(sys.argv[2]).write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
