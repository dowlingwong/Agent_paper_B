"""Synthetic tests for §4A donor-bank support counts and X availability (local/20261216-07)."""
import pytest

from r1.c3 import a4_donor_support as a4


def _row(task, parent, mode, cls, half, pid=None):
    rem = 15 if half == "11-20" else 5
    return {"proposal_id": pid or f"p_{task}_{parent}_{mode}_{cls}_{half}",
            "task": task, "parent": parent, "memory_mode": mode, "edit_class": cls,
            "worker_half": half, "proposer_revision": a4.PROPOSER_REVISION,
            "decoding": a4.DECODING, "remaining_workers": rem, "table_budget_index": 2}


def test_planted_zero_cells_and_holdout_counts():
    rows = [_row("digits_mlp", f"d{i}", "append_only_summary", "local", "11-20")
            for i in (1, 2)]
    fine = a4.cell_summary(rows, collapse_worker_half=False)
    assert len(fine["cells"]) == 56  # 7 tasks x 2 modes x 2 classes x 2 halves, zeros included
    key = f"digits_mlp|{a4.PROPOSER_REVISION}|{a4.DECODING}|append_only_summary|local|11-20"
    assert fine["cells"][key]["rows"] == 2 and fine["cells"][key]["distinct_parents"] == 2
    zero = f"digits_mlp|{a4.PROPOSER_REVISION}|{a4.DECODING}|append_only_summary|local|1-10"
    assert fine["cells"][zero]["rows"] == 0 and fine["cells"][zero]["distinct_parents"] == 0
    hold = a4.holdout_check(rows)
    assert hold["ok"] is False
    assert all(f["remaining_donor_parents"] == 1 for f in hold["failures"])
    rows.append(_row("digits_mlp", "d3", "append_only_summary", "local", "11-20"))
    hold3 = a4.holdout_check(rows)
    assert hold3["ok"] is True and hold3["min_remaining_parents"] == 2
    assert len(a4.cell_summary(rows, collapse_worker_half=True)["cells"]) == 28


def test_parent_shared_by_both_modes_removed_for_holdout():
    p = "digits_mlp__p"
    rows = []
    for parent in (p, "q", "r"):
        rows.append(_row("openml_sonar", parent, "append_only_summary", "local", "11-20"))
    for parent in (p, "s", "t"):
        rows.append(_row("openml_sonar", parent, "none", "local", "11-20"))
    fine = a4.holdout_check(rows)
    assert fine["ok"] is True
    # shared parent P appears in both mode cells; removing P removes both modes' rows at once
    assert fine["held_out_lookups_checked"] == 6  # P: 2 modes; q,r,s,t: 1 mode each
    # mode-none cell has only P,S when T is removed from that cell
    rows2 = [r for r in rows if not (r["memory_mode"] == "none" and r["parent"] == "t")]
    rows2.append(_row("openml_sonar", "t", "append_only_summary", "local", "11-20"))
    bad = a4.holdout_check(rows2)
    assert bad["ok"] is False
    failures = {f["cell"][3] for f in bad["failures"]}
    assert failures == {"none"}
    # the shared parent has descendants in both modes; count its rows in both cells
    cells = a4.cell_summary(rows)["cells"]
    for mode in ("append_only_summary", "none"):
        key = f"openml_sonar|{a4.PROPOSER_REVISION}|{a4.DECODING}|{mode}|local|11-20"
        assert cells[key]["rows_by_parent"][p] == 1


def test_live_cells_rule_zero_cells_and_collapse_branch():
    # Cover every legal live cell with two parents; structural MLP is illegal and ignored.
    rows = []
    for task in a4.PRIMARY_TASKS:
        for cls in a4.live_edit_classes()[task]:
            for half in ("1-10", "11-20"):
                for i in (1, 2):
                    rows.append(_row(task, f"{task}__p{i}", "append_only_summary", cls, half))
    live = a4.live_cells_report(rows)
    assert live["ok"] is True
    assert len(live["cells"]) == 24  # (5 openml x 2 classes + 2 mlp x 1) x 2 halves
    # remove one parent from one cell -> planted zero/undercovered live cell
    rows_bad = [r for r in rows if not (r["task"] == "digits_mlp" and r["edit_class"] == "local"
                                        and r["worker_half"] == "11-20" and r["parent"].endswith("p2"))]
    bad = a4.live_cells_report(rows_bad)
    assert bad["ok"] is False and len(bad["empty_or_undercovered"]) == 1
    report = [c for c in bad["cells"] if c["task"] == "digits_mlp" and c["worker_half"] == "11-20"][0]
    assert report["distinct_parents"] == 1
    # collapse can only merge cells: fine fail with two parents per half, collapsed pass with four
    rows_half = []
    for half, parents in (("11-20", ("a", "b")), ("1-10", ("c", "d"))):
        for parent in parents:
            rows_half.append(_row("digits_mlp", parent, "append_only_summary", "local", half))
    f = a4.holdout_check(rows_half, collapse_worker_half=False)
    c = a4.holdout_check(rows_half, collapse_worker_half=True)
    assert f["ok"] is False and c["ok"] is True
    assert a4.choose_branch({"holdout_ok": False, "live_ok": True},
                            {"holdout_ok": True, "live_ok": True})["map"] == "collapsed"
    # a bound that passes before and fails after collapse still keeps the fine map
    assert a4.choose_branch({"holdout_ok": True, "live_ok": True},
                            {"holdout_ok": False, "live_ok": False})["map"] == "fine"
    assert a4.choose_branch({"holdout_ok": False, "live_ok": False},
                            {"holdout_ok": False, "live_ok": False})["map"] == "omit_M"


