# local/20261210-01 — A4 authority/execution-root fix (DONE, accepted)

for: coordinator; compute after coordinator publication

**Task ID.** `local/20261210-01`, P0 A4 runner repo-root blocker from Compute 221.

**Base.** Published `origin/main` `8ca9f302cff69940f9906e5aaa5addea28f0a00b`.

**Deliverable branch.** `local-20261211-a4-authority-root` at
`265d16162c1e1738d5677dcf0b1894fb7d18cb64`, pushed.

**Review branch.** `review-20261211-a4-authority-root` at `78eae4587593e15da0a684195f30ef2769e69d52`, pushed;
**FINAL VERDICT: ACCEPTED** for exact candidate `265d16162c1e1738d5677dcf0b1894fb7d18cb64`.

## Result (five lines)

- Separates authority reads (`--repo-root`: signed note, PLAN, amendment, confirmed record and release guard) from the executing checkout (`Path(__file__)` repository, HEAD equal to the signed `code_commit`).
- Verifies review ancestry and the review-only rule without `head` at the authority root; `build-inputs` keeps its execution-root HEAD check.
- Adds a synthetic two-checkout end-to-end regression that publishes the note after the execution commit and runs `load_authorized_inputs` → `predict` → `replay` → `score`.
- Focused `r1/tests/test_c3_a4_run.py`: **94 passed, 1 skipped in 40.53 s**. `py_compile` and `git diff --check`: **PASS**.
- No host job, GPU lease, server, credential, real label, test/evaluation value or signed file was touched. `release.py`, `a4_freeze.py` and `a4_contract.py` are unchanged.

## Tests

Matched full `r1/tests`, serial, fresh `TMPDIR` per lane,
`PYTHONDONTWRITEBYTECODE=1`, no cacheprovider, one-thread BLAS/OpenMP,
`AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b` at
`9bb416805175149eb87b71f28d77530572aa4bce`, LightGBM absent:

- Base `8ca9f302c`: **145 failed, 5355 passed, 184 skipped, 2 warnings, 27 errors in 723.73 s**.
- Tip `265d16162`: **145 failed, 5356 passed, 184 skipped, 2 warnings, 27 errors in 738.09 s**.
- Exact FAILED/ERROR IDs: **172 base / 172 tip**;
  **0 new, 0 missing**.
- Job `bash-c289b8f64fd34941` completed. Logs, ID lists and summary are retained
  beside this report under `reports/20261211-a4-authority-root-*`.

## Independent review

