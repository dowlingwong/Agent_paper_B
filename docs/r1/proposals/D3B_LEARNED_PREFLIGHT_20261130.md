# D.3b learned controller engineering preflight

Task `local/20261130-12`. Scope is acceptance item 1 of the
[sidecar checks](D3B_SIDECAR_CHECKS_20261130.md) and frozen revision 7. The
examples use synthetic artifacts or staged forecast artifacts whose hashes have
an approved source. The preflight reads forecast artifacts and published
design inputs. It makes no forecast, starts no campaign and needs no label.

```sh
python -m r1.c3.d3.campaign_chunk check-learned \
  --manifest "$MANIFEST" --record "$ARMS_FROZEN" \
  --record-sha256 "$ARMS_FROZEN_SHA256" --artifacts "$ARTIFACT_ROOT" \
  --arm A3 --node digits_mlp
python -m r1.c3.d3.campaign_chunk check-learned \
  --manifest "$MANIFEST" --record "$ARMS_FROZEN" \
  --record-sha256 "$ARMS_FROZEN_SHA256" --artifacts "$ARTIFACT_ROOT" \
  --arm A5 --node digits_mlp --base "$BASE_DIR" \
  --host-config "$P4_HOST_CONFIG" --sidecar-url "$JOB_LOOPBACK_URL"
```

Use the six locally staged tokenizer snapshots pinned in `train.serialize.POOL`.
The A5 model's own tokenizer and base come from the verified P.4 staged files.
G1 builds the controller used by `make_campaign_factory` and returns the
forecast digest and the rev 7 verify-seed receipt. The A5 command checks the
loopback address and served artifact identity it expects. Compute checks live
`/health`, process ownership and the device lease during the separate same-job
smoke. The final authorization supplies the expected arms-frozen SHA-256.

For the callable smoke, construct `FrozenA5Pin` with `d3.learned.bind_a5` using
that digest and the staged paths. Use `serve.Sidecar(pin, FrozenA5Loader())`
with the job-owned loopback port. Its health digest must equal the preflight
digest. `d3.adapter.make_campaign_factory` takes a learned mapping.
`LearnedArm("A5", pin, sidecar_url=url)` builds a fresh G9 client per campaign
with that node's A1 fallback. `LearnedArm("A3", load_a3(...))` uses the checked
booster and non-inert calibrator. The engineering fixture in
`r1/tests/test_d3_learned.py` runs these paths with a stubbed model boundary and
causal E1/E2 views. The existing G1 deployment CLI holds stage b until the
stage-specific launch unit binds the signed note, live route and retry
disposition. A6 remains behind the separate P.5 review and admission.

The waiting poll carries campaign, trial and epoch through the G1 event store.
It continues during a partial body and never issues a second request. Digest
mismatch raises `SidecarPinMismatch`. A failed connection raises
`SidecarLost` so the launcher can preserve the attempt for the transport
disposition. A returned error or invalid probability vector is logged as
`prior_unavailable` when the fallback answers. The author still settles the
rev 7 §6 transport wording and §13 item 16 before the supported route is used.

At each authorized monitoring boundary, pass the admitted completed chunks
selected by the operator from the run's completion and retry records.
Use one `--chunk` per accepted chunk. Bind the admitted attempt ID and chunk
seal in the stage receipt. Infrastructure-lost attempts stay with their
original receipts. G7 checks the listed seals, logical campaign identity,
fallback-event parity and the signed A6 admission. An exactly 1% share passes.
The same check precedes final G7 assembly.

```sh
python -m r1.c3.d3.assemble --check-fallbacks --d3b-note "$SIGNED_NOTE" \
  --chunk "$ACCEPTED_CHUNK_1" --chunk "$ACCEPTED_CHUNK_2"
```
