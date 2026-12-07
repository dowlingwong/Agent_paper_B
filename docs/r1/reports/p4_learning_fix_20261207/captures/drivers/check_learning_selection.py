#!/usr/bin/env python3
"""Fail-closed check that the full-fold selection covers every learning arm/variant.

Fixed for compute/20261207-04: the learning driver previously required
``full/<variant>/selection.json``, a path ``select`` never writes.  The
selection that both ``gen_learning.py`` and the signed launcher's
``fit --rows`` read is ``full/selection.json``.  This check proves that file is
the full-fold selection and holds all eight arm/variant candidates with one
selected rate and three seed scores each.
"""

import json
import sys

VARIANTS = ("pooled", "sweep2_only")
ARMS = ("kev-0.8b", "kev-4b", "qwen3.5-0.8b-base", "qwen3.5-4b-base")
RATES = (1e-05, 3e-05, 0.0001)


def main(path):
    with open(path, encoding="utf-8") as handle:
        selection = json.load(handle)
    if selection.get("fold") != "full":
        raise SystemExit(f"selection fold is {selection.get('fold')!r}, not 'full'")
    candidates = selection.get("candidates") or {}
    missing = [f"{arm}/{variant}" for arm in ARMS for variant in VARIANTS
               if f"{arm}/{variant}" not in candidates]
    if missing:
        raise SystemExit("selection missing " + ", ".join(missing))
    for arm in ARMS:
        for variant in VARIANTS:
            chosen = candidates[f"{arm}/{variant}"]
            if chosen.get("lr") not in RATES:
                raise SystemExit(f"unexpected selected rate for {arm}/{variant}: {chosen.get('lr')!r}")
            means = chosen.get("mean_seed_scores")
            if not isinstance(means, dict) or len(means) != 3:
                raise SystemExit(f"missing three seed scores for {arm}/{variant}")
    print(json.dumps({"fold": selection["fold"], "candidates": len(candidates),
                      "checked": len(ARMS) * len(VARIANTS),
                      "primary_kev": selection.get("primary_kev")}, indent=1))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: check_learning_selection.py SELECTION.json")
    main(sys.argv[1])
