"""A100-Q rev 2 (compute/20261219-75 add. 139): probe gate, no non-assigned opens, job ads, bound, parser. CPU only."""
from __future__ import annotations

import builtins
import json
import os
import struct

import pytest

from r1.c3 import b4f_a100q_jobs as J
from r1.c3 import b4f_a100q_probe as P

UUID = "GPU-adfd71c5-0000-1111-2222-333344445555"
PCI = "0000:41:00.0"


def _ads(tmp_path, key="a100q-01-entry", assigned="GPU-adfd71c5"):
    job = tmp_path / "job.ad"
    job.write_text(f'GlobalJobId = "schedd#1.0#1"\nPbcKey = "{key}"\nNumJobStarts = 1\nJobCurrentStartDate = 100\n')
    mach = tmp_path / "machine.ad"
    nested = f'[ DevicePciBusId = "{PCI}"; DeviceUuid = "{UUID}"; Capability = 8.0 ]'
    mach.write_text(f'AssignedGPUs = "{assigned}"\nName = "slot1_3@node"\nMachine = "node"\n'
                    f'GPUs_{assigned.replace("-", "_")} = {nested}\n')
    return str(job), str(mach)


def _proc(tmp_path, uuid=UUID, minor=5):
    d = tmp_path / "proc" / "driver" / "nvidia" / "gpus" / PCI.lower()
    d.mkdir(parents=True)
    (d / "information").write_text(f"Model: \t\t NVIDIA A100-PCIE-40GB\nGPU UUID: \t {uuid}\nDevice Minor: \t {minor}\n")
    # a second card's entry exists in procfs; it must never be read
    o = tmp_path / "proc" / "driver" / "nvidia" / "gpus" / "0000:81:00.0"
    o.mkdir(parents=True)
    (o / "information").write_text("GPU UUID: GPU-other\nDevice Minor: 6\n")
    return str(tmp_path / "proc")


def _binding(tmp_path, **kw):
    job, mach = _ads(tmp_path)
    b = P.assigned_from_ads(P.read_ad(job), P.read_ad(mach))
    info = P.proc_gpu_information(b["pci_bus_id"], _proc(tmp_path, **kw))
    b["proc_uuid"], b["device_minor"] = info.get("GPU UUID"), int(info["Device Minor"])
    return b


def test_binding_reads_only_the_assigned_cards_procfs_entry(tmp_path, monkeypatch):
    opened = []
    real_open = builtins.open
    monkeypatch.setattr(builtins, "open", lambda p, *a, **k: (opened.append(str(p)), real_open(p, *a, **k))[1])
    b = _binding(tmp_path)
    assert b["uuid"] == UUID and b["proc_uuid"] == UUID and b["pci_bus_id"] == PCI and b["device_minor"] == 5
    assert b["slot"] == "slot1_3@node" and b["pbc_key"] == "a100q-01-entry"
    assert not any("0000:81:00.0" in p for p in opened)


def _nodes(**minors):
    return {f"nvidia{m}": {"major": 195, "minor": m, "mode": "0o666", "chr": True} for m in minors.values()}


def test_gate_passes_only_when_no_non_assigned_node_is_present(tmp_path):
    b = _binding(tmp_path)
    assert P.gate(b, _nodes(a=5))["verdict"] == "PASS"
    g = P.gate(b, _nodes(a=5, b=6))
    assert g["verdict"] == "HOLD" and g["non_assigned_present"] == ["nvidia6"]


@pytest.mark.parametrize("mut", ["uuid_mismatch", "no_node", "wrong_minor", "no_assigned"])
def test_gate_fails_closed_on_binding_defects(tmp_path, mut):
    b = _binding(tmp_path)
    nodes = _nodes(a=5)
    if mut == "uuid_mismatch":
        b["proc_uuid"] = "GPU-x"
    elif mut == "no_node":
        nodes = {}
    elif mut == "wrong_minor":
        nodes = {"nvidia5": {"major": 195, "minor": 7, "mode": "0o666", "chr": True}}
    else:
        b["assigned_gpus"] = None
    assert P.gate(b, nodes)["verdict"] == "HOLD"


def test_stat_nodes_never_opens_a_device(tmp_path, monkeypatch):
    dev = tmp_path / "dev"
    dev.mkdir()
    for n in ("nvidia5", "nvidia6", "nvidiactl", "nvidia-uvm"):
        (dev / n).write_text("")
    calls = []
    monkeypatch.setattr(builtins, "open", lambda *a, **k: calls.append(a) or (_ for _ in ()).throw(AssertionError))
    monkeypatch.setattr(os, "open", lambda *a, **k: calls.append(a) or (_ for _ in ()).throw(AssertionError))
    nodes = P.stat_nvidia_nodes(str(dev))
    assert sorted(nodes) == ["nvidia5", "nvidia6"] and not calls