def test_derive_donor_row_uses_actual_charge_feature_and_rejects_noninteger():
    table = {"proposal_id": "p1", "node": "digits_mlp", "instance": "digits_mlp__s1",
             "source": "c3_20261119T000000Z_append_only_summary",
             "memory_mode": "append_only_summary", "edit_kind": "local",
             "edit": {"symbol": "HIDDEN_UNITS"}, "features": {"budget_frac_left": 0.75},
             "budget_index": 6}
    target = {"proposal_id": "p1", "node": "digits_mlp", "instance": "digits_mlp__s1"}
    row = a4.derive_donor_row(table, target)
    assert row["remaining_workers"] == 15 and row["worker_half"] == "11-20"
    assert row["edit_class"] == "local"
    table["features"]["budget_frac_left"] = 0.73
    with pytest.raises(a4.DonorSupportError):
        a4.derive_donor_row(table, target)
    table["features"]["budget_frac_left"] = 0.0
    with pytest.raises(a4.DonorSupportError):
        a4.derive_donor_row(table, target)


def test_x_availability_reduced_and_full_choice_are_availability_only():
    inputs, targets, table = [], [], {}
    state = ("Node: digits_mlp\nMetric: val_score\nMemory: append_only_summary\n"
             "Budget: trial 4; worker runs used 1 of 20\n"
             "Incumbent metric: 0.80; recorded gain since the first valid trial: z = +0.10\n"
             "History (oldest first):\n"
             "t1: HIDDEN_UNITS 64 -> 128; kept, z +1.00\n"
             "t2: ALPHA 0.0001 -> 0.0002; skipped\n"
             "t3: BATCH_SIZE 64 -> 128; discarded, z -0.50\n")
    for i in range(757):
        pid = f"p{i:04d}"
        inputs.append({"proposal_id": pid, "node": "digits_mlp", "instance": "digits_mlp__s1",
                       "prompt": {"state": state, "proposal": "proposal", "question": "question",
                                  "options": ["0", "1"]}})
        targets.append({"proposal_id": pid, "node": "digits_mlp", "instance": "digits_mlp__s1"})
        table[pid] = {"proposal_id": pid, "budget_index": 4, "features": {"budget_frac_left": 0.95}}
    reduced = a4.x_availability(inputs, targets, table)
    assert reduced["x_mode_decision"] == "reduced"
    assert reduced["masked_dropped_available_rows"] == 0
    assert reduced["fields"]["masked_dropped_lines"]["missing_expected"] == 757
    assert reduced["fields"]["remaining_worker_credits"]["available"] == 757
    assert reduced["fields"]["previous_keeps"]["available"] == 757
    assert reduced["fields"]["trials_since_last_keep"]["available"] == 757
    assert reduced["fields"]["recent_increment_1"]["available"] == 757
    assert reduced["fields"]["recent_increment_2"]["available"] == 757
    assert reduced["fields"]["recent_increment_3"]["missing_expected"] == 757
    assert reduced["reduced_required_unexpected_missing"] == 0
    full = a4.x_availability(inputs, targets, table,
                             masked_dropped_counts={r["proposal_id"]: 0 for r in inputs})
    assert full["x_mode_decision"] == "full"
    assert full["full_X_available"] is True
    assert full["fields"]["masked_dropped_lines"]["available"] == 757


def test_roster_manifest_missing_only_exclusions_is_recorded_not_synthesized(tmp_path):
    roster = tmp_path / "roster"
    roster.mkdir()
    files = {}
    for name in ("train.inputs.jsonl", "train.targets.jsonl", "dev.inputs.jsonl", "dev.targets.jsonl"):
        (roster / name).write_text("{}\n")
        files[name] = a4.sha256_file(roster / name)
    files["exclusions.jsonl"] = "c" * 64
    status = a4._verify_roster_files(roster, files)
    assert status["exclusions.jsonl"] == {"status": "missing_recorded", "manifest_sha256": "c" * 64}
    assert all(status[n]["status"] == "present_verified" for n in files if n != "exclusions.jsonl")
    assert not (roster / "exclusions.jsonl").exists()
    # a missing mandatory collection file still refuses
    files["manifest.json"] = "d" * 64
    with pytest.raises(a4.DonorSupportError):
        a4._verify_roster_files(roster, files)
    # altered present file refuses
    (roster / "dev.inputs.jsonl").write_text("changed\n")
    with pytest.raises(a4.DonorSupportError):
        a4._verify_roster_files(roster, {k: v for k, v in files.items() if k != "manifest.json"})
