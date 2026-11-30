# D.3b G9 sidecar desk checks

Engineering check for `local/20261130-11`, published base
`8af98215ef10558d3aef944ba84ffe71ff260fa3`.
Frozen D.3 rev 7 SHA-256
`259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`
and the [unsigned D.3b note](../authorizations/D3B_AUTHORIZATION_DRAFT_20261130.md)
are the scope. The published G9 client is the candidate for A5 and, if admitted,
A6. This check uses published code and synthetic rows.

## Desk findings

| Check | Result at this base |
|---|---|
| Client path | `d3_sidecar_failures/v2` sends one loopback request and logs progress until the socket first becomes readable. Transport exceptions raise `SidecarLost`. A non-200 response, invalid JSON, absent string digest or missing or nonnumeric bins on a matched digest uses the fallback and records `prior_unavailable`. A 200 JSON object with a different string digest raises `SidecarPinMismatch` before bin validation. Sidecar calls add zero LLM calls. |
| Client gaps | A partial HTTP response can stall in header or body reads after the progress loop ends. A matching-digest reply with 12 finite but invalid probabilities, such as a vector with sum 6, reaches `Forecast` validation outside the fallback handler and raises `ValueError`. Resolve both behaviors in the reviewed deployment path under the signed transport conditions. |
| Stage accounting | `fallback_stop` counts E1 and fresh E2 forecasts and their fallback events. Reusing the E1 forecast at E2 adds no forecast. The caller must supply A5/A6 events only, excluding infrastructure-lost attempts. It passes at exactly 1%. A rate above 1% triggers the signed STOP. |
| A5 integration | **STOP before a real-loader smoke.** `D3SidecarRuleController._fill` delegates to `RuleController._fill`. Its `proposal_row` has node, features and optional edit only. `D3SidecarPrior` sends a prompt only if supplied. The real `TorchLoraLoader` requires `row["prompt"]` with nonempty state and proposal and returns an error without it. G9's fake loader ignores the prompt. The existing Track P loader applies softmax to raw belief logits and has no binding or application of the frozen calibration. The current client and loader therefore do not form the frozen A5 path without a reviewed wrapper. |
| Frozen pins and health | `Pin.verify` hashes the named files. `Pin.digest` covers the base identifier and named file hashes. HTTP `/health` returns status, version and digest. The published model-pin writer names adapter, heads and manifest. That pin and health response alone leave the model configuration, served base bytes, calibration and same-job endpoint ownership unproven. |
| §13 item 16 | Open. The G9 resolver refuses its default. The candidate v1 image needs the import and pinned-loader checks. Track P v2.2 has reviewed build, I2 PASS `759993`, I3 PASS `759994`, staged H200 smoke PASS `759997` and E0 PASS `760000`. These are prior image results. The required D.3b same-job runtime and sidecar pairing on Ada still need their own observed result. |

Reproduce the A5 input boundary with the pinned repository and a synthetic row.
The model stub raises if the loader advances to an actual forward call.

```bash
python -B - <<'PY'
import json

from r1.c3.d3_sidecar import _body
from r1.c3.prior_model import proposal_row
from r1.c3.serve import Pin, TorchLoraLoader

class StubModel:
    def load(self, _):
        return None

    def eval(self):
        return None

    def __call__(self, _):
        raise AssertionError("there must be no forward for a row without its prompt")

raw = _body(proposal_row("digits_mlp", {"budget_index": 3.0}, {"key": "lr"}))
row = json.loads(raw)["row"]
assert "prompt" not in row
pin = Pin("A5", "synthetic@0", {
    "adapter": {"path": "synthetic/adapter"},
    "head": {"path": "synthetic/head"},
    "manifest": {"path": "synthetic/manifest"},
}, {"base_path": "synthetic"})
predict = TorchLoraLoader(lambda spec: StubModel()).load(pin)
try:
    predict(row)
except ValueError as exc:
    assert "serialised view" in str(exc), exc
    print("The existing D.3b forecast row is refused by the Track P loader")
else:
    raise AssertionError("missing prompt was accepted")
PY
```

