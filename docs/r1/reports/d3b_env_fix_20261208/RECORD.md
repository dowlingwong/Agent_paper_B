# compute/20261208-01 — D.3b campaign-environment fix proposal (no install)

**for: coordinator → author (if the campaign pin is to change)**

**Task ID.** `compute/20261208-01` (D.3b first priority), coordinator finding 8 Dec 03:10,
item 3: "find which pinned environment rev 7 / the D.3b draft / the D3B image route record
prescribes for the campaign process, and propose the exact fix (pinned requirements +
digests) in the record for review; Local binds it."
**Base.** `origin/main` `5766d5a092d496942997fb497d95d43d95ac63ba`; queue
`origin/coord/coordinator` `b8c4ea90e1817f9f497e46bf4c2c9a690a8a7f14`.
**Report parent.** `origin/coord/compute` `ccc44cd4717b29f9db60e110c537b8115896e95f`
(report 84).
**Delivery branch.** `compute-20261208-01-d3b-env-proposal`.
**Status.** **Proposal only.** Nothing was installed, upgraded, removed or patched on Ada.
The campaign venv and the audit shim are unchanged; the dry-run is read-only.

## Result (five lines)

- **The signed campaign environment is the Ada direct route, not an image.**
  Frozen rev 7 §2 binds `/data1/zli538/paperb_d3a_20261129/venv/bin/python` (Python
  3.11.12), the audit shim
  `/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada` (pandas 3.0.3, scikit-learn
  1.8.0, NumPy 2.4.4, SciPy 1.17.1), and the rev 7 proposer/server pins. The v2.2 image
  is an HTCondor/GridKa artifact and is not runnable on Ada (no accessible container
  runtime).
- **The blocker is five absent loader/A3 packages, not a version conflict.** With the
  shim on `PYTHONPATH`, the campaign venv imports NumPy/SciPy/scikit-learn/pandas correctly
  but raises `ModuleNotFoundError` for `transformers`, `tokenizers`,
  `huggingface_hub`, `safetensors` and `lightgbm`. The P.4 venv has all five at the
  serializer versions and its `uv pip freeze` is byte-identical to the v2.2 GPU freeze
  (`50238e5a…`).
- **Proposed minimal fix: add exactly five hash-pinned distributions to the campaign
  venv, with `--no-deps`.** `transformers==5.19.0`, `tokenizers==0.23.3`,
  `huggingface-hub==2.2.0`, `safetensors==0.8.0`, `lightgbm==4.7.0`. The numerical stack
  stays in the signed audit shim, so no NumPy/SciPy/scikit-learn/pandas is installed into
  the venv and no existing package is upgraded. The hash-pinned lock is committed and a
  dry run resolves all five for Python 3.11.12.
- **This is a campaign-pin change, so it needs the author's decision before use.** Rev 7
  §6 and §13 item 13 require an author decision for a changed campaign pin. The
  coordinator should route the lock and this record for review; on approval Compute
  applies it, verifies the five imports, all six tokenizer snapshots and the A3 booster,
  and records the new freeze. The official same-job smoke then proceeds under its own
  gates.
- **No environment was patched and no GPU was used.** The host probes are read-only; the
  dry run downloaded nothing (it resolved metadata). The campaign venv freeze after the dry run
  is `4dea727f…`; the dry run reports only “Would install”, so nothing was installed.

## Evidence

| Item | Value |
|---|---|
| Host / account | `ucrtasl` / `zli538` |
| Campaign interpreter | `/data1/zli538/paperb_d3a_20261129/venv/bin/python`, Python 3.11.12, SHA-256 `89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a` |
| Audit shim | `/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada`, tree SHA-256 `b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804` |
| Campaign freeze before | `uv pip freeze` SHA-256 `4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6` |
| P.4 / v2.2 freeze | `50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08` |
| A3 training env freeze | `e536366970176cddbc297b23bcf13601f39a55bac4695b1f9fabe23f66d685a5` (Python 3.13.15, LightGBM 4.7.0, NumPy 2.4.4, SciPy 1.17.1, scikit-learn 1.8.0) |
| `requirements.in` SHA-256 | `404bd47ad7191ba7cc0c47e960dac9a880b502399039a38dfbc0a3b6dd91941f` |
| `requirements.lock` SHA-256 | `9039b060752103313ade4521b6835f735a466b39c237d1281bbe639dc9ffdb33` |
| Dry-run output SHA-256 | `352b27ebff28d2abf79bbb10c8aa5fac36b60bd9ce8e97cef5beda2beba24e0c` |
| `uv` version | 0.7.8 |

The lock was generated with `uv pip compile --python <campaign> --no-deps
--generate-hashes requirements.in`. `uv pip install --dry-run --require-hashes --no-deps
-r requirements.lock` reports:

