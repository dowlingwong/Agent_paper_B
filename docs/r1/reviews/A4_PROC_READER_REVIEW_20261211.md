# Independent tier-E review — A4 direct `/proc` reader

## Target and scope

- Task: `local/20261210-01` — replace the four faulty A4 `tr "\0" "\n" /proc/<pid>/...` calls with direct Python reads, add real-byte regressions, and audit command operands.
- Candidate branch: `origin/local-20261211-a4-proc-read`.
- Exact reviewed candidate: `faaf7cc4da6b86451a91990bc2e87c572451a408`.
- Base: `origin/main` at `673d5ff6317fa18571ceb20ade4dfe83d49727b6`.
- Review branch: `review-20261211-a4-proc-read`.
- Complete candidate delta: two files, `r1/c3/a4_run.py` and `r1/tests/test_c3_a4_run.py` (102 insertions, 29 deletions).

I did not write or edit the candidate code or tests. I inspected the exact diff and all relevant source, ran the focused test file once, and wrote only this review document. I did not open credential, sealed, label, or evaluation data. I did not run or duplicate the matched full suite.

## Findings and disposition

1. **Blocking: none. Major: none. Minor: one non-blocking decoder-robustness issue (M1 below).**
2. **All four faulty sites are replaced — accepted.** The candidate has exactly four direct-reader call sites: `_measurement_identity` reads `cmdline` at line 759 and `environ` at line 763; `preflight` reads `cmdline` at line 1029; `_recheck_isolation` reads `environ` at line 927. The old four `_run_checked(..., ["tr", "\\0", "\\n", "/proc/..."])` expressions are gone. There is no production `tr` subprocess, shell pipeline, stdin redirection, or other subprocess path for either proc field.
3. **Reader behavior is fail-closed and wire-compatible — accepted.** `_read_proc_text` allows only `cmdline`/`environ`, requires a positive non-boolean integer PID, and raises `ProtocolStop` for an invalid request. It reads bytes with `Path.read_bytes`, performs the byte-for-byte NUL-to-newline substitution, and decodes strict UTF-8. `OSError` and `UnicodeError` become `InfrastructureStop`; no missing or undecodable field is treated as empty success. A terminal NUL remains a terminal newline. `preflight` still computes `server_args_sha256` as `_sha(args_text.encode())`, so the hash includes that trailing newline exactly as the intended `tr` wire form did.
4. **Identity and isolation checks are preserved — accepted.** Measurement still compares the complete argv vector to `runtime["flags"]`, checks the `llama-server` basename, and requires exactly one `CUDA_VISIBLE_DEVICES=<leased UUID>` environment line. Preflight retains the same full-argv comparison. Post-load and pre-seal isolation still require exactly one leased-UUID environment line. Executable/model/template digest checks, GPU UUID/name checks, PID isolation, co-tenant accounting, listener PID/loopback checks, and runtime validation are unchanged.
5. **Regression tests exercise production code with real bytes — accepted.** `test_proc_reader_uses_process_generated_nul_fixture_and_rejects_legacy_tr_operand` starts a real Python subprocess that writes NUL-separated `cmdline` and `environ` fixtures from real argv/environment bytes, then calls the production reader. It asserts the exact newline-joined argv plus trailing newline, checks the real environment value, and invokes the legacy command form to assert nonzero exit. `FakeCommands` now raises if any production path attempts `tr`, so the broader runner tests cannot silently retain the old subprocess behavior.
6. **Legacy failure is reproduced for the correct reason — accepted.** The old expression passes the proc pathname as a third operand to `tr`. `tr` accepts two set operands and reads the data from stdin; it does not accept a data-file operand. Independent spot checks with both GNU `tr` (`/opt/homebrew/bin/gtr`) and macOS `/usr/bin/tr` against the same file-operand form exited 1 with an extra-operand error, while the stdin form translated the bytes successfully. The regression is therefore not dependent on a platform-specific interpretation of `\0`.
7. **Existing wrong-argv/wrong-environment refusals still work — accepted.** The former fake-command overrides were replaced by writes to the synthetic proc tree. The wrong-argv case still raises `ProtocolStop` matching `full server argv`; the wrong-environment case still raises `InfrastructureStop` matching `server CUDA_VISIBLE_DEVICES`. The successful preflight test also retains the exact expected `server_args_sha256`, including the final newline.
8. **Missing/invalid reader requests are covered — accepted.** The focused regressions cover a missing proc file, PID 0, and a disallowed field name. Static inspection confirms that invalid UTF-8 is also converted to `InfrastructureStop`; empty argv and absent, duplicated, or nonmatching CUDA environment lines are rejected by the unchanged exact-match consumers. The live Linux test is explicitly skipped when `/proc/self/cmdline` is absent, which is the macOS case here.
9. **Minor M1 — a non-UTF-8 byte anywhere in `environ` causes an infrastructure STOP.** `_read_proc_text` strictly decodes the whole field, so an unrelated non-UTF-8 environment value can stop a run even when the ASCII `CUDA_VISIBLE_DEVICES` line is valid. The coordinator's addendum notes that the old text-mode subprocess path could also fail during decode, so this is not a new fail-open path. Decoding with `errors="surrogateescape"` and comparing only the ASCII CUDA line would be more robust. This is explicitly non-blocking and is retained as the minor accompanying acceptance.
10. **Frozen and signed scope is clean — accepted.** The candidate changes only the runner and its test file. `a4_freeze.py`, `a4_contract.py`, `release.py`, split files, primary/signed records, authorizations, evidence, and test/evaluation label data are unchanged. `release.py` has the same SHA-256 at base and candidate: `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`.

