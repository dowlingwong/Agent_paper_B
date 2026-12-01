# NOTE: this collector appends the running attempt when attempt.json exists; rerun only on a snapshot
# that still matches the audit time, otherwise the finished attempt would be counted twice.
import json, glob, os
R = "/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128"
jobs = []
for p in sorted(glob.glob(R + "/**/job_record.json", recursive=True)):
    d = json.load(open(p))
    jobs.append(dict(
        path=os.path.relpath(p, R), node=d.get("node"), job=d.get("job"), wave=d.get("wave"),
        chunk=d.get("chunk"), attempt=d.get("attempt"),
        started=d.get("started_utc"), finished=d.get("finished_utc"),
        affinity=d.get("host", {}).get("affinity"), lease=d.get("lease"),
        cpu_leases=d.get("cpu_leases"), cgroup=d.get("cgroup", {}).get("cgroup_parent"),
        foreign=d.get("foreign_checks"), gpu=d.get("gpu"), stop=d.get("stop"),
        stop_class=d.get("stop_class"), engine_rc=d.get("engine_rc"),
        status="finished"))
# currently running audits-wave2 chunk-0
rp = R + "/mlgym_houseprice/audits-wave2/chunk-0/attempt-1/attempt.json"
if os.path.exists(rp):
    a = json.load(open(rp))
    jobs.append(dict(path="mlgym_houseprice/audits-wave2/chunk-0/attempt-1", node="mlgym_houseprice",
        job="audits-wave2", wave=2, chunk=0, attempt=a.get("attempt"), started=a.get("started_utc"),
        finished=None, affinity=[0,1,2,3,4,5,6,7],
        lease={"lease": "/home/dowling/r1_locks/gpu0.lock", "pid": a.get("pid")},
        cpu_leases=None, cgroup=None, foreign=None, gpu={"device":"cpu"}, stop=None,
        stop_class=None, engine_rc=None, status="running"))
jobs.sort(key=lambda r: r["started"] or "")
# cpuset check (prerequisite engineering, not a G.5 attempt)
cs = []
for p in sorted(glob.glob("/home/dowling/r1_tracks/t1_tasl/runs/tasl2-cpuset-mlgym_houseprice-20261128/*/attempt-*/job_record.json")):
    d = json.load(open(p)); cs.append(dict(path=p, started=d.get("started_utc"), finished=d.get("finished_utc"),
        affinity=d.get("host",{}).get("affinity"), lease=d.get("lease")))
cs_status = {}
p = "/home/dowling/r1_tracks/t1_tasl/captures/g5_cpuset_check_20261128T001400Z/cpuset_driver.status"
if os.path.exists(p):
    for line in open(p):
        if "=" in line:
            k, v = line.strip().split("=", 1); cs_status[k] = v
# expansion G.1b
exp = []
for p in sorted(glob.glob("/home/dowling/r1_tracks/t1_tasl_x/runs/g1b-x-tasl-20261126-a/**/job_record.json", recursive=True)):
    d = json.load(open(p)); exp.append(dict(path=os.path.relpath(p, "/home/dowling/r1_tracks/t1_tasl_x/runs/g1b-x-tasl-20261126-a"),
        node=d.get("node"), started=d.get("started_utc"), finished=d.get("finished_utc"),
        affinity=d.get("host",{}).get("affinity"), lease=d.get("lease")))
print(json.dumps(dict(root=R, jobs=jobs, cpuset_check=cs, cpuset_status=cs_status, expansion=exp), indent=1))
