import pytest

from paperc import eint_shape as S


def receipt(peak, *, digest="a" * 64, status="complete", gpu="GPU-test", paper=S.EXPECTED_PAPER_COMMIT):
    return {
        "kind": "sweep",
        "paper_commit": paper,
        "seed": S.SEED,
        "updates": 2,
        "targets_per_update": S.TARGETS_PER_UPDATE,
        "allocator_cap_bytes": S.CAP_18GIB,
        "gpu_uuid": gpu,
        "status": status,
        "brief_sha256": "c" * 64,
        "binding_receipt_sha256": "d" * 64,
        "trained_tokens": 2 * S.TARGETS_PER_UPDATE,
        "whole_process_peak_reserved_bytes": peak,
        "steps": [
            {"update": 1, "loss_tokens": S.TARGETS_PER_UPDATE, "max_rows": 4, "target_sha256": digest,
             "peak_reserved_bytes": peak},
            {"update": 2, "loss_tokens": S.TARGETS_PER_UPDATE, "max_rows": 4, "target_sha256": digest,
             "peak_reserved_bytes": peak},
        ],
    }


def sweep(*, packed_2048=1100, unpacked_2048=2000, digest="a" * 64, fixed=None):
    receipts = {}
    for context in S.SWEEP_CONTEXTS:
        for packed in (False, True):
            for repeat in (1, 2):
                if fixed is not None:
                    peak = fixed
                elif context == 2048:
                    peak = (packed_2048 if packed else unpacked_2048) * S.MIB
                else:
                    peak = (1000 if context == 512 else 1200) * S.MIB
                receipts[(context, packed, repeat)] = receipt(peak, digest=digest)
    return receipts


def set_peak(receipt, peak):
    receipt["whole_process_peak_reserved_bytes"] = peak
    for step in receipt["steps"]:
        step["peak_reserved_bytes"] = peak


def test_round_up_64mib_and_prior_fallback():
    assert S.round_up_64mib(1) == 64 * S.MIB
    assert S.round_up_64mib(64 * S.MIB) == 64 * S.MIB
    assert S.round_up_64mib(64 * S.MIB + 1) == 128 * S.MIB
    assert S.near_cap_bytes(3_296_722_944) == 3_489_660_928


def test_differential_candidate_is_the_common_cap():
    selected = S.select_shape(sweep())
    assert selected["b_context"] == 2048
    assert selected["differential_criterion"] is True
    assert selected["differential_cap_bytes"] == 1216 * S.MIB
    assert selected["near_cap_bytes"] == 2112 * S.MIB
    assert selected["common_cap_bytes"] == 1216 * S.MIB
    assert "differential" in selected["common_cap_basis"]


def test_no_separation_falls_back_to_near_cap():
    selected = S.select_shape(sweep(packed_2048=2000, unpacked_2048=2000))
    assert selected["b_context"] == 2048
    assert selected["differential_criterion"] is False
    assert selected["differential_cap_bytes"] is None
    assert selected["common_cap_bytes"] == 2112 * S.MIB
    assert "near-cap" in selected["common_cap_basis"]


def test_1536_is_used_when_2048_does_not_separate():
    receipts = sweep(packed_2048=2000, unpacked_2048=2000)
    for repeat in (1, 2):
        receipts[(1536, True, repeat)] = receipt(1100 * S.MIB)
        receipts[(1536, False, repeat)] = receipt(2000 * S.MIB)
    selected = S.select_shape(receipts)
    assert selected["b_context"] == 1536
    assert selected["differential_criterion"] is True
    assert selected["common_cap_bytes"] == 1216 * S.MIB


def test_near_cap_requires_each_unpacked_peak_at_90_percent():
    receipts = sweep(unpacked_2048=2000)
    set_peak(receipts[(2048, False, 2)], 1899 * S.MIB)
    selected = S.select_shape(receipts)
    assert selected["near_cap_bytes"] == 2112 * S.MIB
    assert selected["near_cap_90_percent_held"] is False
    assert selected["near_cap_ok"] is False
    # A valid differential cap remains the common cap even when the near-cap fails.
    assert selected["differential_criterion"] is True
    assert selected["common_cap_bytes"] == 1216 * S.MIB


def test_no_differential_and_failed_near_cap_has_no_common_cap():
    receipts = sweep(packed_2048=2000, unpacked_2048=2000)
    set_peak(receipts[(2048, False, 2)], 1899 * S.MIB)
    selected = S.select_shape(receipts)
    assert selected["differential_criterion"] is False
    assert selected["near_cap_ok"] is False
    assert selected["common_cap_bytes"] is None


def test_different_target_digest_is_refused():
    receipts = sweep()
    receipts[(1024, True, 2)]["steps"][1]["target_sha256"] = "b" * 64
    with pytest.raises(ValueError, match="target digest differs"):
        S.select_shape(receipts)


def test_wrong_update_number_is_refused():
    receipts = sweep()
    receipts[(1536, False, 2)]["steps"][1]["update"] = 1
    with pytest.raises(ValueError, match="wrong update number"):
        S.select_shape(receipts)


def test_zero_step_peak_is_refused():
    receipts = sweep()
    set_peak(receipts[(1536, False, 2)], 0)
    receipts[(1536, False, 2)]["whole_process_peak_reserved_bytes"] = 1200 * S.MIB
    with pytest.raises(ValueError, match="no reserved peak"):
        S.select_shape(receipts)


def test_missing_shape_is_refused():
    receipts = sweep()
    del receipts[(1536, False, 1)]
    with pytest.raises(ValueError, match="16 required shapes"):
        S.select_shape(receipts)


def test_incomplete_receipt_is_refused():
    receipts = sweep()
    receipts[(2048, True, 1)] = receipt(1100 * S.MIB, status="out_of_memory")
    with pytest.raises(ValueError, match="not complete"):
        S.select_shape(receipts)


def test_wrong_paper_commit_is_refused():
    receipts = sweep()
    receipts[(2048, True, 1)] = receipt(1100 * S.MIB, paper="0" * 40)
    with pytest.raises(ValueError, match="pinned paper commit"):
        S.select_shape(receipts)


def test_receipts_from_different_gpus_are_refused():
    receipts = sweep()
    receipts[(2048, True, 1)] = receipt(1100 * S.MIB, gpu="GPU-other")
    with pytest.raises(ValueError, match="different GPU UUIDs"):
        S.select_shape(receipts)