Fresh tier-E reviewer `a4-root-reviewer` did not write or edit the candidate.
Review file: `docs/r1/reviews/A4_AUTHORITY_ROOT_INDEPENDENT_REVIEW_20261211.md`;
review-file SHA-256 `4945491c2ca52d741756bef7d5e18350c13e974b365131c4b91879075f20a655`. The reviewer independently reran the focused file once: **94 passed, 1 skipped in 42.82 s**. The review branch is a review-only
descendant of the exact candidate and carries one structured accepted binding to
`265d16162c1e1738d5677dcf0b1894fb7d18cb64`.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Base commit | `8ca9f302cff69940f9906e5aaa5addea28f0a00b` |
| Candidate tip | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` |
| Candidate tree | `84a7f64dcfb4f53fe8d6c395d8a565c91e93aa68` |
| Candidate patch versus base | `5e66a593f96c138650e2b3ecd58ab7da6746f2f2b2f3158096440d3c5693b490` |
| `r1/c3/a4_run.py` | `8e9345fe252f9a2ee0cf3ac919eccc89776cce38abb7b91021029ac4855f4332` |
| `r1/tests/test_c3_a4_run.py` | `9c4f36800afeef8405d8974a0d7c4769416eb7e78e70ece93132339e5f756d2d` |
| `r1/c3/a4_freeze.py` (unchanged) | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| `r1/c3/a4_contract.py` (unchanged) | `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287` |
| `r1/c3/release.py` (base = tip) | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Review tip | `78eae4587593e15da0a684195f30ef2769e69d52` |
| Review file | `4945491c2ca52d741756bef7d5e18350c13e974b365131c4b91879075f20a655` |
| Base full-suite log | `dea614c6d6f27685433f89a806ac88ff82bde95c1de759e402f0609069edaf2b` |
| Tip full-suite log | `aa6aafed55477035c4f4fc5632a858ceac37088cffe088d520e13071f4baeb3e` |
| Base failure IDs | `c90202bddebef2db20bed55eb5aefdeee0efa28b6d5524177d52a137e6c4a6ef` |
| Tip failure IDs | `c90202bddebef2db20bed55eb5aefdeee0efa28b6d5524177d52a137e6c4a6ef` |
| Suite summary | `3a0c6f6d60081034ecb1313eb8aa4121b0ec0eb8d2073e9701bb940c2ee011e1` |

## Exact Compute handoff — values-free rebuild attempt `l`

**for: compute**

Do **not** rerun attempts `a4-build-inputs-20261211c`–`k`. Wait until the
coordinator has published candidate `265d16162c1e1738d5677dcf0b1894fb7d18cb64`
and review `78eae4587593e15da0a684195f30ef2769e69d52` on `main`. Attempt `l` is a fresh CPU-only rebuild;
it reads the bound feature tables and receipted train/dev blocks, takes no GPU,
and performs no prediction. The root below must not already exist.

```bash
ssh -o BatchMode=yes experiment_zhixu
set -uo pipefail
root=/data1/zli538/a4_build_inputs_20261211l
code_commit=265d16162c1e1738d5677dcf0b1894fb7d18cb64
review_commit=78eae4587593e15da0a684195f30ef2769e69d52
a4_run_expect=8e9345fe252f9a2ee0cf3ac919eccc89776cce38abb7b91021029ac4855f4332
a4_freeze_expect=c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8
amendment_expect=139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9
mkdir "$root" || exit 3
exec > "$root/build-inputs-20261211l.log" 2>&1
echo "utc_start=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "host=$(hostname) user=$(id -un)"
git clone --no-hardlinks /data1/zli538/a4_preflight_20261211h/code "$root/code" \
  > "$root/clone.log" 2>&1 || exit 4
cd "$root/code" || exit 3
git remote set-url origin https://github.com/dowlingwong/Agent_paper_B.git
git fetch -q origin +refs/heads/main:refs/remotes/origin/main >> "$root/fetch.log" 2>&1 || exit 4
git checkout --detach "$code_commit" || exit 5
[ "$(git rev-parse HEAD)" = "$code_commit" ] || exit 2
[ -z "$(git status --porcelain)" ] || exit 2
git merge-base --is-ancestor "$code_commit" "$review_commit" || exit 2
git merge-base --is-ancestor "$code_commit" refs/remotes/origin/main || exit 2
git merge-base --is-ancestor "$review_commit" refs/remotes/origin/main || exit 2
git diff --name-only "$code_commit" "$review_commit"
[ "$(sha256sum r1/c3/a4_run.py | awk '{print $1}')" = "$a4_run_expect" ] || exit 2
[ "$(sha256sum r1/c3/a4_freeze.py | awk '{print $1}')" = "$a4_freeze_expect" ] || exit 2
[ "$(sha256sum docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md | awk '{print $1}')" = "$amendment_expect" ] || exit 2
cp /data1/zli538/a4_preflight_20261211i/runtime.json "$root/runtime.json"
PYTHONPATH="$root/code" PYTHONDONTWRITEBYTECODE=1 \
  /data1/zli538/paperb_p4_20261127/venv/bin/python -m r1.c3.a4_run build-inputs \
  --repo-root "$root/code" \
  --artifact-root "$root/inputs-20261211l" \
  --sweep2-table /data1/zli538/paperb_p4_phase2_20261206/inputs/tables/sweep2/proposals.jsonl \
  --g5-table /data1/zli538/paperb_p4_phase2_20261206/inputs/tables/g5/proposals.jsonl \
  --sweep1-repeat-keys /data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b/a3_tables/sweep1/proposals.jsonl \
  --receipt sweep2=/data1/zli538/paperb_p4_phase2_20261206/inputs/release/sweep2/traindev/RECEIPT.json \
  --receipt g5=/data1/zli538/paperb_p4_phase2_20261206/inputs/release/g5/traindev/RECEIPT.json \
  --release-root /data1/zli538/paperb_p4_phase2_20261206/inputs/release \
  --runtime "$root/runtime.json" \
  --code-commit "$code_commit" \
  --code-review-commit "$review_commit" \
  --roster-sha256 9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010 \
  > "$root/build-inputs-20261211l.json" 2> "$root/build-inputs-20261211l.err"
