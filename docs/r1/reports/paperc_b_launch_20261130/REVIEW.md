# Independent review — Paper C measurement (b) launch STOP (compute/20261130-10)

**Reviewer.** Fresh independent reviewer (`reviewer-paperc-b-stop`). I did not author or
participate in producing the record, the captures, or the scene. I worked read-only except
for this file; I did not read sealed labels, test values, or evaluation values.

**UTC.** 2026-11-30T11:29Z

**Tip under review.** `aa5f5ba3432be37ea0380d3ed6efff914036dc71`

**Review branch.** `compute-20261130-10-paperc-b-launch-review`

**Base.** `cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b` (the tip's parent)

**Scope.** Record, `RUN_DRIVER.sh`, captures and checksums; read-only inspection of
`deepthought` (user `dwong`) and `ada_server` (`ucrtasl`, user `zli538`); the Mac side only
from the record/captures, as instructed.

## Result in brief

The record correctly reports a STOP at the signed `audit.worker_runtime` check, before any
campaign, ledger, start measurement, or audit row. I reproduced the worker mismatch, the
STOP code path, the authorization bindings, the scene hashes, the Ada/deepthought teardown,
and the D.3a non-interference. I agree with STOP/no relaunch and with the proposed next step
(fix `PATH`, fresh attempt paths, coordinator decision because the spec binds the attempt
id). There is no material finding. Eight minor findings (six open, two closed) are listed in
§9.

## 1. Base, push, and files

```
$ git rev-parse HEAD
aa5f5ba3432be37ea0380d3ed6efff914036dc71
$ git rev-parse HEAD^
cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b
$ git merge-base --is-ancestor cc6c9bb52 HEAD; echo $?
0
$ git branch -r --contains HEAD
  origin/compute-20261130-10-paperc-b-launch
$ git ls-tree -r --name-only HEAD docs/r1/reports/paperc_b_launch_20261130/
docs/r1/reports/paperc_b_launch_20261130/RECORD.md
docs/r1/reports/paperc_b_launch_20261130/RUN_DRIVER.sh
docs/r1/reports/paperc_b_launch_20261130/SHA256SUMS.txt
docs/r1/reports/paperc_b_launch_20261130/captures/SHA256SUMS.txt
docs/r1/reports/paperc_b_launch_20261130/captures/STOP.json
docs/r1/reports/paperc_b_launch_20261130/captures/ada_stop_state.txt
docs/r1/reports/paperc_b_launch_20261130/captures/deepthought_stop_state.txt
docs/r1/reports/paperc_b_launch_20261130/captures/roster.log
docs/r1/reports/paperc_b_launch_20261130/captures/spec.json
docs/r1/reports/paperc_b_launch_20261130/captures/stop_scene_SHA256SUMS.txt
docs/r1/reports/paperc_b_launch_20261130/captures/worker_mismatch.txt
```

The record commit is `2026-11-30 12:20:06 +0100` (11:20:06Z). The base commit `cc6c9bb52`
is `2026-11-30 12:01:20 +0100` (11:01:20Z), before the 11:16:12Z launch. The compute
repository's `origin/main` has since advanced to `be39ec31f` (11:19:42Z); that is expected in
a live repository and does not change the fact that the tip's parent is the record's declared
base. The paper checkout on deepthought still has fetched `origin/main = cc6c9bb52` (F6).

## 2. Checksums and tracked `roster.log`

At the report root, all nine entries verify:

```
$ sha256sum -c SHA256SUMS.txt
./captures/ada_stop_state.txt: OK
./captures/deepthought_stop_state.txt: OK
./captures/roster.log: OK
./captures/spec.json: OK
./captures/stop_scene_SHA256SUMS.txt: OK
./captures/STOP.json: OK
./captures/worker_mismatch.txt: OK
./RECORD.md: OK
./RUN_DRIVER.sh: OK
```

In `captures/`, all seven entries verify:

```
$ cd captures && sha256sum -c SHA256SUMS.txt
./ada_stop_state.txt: OK
./deepthought_stop_state.txt: OK
./roster.log: OK
./spec.json: OK
./stop_scene_SHA256SUMS.txt: OK
./STOP.json: OK
./worker_mismatch.txt: OK
```

I recomputed the cited hashes directly; all match the record:

| File | recomputed sha256 |
|---|---|
| `RUN_DRIVER.sh` | `b40366aa3ae0dc614cdada1237198fb39fafb8c2559399ab8356533e7eed871c` |
| `captures/spec.json` | `695f627565159a4eae61bbd4123e78d4c2cd71ab573bf41ba3712b45bec5e39d` |
| `captures/STOP.json` | `508a35aa41f311b2d73edce902fd1951728be103c2a086ef63f0182804438285` |
| `captures/roster.log` | `ce35256548907222165e54739bbadacbc5a0eeeee975b8669da7bda8e5acbfd6` |
| `captures/worker_mismatch.txt` | `05e45a92606715c822c5637d29308a050b7de2cf4ef6671e6fd3610c4c187033` |
| `captures/ada_stop_state.txt` | `98ff34091f7a3fce4bec5fd51985c92102e048df194480b173a8eea3ae6d5041` |
| `captures/deepthought_stop_state.txt` | `eb9337f8aeef0f03650d6370ad97aa4c32aa31309faddb84307ab88a8b9e76da` |

`captures/roster.log` is ignored by `.gitignore` (`*.log`) but is nevertheless tracked and
present in the record commit:

```
$ git check-ignore -v --no-index docs/r1/reports/paperc_b_launch_20261130/captures/roster.log
.gitignore:3:*.log	docs/r1/reports/paperc_b_launch_20261130/captures/roster.log
$ git ls-files docs/r1/reports/paperc_b_launch_20261130/captures/roster.log
docs/r1/reports/paperc_b_launch_20261130/captures/roster.log
```

A tracked file is not removed by an ignore rule; the file is in the commit. The only
checksum-coverage gaps are the inner manifest itself and the preserved-scene manifest
(F2/F3), neither of which affects the captured bytes.

## 3. Authorization bindings and `_authorized`

All bindings reproduce at the record base `cc6c9bb52` and also at current main `be39ec31f`
(the bytes are unchanged by the later merge):

| Binding | Value |
|---|---|
| Signed note `docs/r1/authorizations/paperc_measure_b_20261127.md` | `71888e001b730fdee4f873f3580be021c88fd6a2130dfb4cebc9af097c62262a` |
| Note key block | `task: local/20261127-19b`, `approved: true`, `paper_commit: 9f8edcc1…`, `spec_sha256: 695f6275…`, `proposer: llamacpp/gemma4_31b`, `review_sha256: 7acd61c2…` |
| PLAN row `R1-PAPERC-MEASURE-B-LAUNCH` | present once at both commits, binds note sha `71888e00…`, spec sha `695f6275…`, route R1, registry `e1f57ddd…` |
| Spec `docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json` | `695f627565159a4eae61bbd4123e78d4c2cd71ab573bf41ba3712b45bec5e39d` |
| Paper code commit / checkout HEAD | `9f8edcc12a313fba89b58c31ead4b6b34982ff72`, `git status --porcelain` empty |
| Harness checkout | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`, clean (`--untracked-files=no`) |
| Published registry on `origin/main` | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` |
| Joint review | `7acd61c221eb77c54e798963e2ac301bf92eeee82c680961f5fe974354606bd0`; lines `Code-Commit: 9f8edcc12a313fba89b58c31ead4b6b34982ff72` and `Verdict: ACCEPTED` |
| `SIGNED_SPEC.json` on deepthought | `695f6275…` |
| Spec bytes in `out/digits_mlp__s62000/spec.json` | `695f6275…` |

`git show cc6c9bb52:docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json | cmp -`
against `captures/spec.json` is byte-identical, so the captured spec is exactly the
published draft.

I reproduced the complete `guarded_first_accept._authorized` path with the published-base
lookup pinned to `cc6c9bb52` (the runner's live lookup at 11:16Z used the then-current
remote main; the remote has since advanced to `be39ec31f`):

```
AUTHORIZED_OK ['approved', 'paper_commit', 'proposer', 'review_path',
               'review_sha256', 'signed_by', 'spec_sha256', 'task']
```

The pin only substitutes the base ref; `_authorized` still read the note, PLAN, review and
spec bytes from that commit and checked HEAD, `merge-base --is-ancestor HEAD origin/main`,
clean status, host `deepthought`, `approved:true`, the note's task, the spec hash, the
review hash and the `Code-Commit`/`Verdict` lines. All pass.

I also reproduced the registry guard against the published registry:

```
{"audit_seed_range": [10901000, 10901119],
 "instance_extension_published": true,
 "proposed_instances": {"digits_mlp": [62000..62005], "tabular_mlp": [62006..62011]}}
```

Note on the spec's `"approved": false` / `"schema": "..._draft/v1"`: this is by design.
The joint review explicitly says both `approved:false` flags stay in the signature packet;
the runner's gate is the note's `approved: true` plus the exact spec hash, not the spec's own
flag. See F7.

## 4. STOP cause and code path

The driver invokes the runner with `PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python3`
(3.13.15), but `RUN_DRIVER.sh` sets `PYTHONPATH` and thread caps and never sets `PATH`
(lines 9–21). `audit.worker_runtime` resolves the harness node's `run_command` through
`env['PATH']`:

```
$ sed -n '205,216p' /ceph/dwong/paperc_measure_b_20261130/paper/r1/c3/audit.py
        command = shutil.which(tokens[0], path=env.get('PATH'))
        ...
        if not observed.get('worker_python_realpath') or ... \
                observed.get('worker_python') != expected.get('worker_python') or \
                observed.get('prefix') != expected.get('worker_prefix') or \
                observed.get('versions') != expected.get('worker_versions') or \
                observed.get('package_list_sha256') != expected.get('package_list_sha256'):
            raise ValueError('STOP: worker interpreter, versions, or package list mismatch')
```

`seed_environment` defaults its base to `os.environ`, so the probe inherits the launch
shell's `PATH`. On deepthought the non-interactive `PATH` puts Anaconda first:

```
$ ssh deepthought 'which python3; python3 -VV'
/home/dwong/anaconda3/bin/python3
Python 3.12.2 | packaged by conda-forge | ...
$ ssh deepthought '/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -VV'
Python 3.13.15 (main, Aug 14 2026, 15:34:59) [Clang 22.1.3]
```

Running the same package-list probe under both interpreters reproduces the record's hashes
exactly:

```
anaconda: {"worker_python": "/home/dwong/anaconda3/bin/python3",
           "prefix": "/home/dwong/anaconda3",
           "versions": {"scikit-learn": "1.5.1", "numpy": "1.26.4",
                        "scipy": "1.13.1", "pandas": "2.2.2"},
           "package_list_sha256": "3c6dec08f59b38cd5dfe651f8697db2349711b625bf9de506913c0c256dde940"}
e1 venv:  {"worker_python": "/ceph/dwong/r1_prepare_20261025/venv/bin/python3",
           "prefix": "/ceph/dwong/r1_prepare_20261025/venv",
           "versions": {"scikit-learn": "1.8.0", "numpy": "2.4.4",
                        "scipy": "1.17.1", "pandas": "3.0.3"},
           "package_list_sha256": "a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3"}
```

The mismatch is therefore the launch environment, not a changed signed runtime. The `e1`
venv is present and byte-matches the bound fingerprint.

`STOP.json` is the runner's own exception path, not an external wrapper:

```
guarded_first_accept.py:186    try:
guarded_first_accept.py:188        worker_runtime = audit.worker_runtime(...)
guarded_first_accept.py:238    except Exception as exc:
guarded_first_accept.py:239        (out / "STOP.json").write_text(json.dumps(
                                       {"class": type(exc).__name__, "message": str(exc)}) + "\n")
                                       raise
audit.py:215                   raise ValueError('STOP: worker interpreter, versions, or package list mismatch')
```

The traceback in `captures/roster.log` cites `guarded_first_accept.py:188`, `:284`, `:288`
and `audit.py:215`; those are exactly the `worker_runtime` call, `run(...)`, `main()`, and
the raising line in the checked-out code. `out/digits_mlp__s62000/` contains `spec.json`
(written before the `try`) and `STOP.json`; it does not contain `worker_runtime.json`,
`result.json`, `ledger.jsonl`, `events.jsonl` or any audit row. This also proves
`_authorized` was passed, not skipped: `run()` calls `_authorized` before `out.mkdir()` and
before `spec.json` is written, so a failed authorization would have left no `out` directory
and no `STOP.json` at all.

Timing matches: `ROSTER_START`/`ROOT_START` at `2026-11-30T11:16:12Z`, `ROOT_DONE rc=1` and
`ROSTER_ABORT` at `2026-11-30T11:16:21Z` (9 s).

## 5. Scene preservation

Both scene roots verify:

```
$ ssh deepthought 'cd /ceph/dwong/paperc_measure_b_20261130/stop_20261130T111612Z && sha256sum -c SHA256SUMS'
./out_digits_mlp__s62000/spec.json: OK
./out_digits_mlp__s62000/STOP.json: OK
./roster.log: OK
./RUN_DRIVER.sh: OK
./scratch_digits_mlp__s62000/node/benchmark.py: OK
./scratch_digits_mlp__s62000/node/train.py: OK
(6/6 OK)

$ ssh deepthought 'cd /ceph/srv/dwong/paperb/paperc_measure_b/20261130T0300Z/stop_20261130T111612Z && sha256sum -c SHA256SUMS.txt'
... spec.json, STOP.json, roster.log, RUN_DRIVER.sh,
    scratch.../benchmark.py, scratch.../train.py, SHA256SUMS, worker_mismatch.txt
(8/8 OK)
```

The original attempt root confirms the record's inventory:

```
$ find /ceph/dwong/paperc_measure_b/20261130T0300Z -maxdepth 4 ...
d .../20261130T0300Z
d .../out
d .../out/digits_mlp__s62000
f 3756 .../out/digits_mlp__s62000/spec.json
f   99 .../out/digits_mlp__s62000/STOP.json
$ find /tmp/paperc_measure_b_20261130T0300Z -maxdepth 4 ...
d .../digits_mlp__s62000
d .../digits_mlp__s62000/node
f 1107 .../node/train.py
f 2669 .../node/benchmark.py
```

No ledger, events, start measurement, audit row, model output, or second attempt exists.
The preserved and sealed copies contain the same out/scratch contents plus the driver,
roster, mismatch capture and manifests.

Minor manifest gaps are recorded as F2 (the preserved `SHA256SUMS` does not list the
present `worker_mismatch.txt`) and F3 (the report root does not hash
`captures/SHA256SUMS.txt`). Neither loses a captured byte: `worker_mismatch.txt` is hashed
in the sealed manifest, in `captures/SHA256SUMS.txt`, and in the report root; the individual
captures are all hashed.

## 6. Route and stop state

Ada (`ssh ada_server`, host `ucrtasl`, user `zli538`), read-only:

```
$ ss -ltnp | grep 18095 || echo no_18095_listener
no_18095_listener
$ tmux ls
d3a-prod-ada-20261129-a02: 1 windows (created Sun Nov 29 10:29:38 2026)
$ flock -n /data1/zli538/r1_locks/gpu2.lock -c 'echo LEASE_FREE'
LEASE_FREE
$ nvidia-smi --query-compute-apps=pid,process_name,used_memory,gpu_uuid --format=csv,noheader
... GPU-f439cca8-...: 3409850 .venv_libero/bin/python (zihaozhao),
    3586994 grounding-dino, 3587001 sam3, 3586976 curobo (zihaozhao)
```

There is no `18095` listener, no `paperc-b-proposer-20261130` tmux session, and the `gpu2`
lease is free. Card 2 carries only foreign (`zihaozhao`) processes; no `llama-server` or
Paper C process. The capture's `4568 MiB` is a point-in-time figure from 11:19Z; current card
2 usage is higher because the foreign `sam3`/`grounding-dino` processes have loaded, not
because of a surviving Paper C process.

Deepthought:

```
$ ss -ltnp | grep 18095 || echo no_dt_listener
no_dt_listener
$ tmux ls
no server running on /tmp/tmux-12100/default
$ ps -eo pid,user,cmd | grep -iE 'paperc|llama-server|18095' | grep -v grep
(none)
```

D.3a was not touched. The card-7 server is the same long-lived process, and the a02 driver
is still in its tmux session:

```
$ ps -o pid,user,lstart,cmd -p 2017115
2017115 zli538 Sun Nov 29 10:29:40 2026 .../llama-server ... --host 127.0.0.1 --port 8095
        -ngl 999 -c 32768 ... (GPU-3719bd35-..., card 7)
$ tmux list-panes -a
d3a-prod-ada-20261129-a02 2016805 bash "bash .../run_production_a02.sh"
$ ps -o pid,user,lstart,cmd -p 3542420
3542420 zli538 Mon Nov 30 11:18:02 2026 .../venv/bin/python -B -m r1.c3.d3.campaign_chunk --launch
        .../A0R__openml_ionosphere__r0.json ...
```

The unchanged card-7 PID/start time and the running a02 tmux session are consistent with the
record's "not touched" claim; the a02 chunk driver started after the STOP as part of the
normal D.3a serial run.

The Ada server stop time also matches the launch log mtime: `2026-11-30 03:17:37.509 -0800`
= `11:17:37Z`, the record's stated termination time. The launch log
(`/data1/zli538/paperc_b_binding_20261130/server_18095_launch_20261130.log`) shows model
load, `listening on http://127.0.0.1:18095`, exactly one request (`prompt eval ... 19
tokens`, `eval ... 2 tokens`, `stop processing: n_tokens = 20`), and
`cleaning up before exit`. That corroborates the endpoint check and the server stop.

The Mac side was not independently inspectable under this review's scope. The record asserts
Mac pids `49280`/`49296`/`49110` were killed and Mac `18095` closed, but no capture records
that; see F1. The closed deepthought `-R` listener and the stopped Ada server are consistent
with the forwards being dead, but do not prove the Mac `-L` client was killed.

## 7. Prohibited reads

I found no evidence that any label, test, or evaluation value was read. The runner failed at
`worker_runtime`, before `measure()`, campaign, dataset, or audit code. The only model
request in the launch log is the single 2-token endpoint completion, and the attempt root
has no ledger/events/result/audit row. `refuse_sealed` refuses paths containing `r1_sealed`
and was called before `run()`; no such path was used. The test completion was an endpoint
check, not a campaign. The exact request/response content is not captured (F5), so I cannot
independently certify the prompt text, but the recorded and observed path is consistent with
a trivial endpoint check and shows no prohibited read.

## 8. Judgment: STOP, no relaunch

I agree with the record's reading. The signed note says: "Preserve the scene and report a
STOP for an invalid start, seed/runtime or roster mismatch, a first comparison against the
wrong incumbent, a kept tie, inconsistent charging or failed audit." The observed mismatch
is a runtime mismatch (worker interpreter, prefix, versions and package-list digest), so the
note makes it a STOP. The PLAN row's infrastructure-retry clause is specific to "a lost
forward" ("a lost forward is an infrastructure re-attempt of the root, never an outcome");
it does not cover a worker-runtime mismatch. A unilateral relaunch or an environment patch
would have departed from the signed gate. Escalating to the coordinator is correct.

The record does not claim the signed runtime changed; it explicitly says the `e1` venv
matches and the mismatch is the launch environment. That is accurate and is the right
distinction: the STOP is about the observed gate, not about a corrupt signed object.

The proposed next step is sound: prepend
`/ceph/dwong/r1_prepare_20261025/venv/bin` to `PATH` (keeping the four thread caps and the
16-worker/10-free admission), use fresh attempt paths, and obtain a coordinator decision
because the signed spec bytes bind `paths.attempt_id = 20261130T0300Z` and the corresponding
out/scratch/seal paths. A new spec/note with a new attempt id is the clean route; an explicit
coordinator ruling that this preflight failure is an operator retry in a new directory is the
alternative. One operational addition: the fresh attempt must also `git fetch origin` in the
paper checkout, because `audit._published_bytes_ref` fails closed when the fetched
`origin/main` is stale (see F6). The note/PLAN/review/registry bytes are identical on
`cc6c9bb52` and current main `be39ec31f`, so the bindings themselves are unaffected.

## 9. Findings

| ID | Severity | Status | Finding |
|---|---|---|---|
| F1 | minor | open | Mac-side teardown is asserted but not captured. The record says Mac pids 49280/49296 and caffeinate 49110 were killed and Mac 18095 closed, but no capture records the Mac `ps`/`lsof` state. The Ada/deepthought captures show the remote listeners closed, which is consistent but not proof of the Mac `-L` client. Add a Mac capture or an explicit "not remotely verifiable" note. |
| F2 | minor | open | The preserved scene's `SHA256SUMS` (and `captures/stop_scene_SHA256SUMS.txt`) verifies 6/6 but omits the present `worker_mismatch.txt`. The sealed `SHA256SUMS.txt` covers it and verifies 8/8, and the file is hashed in `captures/SHA256SUMS.txt` and the report root, so no byte is lost; the preserved copy is simply not self-verifying for that file. Add the entry or annotate the distinction. |
| F3 | minor | open | The report-root `SHA256SUMS.txt` does not hash `captures/SHA256SUMS.txt`, so the inner manifest is the only report file not transitively covered. The individual captures and the scene manifest are covered. Add a line or a note. |
| F4 | minor | open | Timeline inconsistency: the RECORD preamble says base `cc6c9bb52` was "published 12:40 CET" and "the `-10` update of 12:40", but the record commit is 12:20:06 CET (11:20:06Z), the STOP is 12:16:21 CET (11:16:21Z), and `cc6c9bb52`'s commit time is 12:01:20 CET (11:01:20Z). The base was available before the launch (the `_authorized` reproduction confirms the bindings), so this is a timestamp/typo issue, not an authorization failure. Correct the "published" time or state the timezone/day. |
| F5 | minor | open | The endpoint check and server identity are not captured. §2 asserts `GET /v1/models` 200, a 2-token chat completion with `cache_prompt:false`/`cache_n 0`/no thinking, and exact argv/tmux/PIDs 3503923/3503927/3503929; the report captures only the last three log lines in `ada_stop_state.txt`. I found and read the launch log at `/data1/zli538/paperc_b_binding_20261130/server_18095_launch_20261130.log` (mtime `11:17:37Z`), which shows the model load/listen and exactly one 2-token completion (19 prompt tokens), but it does not record the GET, the cache flags, the response text, or the full argv, and the log is not preserved in the scene or hashed. Capture the request/response and argv, and preserve/hash the log. |
| F6 | minor | open | The fresh-attempt runbook should include `git fetch origin`. At review time the paper checkout's fetched `origin/main` is `cc6c9bb52`, while remote `refs/heads/main` is `be39ec31f`; `audit._published_bytes_ref` fails closed with "origin/main is stale or missing; fetch before evidence use". §5 steps 1–2 do not mention the fetch. The note/PLAN/review/registry bytes are unchanged on `be39ec31f`, so the bindings are safe once fetched. |
| F7 | minor | closed | The spec's `"approved": false` and `"schema": "paperc_guarded_first_spec_draft/v1"` are by design, not an authorization gap. The joint review says both `approved:false` flags stay in the signature packet; `_authorized` checks the note's `approved: true` and the exact spec hash. No action. |
| F8 | minor | closed | The code checkout `9f8edcc1` has `paperC/seeds/registry_v1.json` = `15ed0260…` (pre-extension), while the runner reads the published `origin/main` registry = `e1f57ddd…` and `_check_registry` returns `instance_extension_published: true`. The record's "Published registry" wording is correct; a reader checking only the checkout could be confused. Clarify in the record if desired. |

No material finding.

## 10. Bottom line

The signed bindings, the worker-runtime mismatch, the STOP exception path, the sealed scene,
the Ada/deepthought teardown, and the D.3a non-interference all reproduce. The STOP/no-relaunch
reading is correct for the signed note. The open findings are documentation/capture gaps, not
evidence that the STOP is wrong or that the scene is compromised.

FINAL VERDICT: ACCEPTED WITH MINORS @ aa5f5ba3432be37ea0380d3ed6efff914036dc71
