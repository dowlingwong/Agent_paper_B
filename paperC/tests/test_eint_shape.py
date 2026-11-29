import pytest

from paperc import eint_shape as S


def receipt(peak, *, digest="a" * 64, status="complete"):
    return {
        "status": status,
        "trained_tokens": 2 * S.TARGETS_PER_UPDATE,
        "whole_process_peak_reserved_bytes": peak,
        "steps": [
            {"loss_tokens": S.TARGETS_PER_UPDATE, "max_rows": 4, "target_sha256": digest},
            {"loss_tokens": S.TARGETS_PER_UPDATE, "max_rows": 4, "target_sha256": digest},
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


def test_round_up_64mib_and_prior_fallback():
    assert S.round_up_64mib(1) == 64 * S.MIB
    assert S.round_up_64mib(64 * S.MIB) == 64 * S.MIB
    assert S.round_up_64mib(64 * S.MIB + 1) == 128 * S.MIB
    assert S.near_cap_bytes(3_296_722_944) == 3_489_660_928


def test_differential_candidate_selects_2048_and_near_cap():
    selected = S.select_shape(sweep())
    assert selected["b_context"] == 2048
    assert selected["differential_criterion"] is True
    assert selected["differential_cap_bytes"] == 1216 * S.MIB
    assert selected["near_cap_bytes"] == 2112 * S.MIB
    assert selected["common_cap_bytes"] == 2112 * S.MIB
    assert selected["near_cap_ok"] is True


def test_no_separation_falls_back_to_2048():
    selected = S.select_shape(sweep(packed_2048=2000, unpacked_2048=2000))
    assert selected["b_context"] == 2048
    assert selected["differential_criterion"] is False
    assert selected["differential_cap_bytes"] is None
    assert selected["common_cap_bytes"] == 2112 * S.MIB


def test_near_cap_requires_each_unpacked_peak_at_90_percent():
    receipts = sweep(unpacked_2048=2000)
    receipts[(2048, False, 2)]["whole_process_peak_reserved_bytes"] = 1899 * S.MIB
    selected = S.select_shape(receipts)
    assert selected["near_cap_bytes"] == 2112 * S.MIB
    assert selected["near_cap_90_percent_held"] is False
    assert selected["near_cap_ok"] is False
    assert selected["common_cap_bytes"] is None


def test_different_target_digest_is_refused():
    receipts = sweep()
    receipts[(1024, True, 2)]["steps"][1]["target_sha256"] = "b" * 64
    with pytest.raises(ValueError, match="target digest differs"):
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
