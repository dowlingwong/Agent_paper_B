# Gemma 4 CIFAR-10 context-line pilot

`local/20261207-02` · development proposal for coordinator admission and a subsequent Compute card.
Paper B mainline keeps priority. Use the same Gemma 4 31B-it Q4_K_M model, start script, validation
worker, controller, proposer prompt and runtime settings as the [reviewed Exp 3 rerun](../../reports/qwen4_cifar10_exp3_r2_20261206/REPORT.md).
Both interfaces use the original strict parser and diff scope, deduplication, worker charging and
strict validation-improvement rule. The corrected interface can append a missing closing quote to
one unchanged docstring line when the original has a context mismatch and the corrected diff applies
to the same incumbent. The proposer text, correction flag, and SHA-256 of any corrected diff are
recorded in the campaign ledger. This development comparison has no role in the gate or arms freeze.

## Fixed inputs

| Binding | SHA-256 or commit |
| --- | --- |
| `SPEC_ORIGINAL.json` | `b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd` |
| `SPEC_CORRECTED.json` | `5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e` |
| Harness base, both arms | `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98` |
| `validation_only.patch`, both arms | `a3bbecfe63f1b12055a832c2decad3928caadaf07dacdd1397054193c096f322` |
| `context_only.patch`, corrected arm | `86c9fb508295eee2a4eeea59c7ef7a59ab3b87b94299dd5cdd49f7d757d2f239` |
| Corrected `campaign_v2_diff.py` | `56da1dc2b3cfc0769b6eb2ee5bc3c2f81c8a8d944b3fd46b7157387155cfea17` |
| Harness `diff_support.py` (private `_apply_patch` implementation) | `4e07609b0e0f8f2d8b08c6bbb95161d14001c40199d25bdecdec9844003992a0` |
| Baseline `train.py` | `270ea0238be7f186a773f49f6b771349be16613802672e72546536fd6b390d6f` |
| Derived training-only data manifest | `ac954e82b5bfefb4065d99fd835fffbf0b2a686c74b6e088648ea4af79c87e6f` |
| Gemma GGUF, revision `619aca7589c72be65dd968de8602ad23d68b5c14` | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| llama-server binary | `4abcf3205804e61c618ede7a72fd21aaf9a7c742b9a00a5cfbcaf134d45c7161` |

Use eight paired starts `33210101`–`33210108`, ten joint fresh train/split audit seeds per start
(`33220001`–`33220080` in consecutive blocks of ten), and bootstrap seed `33230001`. The seed check
verifies 729 distinct assignments, including 640 request seeds derived by the harness. It checks the
pinned Paper B/C registries, fork manifest and other reservations, as well as all explicit and derived
Exp 3 seeds. Compute verifies the newly reserved starts against its journal and any later reservations
before launch. Use the same start and request seed schedule per interface. Within a pair, run original
first for odd start seeds and corrected first for even start seeds.

## Admission and execution

Check for the existing job key `gemma-context-cifar10-20261207` and per-shot IDs
`gemma-context-<interface>-<start>-a<attempt>` in the Compute journal before reserving resources.
Launch after coordinator admission of fresh preflight and smokes. Use two cards of the same RTX 6000
Ada class, one dedicated proposer and a separate exclusive worker. Reuse the same cards and
worker environment for both interfaces. Use the exact server options in the
[recorded Gemma command](../../reports/qwen4_cifar10_exp3_r2_20261206/servers/gemma/server-command.txt),
with current paths, leased GPU and unused local port. Run a fresh endpoint smoke for seed, thinking
and structured responses. Keep context 32,768, max 4,096 tokens, temperature 0.2, thinking disabled,
q8_0 K/V, one sequence, no prompt cache and the unchanged history setting. Publish the exact server
command, hardware/UUIDs, preflight digest, runtime and server receipt. Use an admitted lease and
run a fresh isolated-worker smoke with the read-only-root mount on each harness checkout.

Use fresh independent harness checkouts at the pinned base and apply the validation patch with
`patch -p1` to each. On the corrected checkout alone apply `git apply context_only.patch`. The runner
checks changed paths and their hashes against the selected spec. Verify the baseline, private
harness helper digest and both exact patch reconstructions before staging. Link each node's `data`
to the same canonical training-only directory. Stage only `train_x.npy`, `train_y.npy` and their
verified derived manifest using `prepare-data` or the already pinned train-only stage. Keep the
original dataset directory, CIFAR test arrays and all gate/test evidence outside the worker mounts.
Use dedicated fresh output and delegated cgroup paths per attempt, a 16 GiB limit and the admitted
four-CPU allocation. The retained worker configuration uses the original 1,950 steps and the
original timeout policy on the exclusive card (three times the bound 13.347 s census maximum).

