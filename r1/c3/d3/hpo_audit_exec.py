"""Run one HPO-REF campaign audit under the frozen revision-7 section 7.2 e1 interpreter.

This module is invoked as a subprocess by :mod:`r1.c3.d3.hpo_stage` so the G6 audit
workers run with the e1 audit Python (Python 3.13.15, scikit-learn 1.8.0, NumPy 2.4.4,
pandas 3.0.3, SciPy 1.17.1) while the RS/SMAC3 campaigns keep the separate pinned SMAC
environment.  It starts no campaign and makes no manager call; it only audits one sealed
campaign directory and writes the ``outcome_row.json`` / ``g7_audit.json`` / ``SHA256SUMS``
seal in the audit output directory.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--sigma", type=float, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--data-cache-root", default=None)
    parser.add_argument("--data-cache-sha256", default=None)
    parser.add_argument("--expected-worker", required=True,
                        help="JSON object with worker_python/worker_prefix/worker_versions/package_list_sha256")
    args = parser.parse_args(argv)
    from r1.c3.d3 import audit as g6
    from r1.c3.d3 import hpo_runner

    expected = json.loads(args.expected_worker)
    row = hpo_runner.audit_cpu_campaign(
        args.campaign_dir, args.out, sigma_node=args.sigma, scratch=args.scratch,
        cache=g6.Cache(args.cache), data_cache_root=args.data_cache_root,
        data_cache_sha256=args.data_cache_sha256, expected_audit_worker=expected,
    )
    print(json.dumps(row, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
