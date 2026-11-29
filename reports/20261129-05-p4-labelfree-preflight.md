# Compute — `compute/20261129-03` P.4 label-free Ada preflight: PASS (review ACCEPTED WITH MINORS)

**Result: the fixed published-PLAN guard lets the P.4 phase-1 production path run from the signed
old pin `0b465954` against current `main` `67292ac4` up to, not including, any label read, and still
refuses a mutated classification sidecar. Identity, clone, Ada venv, env3 freeze, configs, harness,
table, release metadata and weight/tokenizer staging all passed. No SFT, no label read, no GPU
training; the empty card was leased and released.**

- Task: `compute/20261129-03` (R1-P4-GUARD-FIX (3)).
- Base: `origin/main` `67292ac46a7d21a0bcd5a9434b344c5d27ea2531`.
- Deliverable branch: `compute-p4-labelfree-20261129` @
  `f798753a9ed72735386180c0e37e9abb0e9aad1c` (reviewed tip `57711b4f`; minors applied at `f798753a`).
- Review branch: `compute-p4-labelfree-20261129-review` @
  `404694c5400476142f0f19e7f1a027bb257e9b7d`; verdict **ACCEPTED WITH MINORS**, no block, no rerun.
- Record: `docs/r1/reports/p4_labelfree_20261129/`.
- Job: Ada tmux `p4-labelfree-20261129-a`, pane pid `97054`, job dir
  `/data1/zli538/paperb_p4_20261129/runs/p4-labelfree-20261129-a`; `PREFLIGHT_EXIT=0`; no intent
  pending.

## What passed

| Step | Result |
|---|---|
| Fixed code | `67292ac4` (guard-fix merge); spec bytes `d9ab6269…`; host config `bb0c7251…` |
| Data clone | full clone at signed pin `0b465954`; `origin/main` fetched to `67292ac4`; clean, not shallow |
| Identity / lease | Ada `ucrtasl`, uid 1008 (`zli538`); card 4 `GPU-379470db…`, RTX 6000 Ada, driver `545.23.08`; empty, exclusive `gpu4.lock`; no other process at start or end |
| Ada venv / env3 | `/data1/zli538/paperb_p4_20261127/venv/bin/python` 3.12.10; freeze `identical`, `50238e5a…` |
| Configs / harness | host and SFT configs at pins, no placeholders; harness `897d83c8…` clean |
| Table / release | proposals `d0048567…`, configs `b585b727…`, build `7f56619c…`; label block `6a6327a3…` and receipt `f06e37a9…` at the signed pins; receipt source block `cdae9c3f…`, signed freeze `approved: true`; label block hashed, never parsed |
| Staging | 24 registry weight files size+sha256 checked; 6 pool tokenizers staged |
| Published authority | **PASS** on attempt 1: PLAN additions-only accepted; authorization, sweep index and classification byte-identical |
| Mutated authority | **REFUSED**: one-byte change in `results/r1/evidence/C3_sweep_classification_20261028.json` in a scratch copy → `published origin/main differs from evidence authority` |

The record fields `label_read`, `sft_step` and `gpu_training` are all `false`. The driver is
`preflight.py` `5b07b2e0…`; it imports `dataset._verify_published` from the fixed checkout before
the old clone is added to `sys.path`, so the PASS is fixed code. The `0b465954` PLAN is 99 lines
shorter than `main` with 0 lines removed, which is exactly the additions-only case.

## Hashes

| Object | sha256 |
|---|---|
| `preflight_record.json` | `7e1798210b3092f23d256c62136745985850ac8e76821aee51de711f7cf605ae` |
| `preflight.log` | `ec7feb6b7e9dadffffd85bdef853c17f86d92190a215631bdc32dc0cd28e5c45` |
| `preflight.py` | `5b07b2e03b18dc91845e041d83bfcda32bbc54d5b9d6fdf0dfa2235dd1513b6c` |
| Record doc | `edfa2604abf8b5d34aee8a5f7e641d10032b588320f536bb1a3f3a743c140d48` |
| `captures/SHA256SUMS` | `871480aebec33597a37e75ddbc399170739d108fb412a29a24f2694d95b3b4da` |
| Root `SHA256SUMS` | `6141d222af16f82ee2f95ac1d38a5816e56522d29eddf112cbd3d7f60ebde356` |
| Spec | `d9ab62698828adc459c8084c17e2ffd4ae000df71957a155d9e0cb83bf6d5ca6` |

The independent review's minors are applied at `f798753a`: the ignored `preflight.log` is force-added,
a local `__pycache__` by-product is out of the seal, the uid is corrected to 1008, and a pinned
receipt-metadata capture records `inputs.proposals_sha256 b713c423…` and `integrity.pass true`. The
executed driver is unchanged. One limitation is recorded for a future run: `nvidia_compute_apps()`
returns an empty list on a failed `nvidia-smi` query, so the empty-card gate is corroborated here by
`gpu_identity`, `check_venv_gpu` and the host capture but is not fail-closed by itself.

## What happens next

1. Local re-pins the phase-1 spec to the fixed code commit `67292ac4` (or the published commit that
   carries it) and amends the note's `paper.commit`.
2. Compute signs the one-file spec with the project key (`~/.config/r1-signing/`,
   R1-P4-SIGNING-KEY), and Local re-checks the signed bytes/parent.
3. The coordinator publishes the spec and note once; the P.4 phase-1 launch then runs from a fresh
   stage. The three 28 Nov attempts remain sealed and are not resumed.

The signing step is waiting on Local's re-pinned spec/note; no key was used in this task. The G.5
`mlab_cifar10` `audits-wave2` chunk continues on TASL-2.

**Decided alone:** to run the preflight with the fixed `_verify_published` imported before the old
clone path; to keep the standard identity/clone/venv/env3/configs/harness/staging functions; to
replace only the label-parsing `inputs` with a hash/metadata check; to use empty card 4; and to retry
the authority check only on a stale-main race. **Rows (g):** no request edited for a slot; no sealed,
test or label value read; label block hashed only; no other user's process touched.