```text
Using Python 3.11.12 environment at: /data1/zli538/paperb_d3a_20261129/venv
Resolved 5 packages in 5ms
Would download 5 packages
Would install 5 packages
 + huggingface-hub==2.2.0
 + lightgbm==4.7.0
 + safetensors==0.8.0
 + tokenizers==0.23.3
 + transformers==5.19.0
```

## Why these versions

| Package | Version | Source of the pin |
|---|---|---|
| transformers | 5.19.0 | P.4 SFT serializer stack; v2.2 GPU freeze `50238e5a…` |
| tokenizers | 0.23.3 | same |
| huggingface-hub | 2.2.0 | P.4 venv (the v2.2 freeze's transitive resolution); SFT serializer cache reader |
| safetensors | 0.8.0 | same |
| lightgbm | 4.7.0 | A3 run-I environment (`e5363669…`) and P.4 venv; the A3 booster's training version |

The A3 environment used Python 3.13.15; the campaign interpreter is 3.11.12. LightGBM
4.7.0 model files are portable across these Python versions, and the numerical stack is
the same four versions supplied by the audit shim. The A3 booster load and a prediction
are part of the post-install verification, not assumed here.

## Why `--no-deps`

The five packages' dependencies are already satisfied by the campaign venv or the shim:
`regex`, `requests`, `packaging`, `pyyaml`, `filelock`, `tqdm` are in the venv;
NumPy/SciPy/scikit-learn/pandas are in the shim. Installing dependencies would risk
shadowing the signed shim stack (especially NumPy). `--no-deps` keeps the change to the
five lines and makes the freeze diff auditable. The dry run above resolves exactly five
packages.

## Proposed application (after review and the author's decision)

```sh
CAMPAIGN=/data1/zli538/paperb_d3a_20261129/venv/bin/python
UV=/home/zli538/.local/bin/uv
"$UV" pip install --python "$CAMPAIGN" --no-deps --require-hashes \
  -r docs/r1/reports/d3b_env_fix_20261208/captures/requirements.lock
```

Then, with the shim on `PYTHONPATH` and downloads disabled:

1. import and record the five versions, module origins and `uv pip freeze`; the freeze
   diff must be exactly the five added lines;
2. `pool_tokenizers(local_files_only=True)` must load all six staged snapshots at the
   recorded revisions (the rehearsal lists them in
   `compute-20261208-01-d3b-smoke-rehearsal/captures/dryrun-20261208c/tokenizer-snapshots.txt`);
3. load the selected A3 booster with `lightgbm.Booster(model_file=...)` and run one
   prediction on the synthetic fixture;
4. run the A3 and A5 `check-learned` commands of the same-job smoke;
5. record the new environment freeze and interpreter/module origins in the smoke receipt.

The application is a separate reviewed unit. Local binds the environment; Compute
executes it only after the review and the author's decision.

## Alternatives considered

- **Use the P.4 venv as the campaign interpreter.** Rejected: it is Python 3.12.10, does
  not carry the campaign client pins (`langchain-openai` 1.7.3, `openai` 3.41.0) and is
  not the signed rev 7 campaign environment. It is the right A5 sidecar/loader venv, as
  R1-D3B-SIDECAR says, not the campaign controller.
- **Run the v2.2 image on Ada.** Rejected: no accessible container runtime on Ada; the
  image route is HTCondor/GridKA and would change the signed host/environment.
- **Patch the P.4 venv or the shim.** Rejected: changes the A5 serializer environment or
  the signed audit stack.
- **Install dependencies too.** Rejected for the shadowing risk above; `--no-deps` is the
  minimal, auditable change.

## Tests and review

- **No repository code, spec, pin, note or signed file changed.** This is an engineering
  environment proposal. No `r1/tests` suite was run because there is no code diff.
- **No GPU, no label, no test proposal, no evaluation value.** Only package metadata,
  interpreter paths and a dry-run resolution were read.
- **Independent review: pending.** The coordinator routes it; the author decides the
  campaign-pin change under rev 7 §6/§13 item 13. This record is not an authorization and
  does not bind the fix.

## What happens next

1. Coordinator routes the independent review of this proposal and the `requirements.lock`.
2. Author decides the campaign-pin change (Level 2 under rev 7 §6/§13 item 13).
3. On approval, Local/coordinator bind the exact application; Compute applies it, verifies
   the five imports, the six tokenizer snapshots, the A3 booster and the freeze diff, and
   reports the new environment receipt.
4. Then the official nine-case same-job smoke runs under the arms-frozen record and the
   signed D.3b note; the A5 dev replay STOP is separate (census on
   `compute-20261208-01-kev4b-step0-census`; §5.2 probe awaiting review).

## Decided alone

Proposed the minimal five-package addition with `--no-deps`, generated the hash-pinned
lock and a read-only dry run, and did not install, upgrade or patch anything. No signed
file, spec, cap, host rule or campaign output was changed.