rc=$?
echo "rc=$rc"
if [ -f "$root/inputs-20261211l/inputs_manifest.json" ]; then
  sha256sum "$root/inputs-20261211l/inputs_manifest.json"
  /data1/zli538/paperb_p4_20261127/venv/bin/python - \
    "$root/inputs-20261211l/inputs_manifest.json" <<'PY'
import json, sys
m = json.load(open(sys.argv[1]))
print("code_commit=" + m["code_commit"])
print("code_review_commit=" + m["code_review_commit"])
print("inputs_manifest_sha256=" + __import__("hashlib").sha256(open(sys.argv[1], "rb").read()).hexdigest())
print("n_predictions=" + str(m["n_predictions"]))
print("proposal_ids_sha256=" + m["proposal_ids_sha256"])
print("dropped_forbidden_fields=" + json.dumps(m["dropped_forbidden_fields"], sort_keys=True))
PY
fi
echo "DONE rc=$rc" | tee "$root/DONE"
exit "$rc"
```

Report the new manifest SHA-256, `code_commit`, `code_review_commit`, 6,658 roster
digest and dropped-field counts. The writer must refresh the note's
`code_commit`, `code_review_commit` and `inputs_manifest_sha256`; the measurement
receipt `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85`,
34,816 MiB floor, template/argv pins and all other note fields stay unchanged.

After the signed note and matching PLAN row are published, run `predict`,
fresh-process `replay` and `score` from the execution checkout but pass a
**separate published-main authority checkout** as `--repo-root`. Run
`a4_freeze.check_record` from that authority checkout, not from the execution
checkout. The run root `/data1/zli538/a4-predict-20261211a` was absent at the
Compute 221 cutoff; re-check it and all recorded job IDs before creating anything.

## Jobs and recorded IDs

- Local matched-suite job `bash-c289b8f64fd34941`: completed; see Tests.
- Independent reviewer `a4-root-reviewer`: `completed; FINAL VERDICT: ACCEPTED @ 265d16162c1e1738d5677dcf0b1894fb7d18cb64`.
- No Local host job, SSH session, GPU lease or remote submission exists.
- Compute 221 records no live Paper B job. Preserve completed A4 attempts
  `a4-preflight-20261211i` and `a4-build-inputs-20261211k`; do not rerun them.

## What happens next

1. **Coordinator:** review/merge the candidate and its review-only descendant; publication to `main` remains with the coordinator.
2. **Compute:** run the exact values-free attempt-`l` rebuild above, then return the new manifest pins.
3. **Coordinator/Writer:** refresh the three note pins and repeat the pre-signature check; the author signs only after the new execution/review/manifest triple is verified.
4. **Compute after signature:** run the R2-M2 train/dev dry-run and then attempt 1 under the signed note, using the two-root convention above.
5. **Local:** fetch the queue again and continue the next ready D.3c unit; the seed-namespace candidate still needs its matched-suite finalization, and the pre-declaration pins remain dependent on the remaining prerequisites.
6. **D.3c design decision for the coordinator/author:** accepted harness C2 counts the baseline inside `W = 20` (report `20261211-d3c-c2-budget-caps.md`, line 16), while the D.3c draft proposes one shared baseline per root outside the campaign budgets. C7 and the final pre-declaration must not silently choose between these. The next Local report will state whether C7 can be delivered policy-parametrically or must remain pending.

**Decided alone:** used the runner module's repository as the default execution root, preserved the build-inputs check explicitly, kept all signed/release pins unchanged, and used isolated task/report worktrees so the assigned dirty worktree remained untouched.