Review anchors:

| Path | SHA-256 |
|---|---|
| `r1/c3/d3_sidecar.py` | `188bfd6ff9ad189a9807bb7df84362531117bb6fbf4c827c9c28963dffa0911c` |
| `r1/c3/control.py` | `1a5338205b18c54cc9ca824220a262ba50b35354d5f02bc53886ca7ca8b5d782` |
| `r1/c3/prior_model.py` | `4418c08343f573262c052876af62c23a4fdb6d1638e93ae33fd0435d07c01fc9` |
| `r1/c3/serve.py` | `be6055b3d5d777ff00304e868ee263571d3d286d014b2956d373155cfab00295` |
| `r1/c3/train/serialize.py` | `abc36d9f9d31e34e367ef16e357865e4a36c4131dced09e63a8ddc1a439f4d1f` |
| `r1/tests/test_d3_sidecar.py` | `4ead49407dbcc37a741fb9fa8683859557a2dec3ed9f4c5b70c2174a3912be9b` |
| `r1/tests/test_trackp_sidecar_loader.py` | `bcb4b1fa4cb7a363d4f185641322befb021bf8317303e8afafd272b465fbadae` |

## Acceptance for the still-pending deployment

1. **Local implementation and independent review.** Bind the frozen A3
   checkpoint and temperature and A5 tokenizer, exact base, adapter, heads,
   manifest and calibration. Verify hashes against the arms-frozen record. Wire
   the approved causal serialized view through A5 E1 and E2 re-forecasts with the
   same tokenization and truncation contract as SFT. Confirm the forecast
   applies the frozen calibrator once in the declared bin order and matches an
   independently loaded calibrated prediction on a synthetic view. Exercise
   no-op/duplicate handling and both E1 forecast reuse and E2 re-forecast.
   Verify attributable progress on a partial reply and the disposition of an
   invalid probability vector. Demonstrate zero sidecar LLM calls and verify the precise 1% fallback
   boundary, excluding infrastructure loss. Integrate with the learned G1
   wrapper, G7 outcome builder and rev 7 seed namespace check.
2. **Compute route checks after dispatch.** For §13 item 16, record the v1
   candidate `ghcr.io/dowlingwong/r1-htc-gpu@sha256:69b06b35f093b4064525efa6fbd8bda48253f56f3b81baab6f21b7c93cc05296`
   and the reviewed Track P v2.2 GPU candidate
   `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`.
   Compare the actual loader stacks and deployment options on the rev 7 Ada
   direct route, with proposer GGUF, binary, shim and server arguments exactly
   pinned. HTCondor co-residence remains an unverified historical candidate in
   §13. Using it in place of the Ada route requires the applicable author
   decision. Preserve the Track P I2/I3 and H200 smoke as provenance.
3. **Compute label-free same-job smoke after wrapper review.** Bind the
   sidecar and proposer to the same job and published Ada device lease, using
   separate loopback endpoints and a job-owned process identity. Verify each
   endpoint belongs to that job, and check the sidecar `/health` status and
   expected digest before forecasting. Check startup, first/last health,
   injected delay, error, process loss and wrong digest. Compare the A5
   calibrated synthetic forecast to the offline reference, verify A3 frozen
   prediction compatibility, and record runtime, peak GPU memory, device UUID,
   co-tenancy, exit, compute time and forecast accounting. A health or forecast
   digest mismatch is a protocol STOP. Apply the transport failure disposition
   only once the author has settled it. No D.3 code may use a T1 label, test
   label or evaluation value.
4. **Author and coordinator.** Resolve §13 item 16 and reconcile rev 7 §6's
   broad fallback wording with the candidate transport behavior, without
   changing §10's threshold. Bind the accepted host smoke, code, artifacts,
   D.3a basis and arms-frozen record in the final D.3b note. Set A6 admission
   before launch. A3/A5 follow their signed conditions after freeze independent
   of the gate verdict. A6 requires its separate gate and freeze conditions.

The A3 environment attestation proceeds independently under
[the CPU handoff](A3_T1_ENVIRONMENT_BINDING_20261130.md).