This verdict accepts the exact candidate with minor M1. The coordinator's published recheck and Compute's Linux live-`/proc` evidence clear the conditions stated in the first version of this review. It does not authorize an A4 run, a supplementary freeze, or any test/evaluation release.

## Independent operand audit

I enumerated every `subprocess`, `_default_command`, `_run_checked`, `Popen`, `os.system`, `os.popen`, `shell=`, `/proc`, and `tr` occurrence in `a4_run.py`, and every subprocess/git-helper occurrence in `a4_freeze.py` and `a4_contract.py`. I then inspected each call site and its operand construction.

### `r1/c3/a4_run.py`

There are **15 remaining `_run_checked` call sites**, all supplied as argument lists to `_default_command`, which calls `subprocess.run(list(args), capture_output=True, text=True, check=False)`. No call uses `shell=True`.

| Command | Call sites | Operand assessment |
| --- | --- | --- |
| `ss -ltnp "sport = :<port>"` | 635 | The complete filter is one argv element; the port is derived from the validated loopback endpoint. No shell splitting or file operand. |
| `nvidia-smi --query-gpu=... --format=csv,noheader,nounits` | 768, 865, 932 | Each option is one argv element. No positional data-file assumption. |
| `nvidia-smi --query-compute-apps=... --format=csv,noheader,nounits` | 701, 794, 881, 948 | Each option is one argv element. No positional data-file assumption. |
| `sha256sum /proc/<pid>/exe` | 753, 1021 | One supported file operand; the path is absolute and PID-validated. |
| `sha256sum <model>` / `<model_path>` | 754, 782, 1017 | One supported file operand. Spaces and shell metacharacters cannot become extra arguments because execution is list-form. |
| `sha256sum <template_path>` | 755, 1025 | One supported file operand, passed as one list element. |

No remaining runner command relies on stdin for its data, and no remaining command receives an unsupported extra file operand. The four proc-text reads no longer pass through this command layer at all.

Non-blocking, pre-existing hardening observation: the `sha256sum` calls do not insert `--` before path operands. A path beginning with `-` could therefore be option-parsed. No reviewed fixture or fixed `/proc` operand has that form, and a mismatched digest still fails closed; adding `--` would be defensive hardening, not a condition for this NUL-reader fix.

### `r1/c3/a4_freeze.py`

There is one subprocess helper, `_git`, and **19 `_git` call sites**. The helper executes `["git", "-C", str(root), *args]` with `subprocess.check_output` and no shell. The `-C` root is one argv element, so spaces in a worktree path are safe.

The calls use fixed Git subcommands and operands: `rev-parse --verify HEAD`; `merge-base --is-ancestor` with validated commit IDs/fixed refs; `diff --name-only` with validated commit IDs; `show <commit>:<path>` with fixed or Git-derived review paths; `blame`/`log` with `--` before paths; and `grep -l -F <fixed-header> <ref> -- docs/r1`. No Git invocation receives a proc data file as an unsupported positional operand, and no invocation depends on shell expansion. The two `grep` calls deliberately treat exit status 1 as no matches and fail closed on other errors.

### `r1/c3/a4_contract.py`

This module has no subprocess import or call, no process launcher, no shell execution, and no `/proc` access. It is pure contract validation.

**Audit result:** no other faulty file/stdin operand assumption of the removed `tr` kind was found in the three audited A4 modules.

## Test evidence

### Author-reported focused evidence

The author reported **93 passed, 1 skipped in 39.14s** for the focused suite and a passing `py_compile`. I treat those as author-supplied evidence, not as an independent rerun.

### Independent focused rerun

I ran the focused file once at the exact candidate with a fresh temporary directory and the required one-thread environment:

```text
TMPDIR=<fresh> PYTHONDONTWRITEBYTECODE=1 \
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
/Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider \
  r1/tests/test_c3_a4_run.py
```

