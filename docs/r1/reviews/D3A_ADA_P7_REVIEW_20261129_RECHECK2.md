# Second re-check — D.3a Ada P7 record at d17cb4e3

**Verdict: ACCEPTED WITH MINORS.**

**Reviewed tip:** `d17cb4e3` on `origin/compute-d3a-ada-20261129` (parent `b47c84fe`, which was
NOT ACCEPTED in `D3A_ADA_P7_REVIEW_20261129_RECHECK.md`). The commit is docs/captures only; the
P7 result files and the four branch assets are unchanged.

**Previous records:** `D3A_ADA_P7_REVIEW_20261129.md` (at `c40fad6a`) and
`D3A_ADA_P7_REVIEW_20261129_RECHECK.md` (at `38311368`, NOT ACCEPTED at `b47c84fe`). This second
re-check gives the final verdict for `d17cb4e3`.

## The two blockers are resolved

### BLOCKING-1 — `captures/packages.txt` is now the passing query

`captures/packages.txt` (`cc640af884e3c6b38d8054f294309bb60499585f11a09788ab3ef228c8babcb9`) now
reads:

```
langchain-openai 1.7.3
numpy 2.4.4
pandas 3.0.3
scikit-learn 1.8.0
scipy 1.17.1
```

This supports §1's four audited versions and `langchain-openai` 1.7.3, and §2's "Shim tree and four
package versions | PASS (`packages.txt`, `pins.txt`)". The prior failed capture is gone; §3 now
also states that the versions are shown with the shim on `PYTHONPATH`. BLOCKING-1 is resolved.
The file does not print the command/`PYTHONPATH`, but the versions match the explicit shim claim;
that is a presentation nit, not an unsupported claim.

### BLOCKING-2 — `captures/sparse_checkout.txt` is now the P7 checkout

`captures/sparse_checkout.txt` (`c2b10a88cfc806ac77c27c71739f71c2635571854654e64ce1f9c8604cbef694`)
now reads:

```
repo=/data1/zli538/paperb_d3a_20261129/repo/paper
137105071d8c8419cdd03f9ed78406a838d7ac8f
sparse:
docs/r1/authorizations
docs/r1/proposals/d3_design_20261126
docs/r1/reports/d3_g2_20261127
docs/r1/reports/d3a_production_rev6_20261129
r1
results/r1/noise
sweep2
status:
```

This matches §1: the P7 checkout is `/data1/zli538/paperb_d3a_20261129/repo/paper` at
`137105071d8c8419cdd03f9ed78406a838d7ac8f`, with `r1`, `sweep2`, `results/r1/noise` and the pinned
docs (the four `docs/r1/...` directories plus the pins themselves). The prior production-route
checkout is gone. BLOCKING-2 is resolved.

## The new captures are internally consistent

- `captures/scope_affinity_check.txt` (`8aed62cd9b618c495bbcbfc5f799faef30623300ddf109aae669f5452e90da71`)
  shows the parent and child in one systemd scope, `parent_cpus=64-79`, `child_cpus=64-79`,
  `parent_memory_max=21474836480` (20 GiB). This supports the Ada CPU set, the 20 GiB scope and
  "takes no CPU lease" as stated. The record's `captures/scope_affinity_check.txt` citation now
  exists and is Ada-specific (unlike the TASL-2 `16-31` production-rev6 file).
- `captures/active_jobs.txt` (`9d0228045f5e6c9b70161c69487ae4bcbdd80b3767571002a95d7f1076f3eba3`)
  is an `ucrtasl` capture at `2026-11-29T03:16:47Z`: it shows the P7 tmux
  `d3a-p7-ada-20261129-b`, the P.4 job on `--gpu 2`, and card 7
  (`GPU-3719bd35…`) at 5 MiB used / 48,427 MiB free. It supports the P.4-first-call / P7-on-card-7
  route. The capture is post-run and the visible P.4 job directory is `20261129T022312Z` (02:23),
  so it does not by itself prove P.4 was running at the 02:07 P7 start; the card's priority rule is
  the load-bearing reason. This is a minor timing caveat, not a contradiction.
- `p7/result/attempt-1-traceback.log` (`33b7e7ef6e8aaaa1ef8a39c89d64ed13feeb864a99c770d540e57848cc05fc73`)
  contains the real `ImportError: langchain-openai is required for OpenAI-compatible providers`
  traceback from `langchain_client.py`, with `ModuleNotFoundError: No module named
  'langchain_openai'` as its cause. §5's claimed attempt-1 cause is now supported.
- `captures/pins.txt` (`d285e6c05dfb5266cfbf687acf8c966abd46f4a66f10c01183ae5c23239ffbc9`) now has
  the GGUF line `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`, matching the
  manifest's `proposer.model_sha256` and the card's pinned GGUF.
- §1 no longer claims a setup `gpu2.lock`; it says P.4 had first call and P7 moved to card 7,
  citing `active_jobs.txt`. §1's server-argv row now names `--host 127.0.0.1`, `--port 8095` and
  `--no-webui` as part of the reviewed argv, so the "only the binary and model paths moved" wording
  is now consistent. §3 drops the unsupported MB/s and `uv pip install` details; the staging
  narrative now rests on the captured hashes/`ldd`/`venv` versions.
- §6 adds the `attempt-1-traceback.log` hash and the §6 table has 14 rows; all 14 match the
  committed bytes.

## The P7 result is unchanged and still checks out

