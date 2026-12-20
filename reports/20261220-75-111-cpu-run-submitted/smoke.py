"""Tier 1 Mac smoke of the add. 111 derived copy (no Ada, no GPU, temp dirs only).

Extracts the 1efe727b8 bundle, overlays the two derived files, checks derived.manifest, points the derived
_SCRATCH_REGISTRY at a temp registry, then: synthetic producer -> real parse via PinnedProbe; production_binder
(create_root, proof) -> LaneSession.acquire binds the synthetic card, writes marker + lease; a probe while the
lease exists shows leases=1 and drain fields 0; release drops the lease; a second lane's entry then sees idle.
"""
import hashlib, json, sys, tarfile, tempfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r174")
R = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r172")
T = Path(tempfile.mkdtemp(prefix="r174smoke-"))
code = T / "code"
code.mkdir()
with tarfile.open(R / "bundle" / "code.tgz") as tf:
    tf.extractall(code, filter="data")
(code / "r1/c3/b4f_lane_launch.py").write_bytes((W / "b4f_lane_launch.derived.py").read_bytes())
(code / "r1/c3/b4f_busy.py").write_bytes((W / "b4f_busy.derived.py").read_bytes())
bad = [p for h, p in (l.split("  ", 1) for l in (W / "derived.manifest").read_text().splitlines())
       if hashlib.sha256((code / p).read_bytes()).hexdigest() != h]
assert not bad, bad
sys.path.insert(0, str(code))
from r1.c3 import b4f_busy as B, b4f_lane as L, b4f_lane_launch as LL  # noqa: E402

SYN = "GPU-00000000-0000-0000-0000-000000000000"
assert list(B.FROZEN_ORDER) == [SYN] and L._frozen([SYN]) == (SYN,)
assert "scratch-b4f" in str(LL.ADA_ROOT) and "proofcpu02" in str(LL.ADA_ROOT)
reg, lanes = T / "leases", T / "lanes"
reg.mkdir(mode=0o700); lanes.mkdir(mode=0o700)
B._SCRATCH_REGISTRY = str(reg)
out = {}
rows = LL.production_probe()()
out["probe_rows"] = rows
assert rows == {SYN: {"uuid": SYN, "mapping_verified": True, "processes": 0, "contexts": 0,
                      "excess_memory_bytes": 0, "leases": 0, "utilization": 0}}
try:
    B.parse(B.run_local(b"").replace(b"00000000-0000-0000-0000-000000000000", b"scratch-00000000"))
    raise SystemExit("parse accepted GPU-scratch-00000000")
except ValueError as exc:
    out["literal_uuid_refused"] = str(exc)

lane = "proof-cpu-02-t95-injob"
binder = LL.production_binder(lane, lanes_parent=lanes, registry=reg, create_root=True, proof=True)
sess = LL.LaneSession(binder, LL.production_probe(), registry=reg)
u = sess.acquire(lane)
assert u == SYN, u
out["bound"] = binder.bound()
out["lease"] = sorted(p.name for p in reg.iterdir())
out["marker"] = (LL.markers_dir(reg) / lane).read_text()
held = LL.production_probe()()[SYN]
out["row_while_leased"] = held
assert held["leases"] == 1 and not any(held[k] for k in LL.DRAIN_FIELDS)
sess.release(lane)
out["lease_after_release"] = sorted(p.name for p in reg.iterdir())
assert out["lease_after_release"] == []
assert LL.production_probe()()[SYN]["leases"] == 0
# a second first_k lane binds the same synthetic card after the release; the first lane cannot re-enter first_k
b2 = LL.production_binder("proof-cpu-02b", lanes_parent=lanes, registry=reg, create_root=True, proof=True)
with b2.locked():
    out["second_lane_entry"] = b2.entry(LL.production_probe())
print(json.dumps(out, indent=1, sort_keys=True))
print("SMOKE OK", T)
