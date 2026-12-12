# D.3c S2 final-fix evidence

- `final.diff`: final `33e4625f6..9fa56be7` implementation diff.
- `fixture-static.log`, `fixture-launch.log`: the two required pinned-harness fixture lanes.
- `base-full.log`, `tip-full.log`: matched serial full-suite lanes with `COPYFILE_DISABLE=1` and `AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b` (`9bb416805175149eb87b71f28d77530572aa4bce`).
- `base-failure-ids.txt`, `tip-failure-ids.txt`, `suite-summary.json`: exact FAILED/ERROR ID comparison.
- `independent-review-r7.md`: preserved seventh independent recheck of prior candidate `35d5951a0`.
- Earlier invalid base attempts (missing `AR_HARNESS_ROOT`; missing macOS `COPYFILE_DISABLE=1`) are retained in Local `.scratch/d3c-s2-invalid-evidence/`, not pushed and not used as evidence.
