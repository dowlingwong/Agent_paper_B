import json, os, sys, threading, time
sys.path.insert(0, os.getcwd())
from pathlib import Path
from r1.c3 import a4_audit_runner as AR
from r1.c3.audit import run_config
tmp = Path(sys.argv[1]); tmp.mkdir(parents=True, exist_ok=True)
H = Path(os.environ["AR_HARNESS_ROOT"])
me, seen, stop = os.getpid(), {}, threading.Event()
def look():
    while not stop.is_set():
        par, cmd = {}, {}
        for p in os.listdir("/proc"):
            if p.isdigit():
                try:
                    r = open(f"/proc/{p}/stat", "rb").read(); par[int(p)] = int(r[r.rindex(b")")+2:].split()[1])
                except OSError: pass
        for p in par:
            q, up = p, []
            while q in par and q != me and q > 1: up.append(q); q = par[q]
            if q == me and p != me:
                try:
                    for t in os.listdir(f"/proc/{p}/task"):
                        s = open(f"/proc/{p}/task/{t}/status").read()
                        c = [l.split()[1] for l in s.splitlines() if l.startswith("Cpus_allowed_list")][0]
                        name = open(f"/proc/{p}/comm").read().strip()
                        seen.setdefault((len(up), name, c), set()).add((p, t))
                except OSError: pass
        time.sleep(0.02)
th = threading.Thread(target=look, daemon=True); th.start()
print("runner may use", sorted(os.sched_getaffinity(0)))
for node, seed in [("digits_mlp", 901), ("tabular_mlp", 902), ("openml_breast_w", 903)]:
    files = {p.name: p.read_text() for p in (H/"nodes"/node).glob("train.py")}
    def fit():
        rows = run_config(node, files, [seed], str(tmp)); return bool(rows[0]["success"])
    t = time.monotonic()
    out = AR._run_fit_in_group(fit, (), {}, 8.0, {k: "1" for k in AR.THREAD_VARS})
    w = time.monotonic() - t
    print(node, out["kind"], "success", out["value"], f"cpu {out['cpu_seconds']:.2f} wall {w:.2f} cpu/wall {out['cpu_seconds']/w:.2f}")
stop.set(); th.join()
for k, v in sorted(seen.items()): print("depth", k[0], k[1], "allowed CPUs", k[2], "threads", len(v))
