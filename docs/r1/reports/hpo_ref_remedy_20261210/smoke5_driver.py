#!/usr/bin/env python3
"""Driver override for the recommended five-node HPO-REF audit-path smoke.

The frozen launcher (``r1/c3/d3/hpo_stage.py``, sha256 ``b6babb5d...``) keeps its
engineering smoke at two nodes x two arms x seeds 6301-6302.  This driver imports
that exact launcher and overrides only the smoke selection in memory:

* the five D.3 nodes the first smoke skipped;
* one arm, RS;
* one instance seed, 6301;
* the existing engineering-only audit block 6311-6320.

It changes no committed launcher byte, writes no outcome table, and is
ENGINEERING_ONLY.  Run it with the pinned SMAC3 driver on deepthought.
"""
import json
import sys
from pathlib import Path

from r1.c3 import d3_analysis as D3
from r1.c3.d3 import hpo_stage

NODES = (
    "openml_climate",
    "openml_credit_approval",
    "openml_ionosphere",
    "openml_sonar",
    "tabular_mlp",
)
OUT = Path("/work/dwong/hpo_ref_stage_20261210/smoke5-20261210a")

D3.SMOKE_SEEDS = (6301,)
D3.ARMS_HPO = ("RS",)
hpo_stage.SMOKE_NODES = NODES
hpo_stage.SMOKE_AUDIT_SEEDS = {6301: tuple(range(6311, 6321))}


def main() -> int:
    try:
        receipt = hpo_stage.engineering_smoke(
            repo_root="/work/dwong/hpo_ref_stage_20261210/code-remedy",
            harness="/work/dwong/d3-audit-harness-20261128",
            data_cache_root="/work/dwong/screen_fix_20261127/data_cache_20261127T134927Z",
            worker_python="/ceph/dwong/r1_prepare_20261025/venv/bin/python",
            audit_python="/ceph/dwong/r1_prepare_20261025/venv/bin/python",
            out=OUT,
        )
    except Exception as exc:  # noqa: BLE001 - report the exact STOP
        print(json.dumps({"verdict": "STOP", "out": str(OUT),
                          "error": f"{type(exc).__name__}: {exc}"}, sort_keys=True))
        return 2
    print(json.dumps({"verdict": receipt["status"], "out": str(OUT),
                      "nodes": list(NODES),
                      "projection": receipt["projection"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