Result: **93 passed, 1 skipped in 40.08s**. The single skip is the live Linux `/proc` test, whose static skip condition is false on this macOS host. There were no failures or errors. The worktree remained clean after the run.

### Static checks

- `git diff --check 673d5ff6317fa18571ceb20ade4dfe83d49727b6..faaf7cc4da6b86451a91990bc2e87c572451a408` passed.
- Exact changed-path list: `r1/c3/a4_run.py`, `r1/tests/test_c3_a4_run.py`.
- Candidate production search found no `tr` command; the only `tr` text in `a4_run.py` is the reader docstring describing the former wire form.

### Matched full suite and disclosed G.5 flake — condition cleared

The first valid matched attempt produced base **162 failed / 5336 passed / 183 skipped / 27 errors (189 FAILED/ERROR IDs)** and tip **163 failed / 5337 passed / 184 skipped / 27 errors (190 IDs)**. The sole extra tip ID was `r1/tests/test_t1_g5_job.py::test_job_stops_and_refusals`. That test rejects the literal substring `7006` anywhere in its JSON, and a generated epoch value contained the substring. It then failed alone **2/2 on base and 2/2 on tip**, establishing that the failure is pre-existing and time/value-sensitive rather than caused by the A4 delta. A same-window full base rerun remained at 189 IDs and did not reproduce it.

The coordinator subsequently rechecked and published the fix. Its tier-E addendum `docs/r1/reviews/A4_CODE_CLAUDE_RECHECK_20261210.md` lines 623–689 records `FINAL VERDICT: ACCEPTED WITH MINORS @ faaf7cc4da6b86451a91990bc2e87c572451a408`; the coordinator's STATE line-1140 recheck, as relayed by the lead, records **0 new failures**, with the base carrying the one flaky G.5 failure. The coordinator merge `1353f8fb2d75151983749a45772816a4e09218db` contains both the exact candidate and the first review-only commit, and its `a4_run.py`/test bytes are identical to the candidate. This published recheck clears the matched-suite condition. The lead's redundant local tip rerun was cancelled; no clean local tip full-suite run is claimed here.

### Linux live-`/proc` evidence

Compute report 217 ran the focused suite twice on Linux: **94/94 both times**, including the live `/proc` test that skips on macOS. This independently clears the platform condition left by the coordinator addendum. Together with the coordinator recheck, it resolves both conditions under which the first version of this review was accepted.

## Required hashes

| Item | SHA-256 / commit |
| --- | --- |
| Base commit | `673d5ff6317fa18571ceb20ade4dfe83d49727b6` |
| Exact reviewed candidate | `faaf7cc4da6b86451a91990bc2e87c572451a408` |
| Candidate tree | `51390821a53211404fcff6e8aabff7cda7fc55cf` |
| Coordinator merge containing candidate + first review | `1353f8fb2d75151983749a45772816a4e09218db` |
| Coordinator recheck addendum at `origin/main` | SHA-256 `b7495917942565c64aa6d20be57a8bf0018449e18da94cc3c9947cae7014b0d8` |
| `r1/c3/a4_run.py` at candidate | `1c7542d64bd38c04b20dd36a166375d55fce02cfb0c0c019ac11930e753e49a0` |
| `r1/c3/a4_freeze.py` at candidate | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| `r1/c3/a4_contract.py` at candidate | `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287` |
| `r1/tests/test_c3_a4_run.py` at candidate | `1d48e41bd0d979cc46a76f497908c413a94076a048043a00e3e254e14707acd9` |
| `r1/c3/release.py` at base and candidate | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |

## Structured binding

```json
{
  "schema": "r1_c3_independent_review_binding/v1",
  "verdict": "ACCEPTED WITH MINORS",
  "task": "local/20261210-01",
  "code_commit": "faaf7cc4da6b86451a91990bc2e87c572451a408",
  "base_commit": "673d5ff6317fa18571ceb20ade4dfe83d49727b6",
  "candidate_branch": "origin/local-20261211-a4-proc-read",
  "a4_run_sha256": "1c7542d64bd38c04b20dd36a166375d55fce02cfb0c0c019ac11930e753e49a0",
  "a4_freeze_sha256": "c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8",
  "minors": [
    "M1: strict whole-field UTF-8 decoding can STOP on an unrelated non-UTF-8 environ byte; non-blocking."
  ],
  "test_evidence": {
    "independent_macos_focused": "93 passed, 1 skipped in 40.08s",
    "compute_linux_report_217": "94 passed, 0 skipped, twice; live /proc included",
    "coordinator_matched_recheck": "0 new failures; one pre-existing timestamp-sensitive G.5 flake disclosed"
  }
}
```

FINAL VERDICT: ACCEPTED WITH MINORS @ faaf7cc4da6b86451a91990bc2e87c572451a408
