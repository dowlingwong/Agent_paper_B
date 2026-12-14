#!/usr/bin/env python3
"""Offline D.3c launch-03 fixture-identity diagnosis.

Read-only.  Rebuilds the focused-readiness feature digests and the real-sidecar
fixture digests from fixed synthetic fixtures, under one interpreter.  It takes
no lease, loads no model, starts no service and reads no protected partition.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PAPER = Path(sys.argv[1]).resolve()
RECORD_PATH = Path(sys.argv[2]).resolve()
CONSTANTS_PATH = Path(sys.argv[3]).resolve()
NODE = "mlgym_fmnist"
SUITE = "mlgym"
CAMPAIGN = "g5.history:mlgym_fmnist__s79001"
A5_MODEL = "a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e"
INSTANCE_SEED = 79001

sys.path.insert(0, str(PAPER))

from r1.c3 import d3c_features as D  # noqa: E402
from r1.c3.train import serialize as S  # noqa: E402
from r1.tests import test_d3c_c4_features as T  # noqa: E402


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def pack(online):
    if online is None:
        return None
    return {
        "cache_key": online.cache_key,
        "features_bytes_sha256": digest(online.features_bytes),
        "prompt_bytes_sha256": digest(online.prompt_bytes),
        "model_input_bytes_sha256": digest(online.model_input_bytes),
    }


def main() -> int:
    record = json.loads(RECORD_PATH.read_text())
    constants = json.loads(CONSTANTS_PATH.read_text())
    sigma_runtime = float(constants["nodes"][NODE]["sigma_node"])
    pool = S.pool_tokenizers(local_files_only=True)
    full = T.ledger()

    out = {
        "paper_commit": __import__("subprocess").run(
            ["git", "-C", str(PAPER), "rev-parse", "HEAD"], capture_output=True, text=True
        ).stdout.strip(),
        "python": sys.version.split()[0],
        "numpy": __import__("numpy").__version__,
        "transformers": __import__("transformers").__version__,
        "record_step": record.get("step"),
        "record_budget": record.get("budget"),
        "record_prefix_len": len(record["ledger_prefix"]),
        "record_prefix_equals_test_ledger_prefix": record["ledger_prefix"] == full[: int(record["step"])],
        "sigma_runtime": sigma_runtime,
        "sigma_test": T.SIGMA,
        "campaign_test": T.CAMPAIGN,
        "a5_model": A5_MODEL,
        "tokenizers": {
            "pool_names": sorted(pool),
            "test_names": sorted(T.TOKS),
        },
        "variant": {},
    }

    # 1. The focused evidence exactly as the focused extractor built it.
    for step in (20, 21, 79, 80):
        prefix = full[:step]
        state, raw = f"ONLINE{step}", f"ONLINE{step}r"
        out["variant"][f"focused_T_step{step}"] = pack(
            T.online(prefix, step, state=state, raw=raw)
        )

    # 2. The real-sidecar fixture exactly as _fixed_online_fixture() builds it.
    out["variant"]["record_runtime_params"] = pack(
        D.build_online_t1_from_record(
            record, instance_seed=INSTANCE_SEED, node=NODE, spec_suite=SUITE,
            sigma_node=sigma_runtime, model_digest=A5_MODEL, tokenizers=pool,
        )
    )

    # 3. The same record through the ledger-prefix path with runtime parameters.
    for step, state, raw in ((21, "ONLINE21", "ONLINE21r"), (20, "ONLINE20", "ONLINE20r")):
        out["variant"][f"test_ledger_step{step}_runtime_params"] = pack(
            D.build_online_t1(
                full[:step], campaign_id=CAMPAIGN, node=NODE, spec_suite=SUITE,
                metric_direction="maximize", sigma_node=sigma_runtime, step=step,
                proposal_diff=T.DIFF,
                provenance={"code_state_sha256": state, "code_state_raw_sha256": raw},
                model_digest=A5_MODEL, diff_status="applied", tokenizers=pool,
            )
        )

    # 4. Parameter-isolation matrix on the record fixture (step 21).
    for label, sigma, toks, model in (
        ("record_test_sigma_pool_model", T.SIGMA, pool, A5_MODEL),
        ("record_runtime_sigma_TOKS_model", sigma_runtime, T.TOKS, A5_MODEL),
        ("record_runtime_sigma_pool_testmodel", sigma_runtime, pool, T.MODEL_DIGEST),
        ("record_test_all", T.SIGMA, T.TOKS, T.MODEL_DIGEST),
    ):
        out["variant"][label] = pack(
            D.build_online_t1_from_record(
                record, instance_seed=INSTANCE_SEED, node=NODE, spec_suite=SUITE,
                sigma_node=sigma, model_digest=model, tokenizers=toks,
            )
        )

    print(json.dumps(out, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
