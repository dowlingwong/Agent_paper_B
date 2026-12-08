"""Read-only reproduction of the attempt-b failure: A3 reference features carry NaN,
and the smoke's strict JSON writer refuses NaN. No labels, no private data."""
import json, lightgbm, numpy as np
from pathlib import Path
from r1.c3.d3 import adapter
from r1.c3.d3.d3b_smoke_fixture import Fixture, featurize_view, proposal_row, feature_matrix
from r1.c3.d3.learned import _file, _record

ROOT = Path.cwd()
rec = ROOT / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md"
sha = "4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178"
art = Path("/data1/zli538/paperb_arms_frozen_20261208/artefacts")
fix = Fixture(ROOT / "docs/r1/proposals/d3b_same_job_smoke_20261208/fixture.json")
booster = lightgbm.Booster(model_file=str(_file(art, _record(rec, sha)["A3"]["checkpoint"])))
man = adapter.load_manifest(ROOT / "docs/r1/proposals/d3b_launch_prep_20261208/campaign_manifest.draft.json")
ctx = fix.context(adapter.load_constants(man).noise["digits_mlp"]["sigma_node"])
for name in ("e1", "fresh_e2"):
    view = fix.view(name)
    features = featurize_view(view, ctx)
    rows = [proposal_row(ctx.node, features.features, features.edit)]
    matrix, _ = feature_matrix(rows)
    raw = np.array(booster.predict(matrix), dtype=float, copy=True)
    nan_idx = np.where(np.isnan(matrix[0]))[0].tolist()
    print(f"{name}: matrix_shape={matrix.shape} nan_feature_columns={nan_idx} n_nan={int(np.isnan(matrix).sum())}")
    print(f"{name}: booster_raw_nan={int(np.isnan(raw).sum())} booster_raw_finite={int(np.isfinite(raw).sum())}")
    try:
        json.dumps({"features": matrix[0].tolist()}, indent=1, sort_keys=True, allow_nan=False, default=str)
        print(f"{name}: strict_json=OK")
    except ValueError as exc:
        print(f"{name}: strict_json=ValueError: {exc}")
