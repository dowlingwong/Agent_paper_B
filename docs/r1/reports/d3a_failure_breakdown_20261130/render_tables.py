#!/usr/bin/env python3
"""Render the D.3a a02 breakdown tables from analysis.json + basis.json."""

import json
import sys

THRESHOLD = 0.1853


def main():
    analysis_path = sys.argv[1] if len(sys.argv) > 1 else "captures/analysis.json"
    basis_path = sys.argv[2] if len(sys.argv) > 2 else "basis.json"
    with open(analysis_path, encoding="utf-8") as fh:
        a = json.load(fh)
    with open(basis_path, encoding="utf-8") as fh:
        b = json.load(fh)

    print("### Per finalized chunk")
    print()
    print("| chunk | arm | node | charged runs | invalid_config | runtime_error | failures | rate % |")
    print("|---:|---|---|---:|---:|---:|---:|---:|")
    for c in a["by_chunk"]:
        if not c["finalized"]:
            continue
        print(
            "| %d | %s | %s | %d | %d | %d | %d | %.2f |"
            % (
                c["chunk"], c["arm"], c["node"], c["charged_runs"],
                c["invalid_config"], c["runtime_error"],
                c["charged_failures"], c["failure_rate"],
            )
        )
    print(
        "| **total** | | | **%d** | **%d** | **%d** | **%d** | **%.4f** |"
        % (
            a["total_charged_runs"], a["total_invalid_config"],
            a["total_runtime_error"], a["total_charged_failures"],
            a["pooled_failure_rate"],
        )
    )
    print()

    print("### Per node against the rev 7 basis")
    print()
    print("| node | chunks finalized | charged runs | invalid_config | runtime_error | failures | observed rate % | basis failures/trials | basis rate % |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    basis_map = {r["node"]: r for r in b["per_node"]}
    for node, obs in a["by_node"].items():
        br = basis_map[node]
        print(
            "| %s | %s | %d | %d | %d | %d | %.2f | %d/%d | %.2f |"
            % (
                node, ",".join(str(x) for x in obs["chunks"]),
                obs["charged_runs"], obs["invalid_config"],
                obs["runtime_error"], obs["charged_failures"],
                obs["failure_rate"], br["failures"], br["trials"],
                100.0 * br["failures"] / br["trials"],
            )
        )
    print(
        "| **pooled** | | **%d** | **%d** | **%d** | **%d** | **%.4f** | **341/2520** | **13.53** |"
        % (
            a["total_charged_runs"], a["total_invalid_config"],
            a["total_runtime_error"], a["total_charged_failures"],
            a["pooled_failure_rate"],
        )
    )
    print()
    print(
        "Nodes not yet started: `openml_credit_approval`, `openml_ionosphere`, "
        "`openml_sonar`, `tabular_mlp` (the four pending chunks on `openml_climate` "
        "are `A2`, `EGATE`, `FIXR3` and `LADDER`)."
    )
    print()

    print("### Per arm")
    print()
    print("| arm | chunks finalized | charged runs | invalid_config | runtime_error | failures | rate % |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for arm, obs in a["by_arm"].items():
        print(
            "| %s | %s | %d | %d | %d | %d | %.2f |"
            % (
                arm, ",".join(str(x) for x in obs["chunks"]),
                obs["charged_runs"], obs["invalid_config"],
                obs["runtime_error"], obs["charged_failures"],
                obs["failure_rate"],
            )
        )
    print()

    print("### Projection to 49/49")
    print()
    print("| projection | remaining chunks | remaining charged runs | projected remaining failures | total charged runs | projected total failures | projected rate % | crosses 18.53 % |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    for key, p in a["projections"].items():
        print(
            "| %s | %d | %d | %.2f | %d | %.2f | **%.3f** | %s |"
            % (
                key, p["remaining_chunks"], p["remaining_charged_runs"],
                p["remaining_projected_failures"], p["total_charged_runs"],
                p["total_projected_failures"], p["projected_rate"],
                "YES" if p["crosses_18_53"] else "no",
            )
        )
    print()
    p1 = a["projections"]["P1_node_observed_then_basis"]
    allow = THRESHOLD * p1["total_charged_runs"] - a["total_charged_failures"]
    print(
        "Break-even: the %d remaining charged runs would need **%.2f %%** "
        "charged failures (%.1f failures) for the pooled rate to exceed 18.53 %%."
        % (
            p1["remaining_charged_runs"],
            100.0 * allow / p1["remaining_charged_runs"],
            allow,
        )
    )
    print()

    rts = []
    for c in a["by_chunk"]:
        for ident in c.get("failure_ids", []):
            if ident.endswith(":runtime_error"):
                rts.append("%s (chunk %d)" % (ident, c["chunk"]))
    print("### runtime_error records (%d)" % len(rts))
    print()
    for ident in rts:
        print("- `%s`" % ident)
    print()
    print(
        "All ten are the pre-admitted truncated-mapping YAML `ParserError` "
        "(R1-SWEEP2-RTE-DIAG); the analysis applies the §10/P7 reclassification "
        "but keeps the production label in this table. They are counted as "
        "charged failures, as rev 7 §10 requires."
    )


if __name__ == "__main__":
    main()
