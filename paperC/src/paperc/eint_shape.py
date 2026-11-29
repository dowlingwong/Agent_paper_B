"""Selection rules for the E-INT short Ada shape measurements (R1-PAPERC-EINT-DESIGN-CHECK (2)).

The driver measures reserved peaks; this module turns the sixteen sweep receipts into the
context and allocator cap the brief asks for.  It is deliberately free of CUDA and of target
identifiers so that the arithmetic is unit-testable on a CPU.
"""

from __future__ import annotations

MIB = 1024 * 1024
BASELINE_CONTEXT = 512
B_CONTEXTS = (2048, 1536, 1024)
SWEEP_CONTEXTS = (512, 1024, 1536, 2048)
TARGETS_PER_UPDATE = 8192
SEED = 61005
CAP_18GIB = 19_327_352_832
EXPECTED_PAPER_COMMIT = "18cd410597822759d8e029eb9eec6be353d35549"


def round_up_64mib(value: int) -> int:
    """Round a positive byte count up to the next multiple of 64 MiB."""
    if value <= 0:
        raise ValueError("a positive byte count is required")
    return ((value + 64 * MIB - 1) // (64 * MIB)) * (64 * MIB)


def near_cap_bytes(larger_unpacked_peak: int) -> int:
    """Round 1.05 x the larger unpacked-B reserved peak up to the next 64 MiB."""
    if larger_unpacked_peak <= 0:
        raise ValueError("a positive peak is required")
    return round_up_64mib((105 * larger_unpacked_peak + 99) // 100)


def _check_receipts(receipts: dict[tuple[int, bool, int], dict]) -> None:
    expected = {(context, packed, repeat)
                for context in SWEEP_CONTEXTS for packed in (False, True) for repeat in (1, 2)}
    if set(receipts) != expected:
        missing = sorted(expected - set(receipts))
        extra = sorted(set(receipts) - expected)
        raise ValueError(f"sweep receipts differ from the 16 required shapes; missing={missing} extra={extra}")
    digests, gpu_uuids, briefs, bindings = {}, set(), set(), set()
    for key, receipt in receipts.items():
        if receipt.get("kind") != "sweep":
            raise ValueError(f"{key}: receipt is not a sweep attempt")
        if receipt.get("paper_commit") != EXPECTED_PAPER_COMMIT:
            raise ValueError(f"{key}: receipt is not from the pinned paper commit")
        if int(receipt.get("seed", -1)) != SEED:
            raise ValueError(f"{key}: receipt used the wrong seed")
        if int(receipt.get("updates", -1)) != 2 or int(receipt.get("targets_per_update", -1)) != TARGETS_PER_UPDATE:
            raise ValueError(f"{key}: receipt did not record two 8,192-target updates")
        if int(receipt.get("allocator_cap_bytes", 0)) != CAP_18GIB:
            raise ValueError(f"{key}: receipt was not measured under the 18 GiB cap")
        if receipt.get("status") != "complete":
            raise ValueError(f"{key}: sweep receipt is not complete")
        if int(receipt.get("trained_tokens", -1)) != 2 * TARGETS_PER_UPDATE:
            raise ValueError(f"{key}: sweep receipt did not train two 8,192-target updates")
        steps = receipt.get("steps")
        if not isinstance(steps, list) or len(steps) != 2:
            raise ValueError(f"{key}: sweep receipt lacks two update records")
        step_peaks = []
        for index, step in enumerate(steps, 1):
            if int(step.get("update", 0)) != index:
                raise ValueError(f"{key}: step {index} has the wrong update number")
            if int(step.get("loss_tokens", -1)) != TARGETS_PER_UPDATE:
                raise ValueError(f"{key}: update {index} did not use 8,192 targets")
            if int(step.get("max_rows", 0)) != 4:
                raise ValueError(f"{key}: update {index} did not reach four rows")
            if int(step.get("peak_reserved_bytes", 0)) <= 0:
                raise ValueError(f"{key}: update {index} has no reserved peak")
            digest = step.get("target_sha256")
            if not isinstance(digest, str) or len(digest) != 64:
                raise ValueError(f"{key}: update {index} has no ordered target digest")
            digests.setdefault(index, set()).add(digest)
            step_peaks.append(int(step.get("peak_reserved_bytes", 0)))
        peak = int(receipt.get("whole_process_peak_reserved_bytes", 0))
        if peak <= 0 or peak < max(step_peaks):
            raise ValueError(f"{key}: sweep receipt has no consistent reserved peak")
        gpu = receipt.get("gpu_uuid")
        if not isinstance(gpu, str) or not gpu.startswith("GPU-"):
            raise ValueError(f"{key}: sweep receipt has no GPU UUID")
        gpu_uuids.add(gpu)
        briefs.add(receipt.get("brief_sha256"))
        bindings.add(receipt.get("binding_receipt_sha256"))
    for index, values in digests.items():
        if len(values) != 1:
            raise ValueError(f"update {index} target digest differs across contexts or packing flags")
    if len(gpu_uuids) != 1:
        raise ValueError("sweep receipts were measured on different GPU UUIDs")
    if len(briefs) != 1 or None in briefs:
        raise ValueError("sweep receipts do not share one design brief")
    if len(bindings) != 1 or None in bindings:
        raise ValueError("sweep receipts do not share one staging receipt")


def select_shape(receipts: dict[tuple[int, bool, int], dict]) -> dict:
    """Apply the brief's context/cap rules to the sixteen sweep receipts.

    ``receipts`` is keyed by ``(context, packed, repeat)`` and must hold both repeats of all four
    contexts in packed and unpacked form.  The returned mapping records both the differential
    candidate and the near-cap calibration.  The cap is differential-first: ``common_cap_bytes`` is
    the differential cap when a context separates, and the near-cap value only when no context
    separates and the near-cap conditions hold.
    """
    _check_receipts(receipts)

    def peaks(context: int, packed: bool) -> list[int]:
        return [int(receipts[(context, packed, repeat)]["whole_process_peak_reserved_bytes"])
                for repeat in (1, 2)]

    baseline = peaks(BASELINE_CONTEXT, False)
    contexts = {}
    selected_context = None
    differential_cap = None
    for context in B_CONTEXTS:
        unpacked = peaks(context, False)
        packed = peaks(context, True)
        # The lowest 64 MiB multiple that is at least 64 MiB above every non-unpacked-B peak.
        cap = round_up_64mib(max(baseline + packed) + 64 * MIB)
        # A packing-dependent boundary is only a candidate when the cap is also at least
        # 64 MiB below the smaller unpacked-B peak.
        separates = cap <= min(unpacked) - 64 * MIB
        contexts[context] = {
            "unpacked_peaks_bytes": unpacked,
            "packed_peaks_bytes": packed,
            "differential_cap_bytes": cap,
            "differential_criterion": separates,
        }
        if separates and selected_context is None:
            selected_context = context
            differential_cap = cap
    if selected_context is None:
        selected_context = 2048

    unpacked_b = peaks(selected_context, False)
    packed_b = peaks(selected_context, True)
    calibration = near_cap_bytes(max(unpacked_b))
    fits = all(peak <= calibration for peak in baseline + packed_b)
    near_cap_held = all(peak * 10 >= calibration * 9 for peak in unpacked_b)
    near_cap_ok = bool(fits and near_cap_held)

    # The differential cap is the primary test.  The near-cap is the fallback only when no
    # context produced a separating cap, as the brief says.
    if differential_cap is not None:
        common_cap, basis = differential_cap, "differential cap below the smaller unpacked-B peak"
    elif near_cap_ok:
        common_cap, basis = calibration, "near-cap fallback (no context separated)"
    else:
        common_cap, basis = None, "no valid common cap (no differential, near-cap conditions failed)"

    return {
        "baseline_peaks_bytes": baseline,
        "b_context": selected_context,
        "contexts": contexts,
        "differential_cap_bytes": differential_cap,
        "differential_criterion": differential_cap is not None,
        "near_cap_bytes": calibration,
        "near_cap_fits_baselines_and_packed": fits,
        "near_cap_90_percent_held": near_cap_held,
        "near_cap_ok": near_cap_ok,
        "common_cap_bytes": common_cap,
        "common_cap_basis": basis,
    }
