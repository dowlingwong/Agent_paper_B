"""§4F busy-probe producer and parser (compute/20261219-75 add. 78, binder wiring). CPU only.

Canned outputs follow the field formats of the 00:52 CET Ada inventory
(``reports/20261220-ada/inventory-0052.txt``); no device is touched.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from r1.c3 import b4f_busy as B
from r1.c3 import b4f_lane as L

SCRIPT = Path(B.__file__).with_name("b4f_busy_probe.sh")
ALL = {  # all eight cards as listed on Ada: index -> (uuid, bus)
    0: ("GPU-9be33fd1-8eeb-497d-772a-87362d6720be", "00000000:01:00.0"),
    1: ("GPU-aa340032-6f94-9783-8f3d-50a15da47a6f", "00000000:21:00.0"),
    2: ("GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154", "00000000:41:00.0"),
    3: ("GPU-5d61f1bc-1a65-f322-6feb-3aeaf6051f94", "00000000:61:00.0"),
    4: ("GPU-379470db-a02e-893a-57a0-71b119173890", "00000000:81:00.0"),
    5: ("GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d", "00000000:A1:00.0"),
    6: ("GPU-3b36edea-1a09-a37e-aa42-8277c7319e77", "00000000:C1:00.0"),
    7: ("GPU-3719bd35-06de-4674-7c7a-e56136fed589", "00000000:E1:00.0"),
}
U = {i: ALL[i][0] for i in ALL}


def output(*, used=None, util=None, apps=(), pids=(), leases=(), gpus=None, tail="END_PROBE",
           drop=None):
    """apps: (index, pid); pids: (index, pid, type)."""
    used = {i: 5 for i in ALL} | dict(used or {})
    util = {i: 0 for i in ALL} | dict(util or {})
    gpus = ALL if gpus is None else gpus
    lines = ["BEGIN_GPUS"]
    lines += [f"{i}, {u}, {b}, {used[i]}, {util[i]}" for i, (u, b) in gpus.items()]
    lines += ["END_GPUS", "BEGIN_APPS"]
    lines += [f"{U[i]}, {pid}" for i, pid in apps]
    lines += ["END_APPS", "BEGIN_PIDS", "", "==============NVSMI LOG==============", "",
              "Driver Version                            : 545.23.08",
              f"Attached GPUs                             : {len(gpus)}"]
    for i, (_u, b) in gpus.items():
        lines.append(f"GPU {b}")
        procs = [(pid, kind) for j, pid, kind in pids if j == i]
        if not procs:
            lines.append("    Processes                             : None")
            continue
        lines.append("    Processes")
        for pid, kind in procs:
            lines += ["        GPU instance ID                   : N/A",
                      "        Compute instance ID               : N/A",
                      f"        Process ID                        : {pid}",
                      f"            Type                          : {kind}",
                      "            Name                          : python",
                      "            Used GPU Memory               : 100 MiB"]
        lines.append("")
    lines += ["END_PIDS", "BEGIN_LEASES", *leases, "END_LEASES"]
    if tail is not None:
        lines.append(tail)
    if drop:
        lines = [ln for ln in lines if ln != drop]
    return ("\n".join(lines) + "\n").encode()


def test_frozen_inventory_matches_the_published_inventory_and_order():
    assert B.FROZEN_ORDER == (U[5], U[6], U[7], U[4])
    for i in (4, 5, 6, 7):
        assert B.FROZEN_INVENTORY[U[i]] == (i, ALL[i][1])
    assert B.IDLE_MEMORY_MIB == 5


def test_all_idle_rows_cover_exactly_the_frozen_set():
    rows = B.parse(output())
    assert set(rows) == set(B.FROZEN_ORDER)
    for u, row in rows.items():
        assert set(row) == {"uuid", "mapping_verified", *L.FIELDS}
        assert row["uuid"] == u and row["mapping_verified"] is True
        assert all(type(row[k]) is int and row[k] == 0 for k in L.FIELDS)
    assert L.choose(list(B.FROZEN_ORDER), rows, None, True) == U[5]


def test_the_0052_situation_selects_card_6():
    # 00:52 CET: 4 and 5 busy (35 % / 90 %, 21135 / 11107 MiB, one process each), 6 and 7 idle.
    rows = B.parse(output(used={4: 21135, 5: 11107}, util={4: 35, 5: 90},
                          apps=[(4, 2263030), (5, 2552655)],
                          pids=[(4, 2263030, "C"), (5, 2552655, "C")]))
    assert rows[U[5]]["processes"] == 1 and rows[U[5]]["contexts"] == 1
    assert rows[U[5]]["excess_memory_bytes"] == (11107 - 5) * B.MIB
    assert L.choose(list(B.FROZEN_ORDER), rows, None, True) == U[6]


@pytest.mark.parametrize("kw,field", [
    ({"apps": [(6, 11)]}, "processes"),
    ({"pids": [(6, 12, "G")]}, "contexts"),
    ({"used": {6: 6}}, "excess_memory_bytes"),
    ({"leases": [f"{U[6]}.d3c-unit"]}, "leases"),
    ({"util": {6: 1}}, "utilization"),
])
def test_each_busy_field_alone_makes_the_card_busy(kw, field):
    rows = B.parse(output(**kw))
    assert rows[U[6]][field] > 0
    assert sum(rows[U[6]][k] > 0 for k in L.FIELDS) >= 1
    bound = U[6]
    assert L._idle(rows[bound], bound) is False


def test_graphics_context_counts_as_process_and_context():
    rows = B.parse(output(pids=[(7, 99, "C+G"), (7, 100, "G")]))
    assert rows[U[7]]["contexts"] == 2 and rows[U[7]]["processes"] == 2


def test_same_pid_in_apps_and_pids_is_one_process():
    rows = B.parse(output(apps=[(7, 50)], pids=[(7, 50, "C")]))
    assert rows[U[7]]["processes"] == 1 and rows[U[7]]["contexts"] == 1


def test_memory_below_baseline_is_not_negative():
    assert B.parse(output(used={6: 0}))[U[6]]["excess_memory_bytes"] == 0


def test_mapping_mismatch_marks_unverified_and_choose_refuses():
    swapped = dict(ALL)
    swapped[5], swapped[6] = (ALL[6][0], ALL[5][1]), (ALL[5][0], ALL[6][1])
    rows = B.parse(output(gpus=swapped))
    assert rows[U[5]]["mapping_verified"] is False
    with pytest.raises(ValueError, match="alias or changed hardware"):
        L.choose(list(B.FROZEN_ORDER), rows, None, True)


@pytest.mark.parametrize("mutate,match", [
    (lambda b: b.replace(b"END_PROBE\n", b""), "truncated"),
    (lambda b: b.replace(b"END_PIDS\n", b""), "not closed"),
    (lambda b: b.replace(b"BEGIN_APPS\n", b""), "missing or out of order"),
    (lambda b: b + b"extra\n", "truncated"),
    (lambda b: b.replace(b", 5, 0\n", b", [N/A], 0\n", 1), "memory.used"),
    (lambda b: b.replace(b"5, 0\nEND_GPUS", b"5, [N/A]\nEND_GPUS"), "utilization"),
    (lambda b: b.replace(b"GPU 00000000:C1:00.0\n", b""), "PIDS blocks missing"),
    (lambda b: b.replace(b"Driver", b"Driv\xe9r", 1), "ASCII"),
])
def test_incomplete_or_inconsistent_output_refuses(mutate, match):
    with pytest.raises(ValueError, match=match):
        B.parse(mutate(output()))


def test_missing_frozen_card_refuses():
    gpus = {i: ALL[i] for i in ALL if i != 7}
    with pytest.raises(ValueError, match="is not listed"):
        B.parse(output(gpus=gpus))


def test_duplicate_gpu_row_refuses():
    raw = output().replace(b"END_GPUS", f"6, {U[6]}, 00000000:C1:00.0, 5, 0\nEND_GPUS".encode())
    with pytest.raises(ValueError, match="duplicate gpu"):
        B.parse(raw)


def test_app_on_unlisted_gpu_refuses():
    raw = output().replace(b"END_APPS", b"GPU-00000000-0000-0000-0000-000000000000, 7\nEND_APPS")
    with pytest.raises(ValueError, match="names no listed gpu"):
        B.parse(raw)


@pytest.mark.parametrize("entry", ["stray", "GPU-00000000-0000-0000-0000-000000000000.x",
                                   f"{U[6]}", f"{U[6]}."])
def test_unknown_lease_registry_entry_refuses(entry):
    with pytest.raises(ValueError, match="lease registry entry"):
        B.parse(output(leases=[entry]))


def test_lease_on_another_card_counts_there_only():
    rows = B.parse(output(leases=[f"{U[0]}.other", f"{U[7]}.d3c"]))
    assert rows[U[7]]["leases"] == 1 and rows[U[6]]["leases"] == 0


def test_script_is_read_only_and_bound_by_digest():
    text = SCRIPT.read_text()
    assert "set -euo pipefail" in text and "/data1/zli538/paperbc_ada_20261219/b4f/leases" in text
    for word in (" rm ", "mkdir", "> ", ">>", "kill", "tmux", "CUDA_VISIBLE_DEVICES", "-pm ", "-r "):
        assert word not in text
    for name in B.SECTIONS:
        assert f"echo BEGIN_{name}" in text and f"echo END_{name}" in text
    assert text.rstrip().endswith("echo END_PROBE")


def test_run_local_refuses_nonzero_exit_and_returns_stdout():
    assert B.run_local(b"echo hello\n") == b"hello\n"
    with pytest.raises(ValueError, match="exited 3"):
        B.run_local(b"exit 3\n")
    with pytest.raises(ValueError, match="did not run"):
        B.run_local(b"sleep 5\n", timeout_s=0.2)


def test_lane_binder_uses_the_pinned_script_and_parser(tmp_path):
    digest = hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
    seen = []

    def execute(script_bytes):
        seen.append(hashlib.sha256(script_bytes).hexdigest())
        return output(used={5: 11107}, util={5: 90}, apps=[(5, 1)], pids=[(5, 1, "C")])

    probe = L.PinnedProbe(SCRIPT, digest, execute, B.parse)
    run_root = tmp_path / "lane"
    run_root.mkdir()
    binder = L.LaneBinder(run_root, list(B.FROZEN_ORDER), lane_id="b4f-lane-test",
                          probe_sha256=digest)
    with binder.locked():
        assert binder.entry(probe) == U[6]
    assert seen == [digest] and binder.bound() == U[6]
    # A producer with the right digest but another parser output shape is refused by the binder.
    bad = L.PinnedProbe(SCRIPT, digest, execute, lambda raw: {U[6]: {}})
    with binder.locked():
        with pytest.raises(ValueError, match="exactly the frozen set"):
            binder.entry(bad)