```bash
# Run from the reviewed paper checkout. Set host paths from the admitted preflight.
P=docs/r1/proposals/cifar10_context_dev_20261207
V=docs/r1/proposals/qwen4_cifar10_pilot_20261206/validation_only.patch
BASE=cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98
for h in "$HARNESS_ORIGINAL" "$HARNESS_CORRECTED"; do
  test "$(git -C "$h" rev-parse HEAD)" = "$BASE" || exit 1
  test -z "$(git -C "$h" status --porcelain)" || exit 1
  (cd "$h" && patch --batch -p1 < "$PAPER_ROOT/$V") || exit 1
done
git -C "$HARNESS_CORRECTED" apply "$PAPER_ROOT/$P/context_only.patch" || exit 1

pilot() {
  "$PY" -m r1.scripts.gemma_context_pilot \
    --original-sha256 b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd \
    --corrected-sha256 5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e "$@"
}
pilot check-pair
# If needed, build the shared training-only stage once before linking it to the harnesses.
pilot original prepare-data --source "$ORIGINAL_DATA" --out "$FRESH_TRAIN_ONLY_DIR"

# Repeat for each registered per-interface job after preflight and fresh journal intent.
pilot "$INTERFACE" run --arm gemma4_31b --start "$START" --attempt "$ATTEMPT" \
  --harness "$ARM_HARNESS" --data-sha256 ac954e82b5bfefb4065d99fd835fffbf0b2a686c74b6e088648ea4af79c87e6f \
  --original-data-manifest "$ORIGINAL_DATA_MANIFEST" \
  --server "$SERVER_RECEIPT" --server-sha256 "$SERVER_SHA256" \
  --gpu-lock "$GPU_LOCK" --lease-log "$LEASE_LOG" --cgroup "$DELEGATED_CGROUP" \
  --memory-limit "$MEMORY_LIMIT" --cpus "${WORKER_CPUS[@]}" --interpreter "$PY" --out "$FRESH_ATTEMPT_DIR"

# Supply one final disposition per interface and start with --attempt FILE SHA256.
pilot readout "${FINAL_ATTEMPTS[@]}" --out "$FRESH_PAIRED_READOUT"
```

The 20 charged candidate executions and 80 requests are per campaign. Stop search at the first cap.
All requests count, including invalid, refused, duplicate and transport-failed calls. Baseline setup
and audits are separate charges. An infrastructure loss can get one fresh whole-campaign retry on
the same registered start and hardware class, with `--prior-attempt FILE SHA256` binding its preserved
infrastructure STOP. Use a new attempt directory and count both attempts' costs. Apply the original
procedure's STOP for other failures, incomplete admission or file mismatches. Leave unresolved starts in
the missing-pair accounting. Never replace a start or retry into its previous attempt directory.

## Readout and cost

Audit the starting and final snapshots on the same ten fresh validation seeds for each pair. The
primary readout is final ten-seed validation accuracy, corrected minus original within start, averaged
across complete pairs with a 10,000-draw 95% paired-start percentile interval when at least two pairs
complete. Include per-arm accuracy for each complete pair and each missing interface/start with the
STOP reason. Report refusal, duplicate, actual call and execution, search crash (candidate nonzero
exit or kill), keep and correction counts by interface. Tabulate STOPs and prior-attempt costs separately,
and preserve the journals and corrected text hashes so counts can be independently checked. Report
active worker and held GPU-hours separately. Request independent review of the metadata and exact
readout before publication. This experiment assesses the interface change for Gemma on CIFAR-10.

For 16 arm/start attempts, maximum initial charges are 1,280 proposer calls, 320 candidate executions,
16 setup runs and 320 audit executions (656 total worker executions). At the 13.347 s census maximum,
656 calls are about 2.43 active worker GPU-h before overhead. The prior eight Gemma campaigns held the
worker for 2.63 h; doubling that measured time gives a planning point of 5.27 h of worker occupancy and
about 5.27 h on one proposer card (10.53 held GPU-h before setup). At the original planning assumption of
60 s/request, 1,280 requests take about 21.3 hours of proposer-call time. Allow about 23.8 held GPU-h
per card (47.5 combined) before startup and overhead if all call and worker caps bind and both cards
stay leased throughout. A retry in every cell can at most double the planned attempts and charges.
Update the forecast from the fresh preflight and report actual charges. These estimates are planning figures.