- Gate: **46/276 = 16.6667 % ≤ 0.1853 → PASS**; 14/14 campaigns complete, 230 successful, 46
  failed, 15 skips, 0 runtime errors, 0 unadmitted, 0 prechecks; all 46 failures `invalid_config`.
- Harness-only sensitivity: 46/200 = 23.00 %, above the limit but still presented as a declared
  sensitivity only, not the stage denominator.
- Peak: **21,697 MiB used / 26,735 MiB free** at `2026-11-29T02:14:10Z` (attempt 2; the mixed
  capture's attempt-1 peak is 21,509 MiB). Span: `02:08:41Z`–`02:40:54Z` = **32 min 13 s**.
- Per-arm table unchanged and matching `worker_gate.json`.
- All **14/14** §6 hashes match, including `cache_prompt.txt` `096cf9d5…`,
  `attempt-1-env-failure.log` `09472fa8…`, `attempt-1-traceback.log` `33b7e7ef…` and
  `run_copy_hashes.txt` `5fef70e9…`. The four script hashes in `run_copy_hashes.txt` still match
  the branch assets (`8d3343af…`, `a154c774…`, `695bf3a3…`, `ffdc616a…`).

## Remaining minors (non-material)

- **MINOR-5, intentionally left.** The executed assets' comments still say "card 2"
  (`run_p7_ada.sh` line 4) and "12.99 %" (`worker_gate.py` line 10). The lead treats these as the
  executed bytes with recorded hashes; I record them as a remaining non-material comment-only
  minor.
- **Data-cache citation.** §1's Data cache row says `captures/active_jobs.txt` lists
  `/data1/zli538/paperb_d3a_20261129/work/data_cache`; `active_jobs.txt` does not contain that path.
  The manifest's `data_cache_root` does. Cite the manifest or add a cache listing. Non-blocking.
- **Host free-space citation.** §1 cites `captures/host_facts.txt` for `/data1` 1.9 TB free, but
  `host_facts.txt` is a 03:17Z capture showing 1.8T available; the earlier `host.txt` (01:45Z)
  shows 1.9T. Time-dependent; cite both or update the figure. Non-blocking.
- **P.4 timing caveat.** `active_jobs.txt` is a 03:16Z capture and the visible P.4 job directory is
  `20261129T022312Z` (02:23), so it does not directly prove P.4 was running at the 02:07 P7 start.
  The card's P.4-first-call rule is the actual reason P7 used card 7; the record could drop the
  "was running" timing implication. Non-blocking.
- **Staging narrative.** The GGUF source repository/revision (`bartowski/...`,
  `619aca7589c72be65dd968de8602ad23d68b5c14`) and the "staged from the reviewed TASL-2 build"
  origin are still narrative rather than captured; the load-bearing hashes are now captured
  (`pins.txt` GGUF, server hash, `ldd`/`patchelf`, package versions). Non-blocking.
- **MINOR-14.** `manifest.json` still has no seed field; the seeds are captured in `run-b.log` and
  the run records only. Traceability only.

None of these changes a reported value, a hash, or the gate decision. No material defect remains.

## Checks run

```
git fetch origin --prune
git log --oneline -3 origin/compute-d3a-ada-20261129
# -> d17cb4e3 D.3a Ada P7: fix packages, checkout and traceback captures (review recheck)
#    b47c84fe ... ; ef1e9881 ...

git diff --stat b47c84fe d17cb4e3
# -> ENVIRONMENT.md + 7 captures, 148 insertions, 19 deletions (docs/captures only)

# new capture hashes
git cat-file blob d17cb4e3:docs/r1/reports/d3a_ada_20261129/captures/packages.txt | shasum -a 256
# -> cc640af884e3c6b38d8054f294309bb60499585f11a09788ab3ef228c8babcb9
git cat-file blob d17cb4e3:docs/r1/reports/d3a_ada_20261129/captures/sparse_checkout.txt | shasum -a 256
# -> c2b10a88cfc806ac77c27c71739f71c2635571854654e64ce1f9c8604cbef694
git cat-file blob d17cb4e3:docs/r1/reports/d3a_ada_20261129/p7/result/attempt-1-traceback.log | shasum -a 256
# -> 33b7e7ef6e8aaaa1ef8a39c89d64ed13feeb864a99c770d540e57848cc05fc73

# all 14 §6 result hashes
for f in $(git ls-tree -r --name-only d17cb4e3 -- docs/r1/reports/d3a_ada_20261129/p7/result); do
  printf '%s  ' "$(git cat-file blob d17cb4e3:$f | shasum -a 256 | cut -d' ' -f1)"; echo "$f"
done
# -> all 14 match §6

# route captures
git cat-file blob d17cb4e3:docs/r1/reports/d3a_ada_20261129/captures/scope_affinity_check.txt
# -> parent_cpus=64-79, child_cpus=64-79, parent_memory_max=21474836480
git cat-file blob d17cb4e3:docs/r1/reports/d3a_ada_20261129/captures/active_jobs.txt
# -> host=ucrtasl, P7 tmux, P4 --gpu 2, card 7 5 MiB / 48427 MiB
git cat-file blob d17cb4e3:docs/r1/reports/d3a_ada_20261129/p7/result/attempt-1-traceback.log
# -> ModuleNotFoundError: No module named 'langchain_openai'
#    ImportError: langchain-openai is required for OpenAI-compatible providers
git cat-file blob d17cb4e3:docs/r1/reports/d3a_ada_20261129/captures/pins.txt
# -> gguf 2959c1b0... /data1/.../google_gemma-4-31B-it-Q4_K_M.gguf
```