def test_run_holds_before_any_gpu_library_when_other_nodes_exist(tmp_path, monkeypatch):
    job, mach = _ads(tmp_path)
    b = _binding(tmp_path / "b") if (tmp_path / "b").mkdir() is None else None
    monkeypatch.setattr(P, "collect_binding", lambda j, m: {**b, "identity": {}})
    monkeypatch.setattr(P, "stat_nvidia_nodes", lambda: _nodes(a=5, b=6))
    monkeypatch.setattr(P, "device_policy", lambda: {"version": 2, "verified": False})
    ran = []
    monkeypatch.setattr(P, "_run", lambda cmd, timeout=30: ran.append(cmd) or {"rc": 0})
    real_import = builtins.__import__
    monkeypatch.setattr(builtins, "__import__", lambda n, *a, **k: (_ for _ in ()).throw(AssertionError(n))
                        if n == "torch" else real_import(n, *a, **k))
    out = tmp_path / "out"
    assert P.run("entry", str(out), job, mach) == 3
    recs = J.load_records((out / "records.jsonl").read_text())
    assert [r["check"] for r in recs] == ["E1", "E4", "G0", "EXIT"] and not ran
    assert J.evaluate("a100q-01-entry", recs, {"NumJobStarts": 1, "RemoteWallClockTime": 40, "RequestGPUs": 1}
                      )["overall"] == "HOLD"


def test_fatbin_parser_lists_elf_sm_versions():
    def entry(kind, sm, payload=b"\0" * 16):
        hdr = struct.pack("<HHIIIIIII", kind, 0x101, 64, len(payload), 0, len(payload), 0, 0, sm)
        return hdr + b"\0" * (64 - len(hdr)) + payload
    body = entry(2, 70) + entry(1, 80) + entry(2, 80) + entry(2, 90)
    fat = struct.pack("<IHHQ", P.FATBIN_MAGIC, 1, 16, len(body)) + body
    assert P.fatbin_sm_versions(b"junk" + fat + b"tail") == [70, 80, 90]
    assert P.fatbin_sm_versions(b"no fatbin here") == []


def test_submit_ads_are_one_start_hold_on_first_eviction_and_image_pinned():
    for key in J.JOBS:
        s = J.render_submit(key)
        assert f"container_image = docker://{J.IMAGE}" in s and "@sha256:" in s
        assert "max_retries = 0" in s and "requirements = (MY.NumJobStarts == 0)" in s
        assert "(JobStatus == 1 && NumJobStarts >= 1)" in s           # first eviction -> hold
        assert "when_to_transfer_output = ON_EXIT_OR_EVICT" in s
        assert f'+PbcKey = "{key}"' in s and "request_gpus = 1" in s
    with pytest.raises(ValueError):
        J.render_submit("a100q-03")


def test_720_bounds_every_billable_phase_and_layers_are_ordered():
    b = J.billable_bound()
    assert b["within"] and b["worst_gpu_s"] == 660 and b["margin_s"] == 60
    assert b["interval_break_even_s"] == 120
    assert not J.billable_bound(periodic_interval_s=121)["within"]


def _good_records(key):
    ident = {"nspid": [42]}
    idle = {"memory": {"stdout": "4, 40464"}, "compute_apps": {"stdout": ""}}
    ctx = {"memory": {"stdout": "70, 40464"}, "compute_apps": {"stdout": "42, 66"}}
    b = {"uuid": UUID, "proc_uuid": UUID, "pbc_key": key, "device_minor": 5, "pci_bus_id": PCI, "identity": ident}
    recs = [{"check": "E1", "binding": b}, {"check": "G0", "verdict": "PASS"},
            {"check": "E6-entry", "reading": idle}, {"check": "E5", "masked_device_count": 1},
            {"check": "E6-context", "reading": ctx}, {"check": "E6-release", "reading": idle},
            {"check": "EXIT", "rc": 0}]
    if key == "a100q-01-entry":
        recs += [{"check": "E2"}, {"check": "E3", "verdict": "PASS"}]
    else:
        recs += [{"check": "V1", "signal": 15, "deadman": False}]
    return recs


def test_evaluate_pass_and_fail_closed():
    hist = {"NumJobStarts": 1, "RemoteWallClockTime": 300, "RequestGPUs": 1}
    assert J.evaluate("a100q-01-entry", _good_records("a100q-01-entry"), hist)["overall"] == "PASS"
    assert J.evaluate("a100q-01-entry", _good_records("a100q-01-entry"), None)["overall"] == "STOP"
    over = dict(hist, RemoteWallClockTime=721)
    assert J.evaluate("a100q-01-entry", _good_records("a100q-01-entry"), over)["overall"] == "STOP"
    foreign = _good_records("a100q-01-entry")
    foreign[4] = {"check": "E6-context", "reading": {"memory": {"stdout": "70, 1"},
                                                     "compute_apps": {"stdout": "42, 66\n977, 512"}}}
    assert J.evaluate("a100q-01-entry", foreign, hist)["overall"] == "STOP"
    vac = _good_records("a100q-02-vacate")
    assert J.evaluate("a100q-02-vacate", vac, dict(hist, JobStatus=5))["overall"] == "PASS"
    assert J.evaluate("a100q-02-vacate", vac, dict(hist, JobStatus=4))["overall"] == "STOP"   # not held


def test_pins_are_stable():
    p1 = J.pins(b"probe", b"jobs")
    assert p1 == J.pins(b"probe", b"jobs") and set(p1["submit_sha256"]) == set(J.JOBS)
    json.dumps(p1)
