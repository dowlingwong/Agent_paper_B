#!/usr/bin/env python3
"""One HTCondor lane for the R1 stages, on deepthought: prepare, submit, watch, collect.

All state of a stage is in ~/r1_htc_lane/<stage id>. The place is fixed on purpose: a
second ledger for the same stage would allow a second submission of its roots.
Per root: job.sub, intent.json (reservation and intention), cluster.json, analysis.txt,
receipt/ (returned by the job) and end.json (seconds used). Records are written once.
Exit codes: 0 fine, 1 needs attention, 2 refused, 3 another pass holds the lock.
"""
import argparse
import contextlib
import fcntl
import glob
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import htc_job  # noqa: E402

POOLS = ("c03-001-140.gridka.de", "f03-001-140-e.gridka.de")
MAX_DISK_KB = 35000000
TAIL = 600          # seconds of the walltime kept for packing and return
IDLE_LIMIT = 600    # seconds idle before the analysis
LEFT_LIMIT = 3600   # seconds without an end in the history before somebody has to look
NO_ANALYSIS = "failed, no refill, the next pass tries again"
NUMBERS = ("gpu_seconds_per_root", "cpu_seconds_per_root", "gpu_seconds_cap",
           "cpu_seconds_cap", "walltime_seconds", "request_cpus",
           "request_memory_mb", "request_disk_kb")
TEXTS = ("stage_id", "archive", "archive_sha256", "image", "pool")
LISTS = ("gpu_device_names", "roots")
# Ends that stop the lane only when two neighbours in the roster have one.
MILD = ("complete", "command_failed", "time_limit", "failed", "evicted", "never_submitted")
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")
PATH = re.compile(r"/[A-Za-z0-9._/+@=-]+")
IMAGE = re.compile(r"docker://[A-Za-z0-9][A-Za-z0-9._/:-]*@sha256:[0-9a-f]{64}")
DEVICE = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._-]*")
HOST = re.compile(r"[A-Za-z0-9][A-Za-z0-9.-]*")
STATES = {1: "idle", 2: "running", 3: "removed", 4: "completed", 5: "held",
          6: "transferring output", 7: "suspended"}
QUEUE_FIELDS = ("ClusterId,ProcId,JobStatus,EnteredCurrentStatus,QDate,NumJobStarts,"
                "HoldReason,HoldReasonCode,HoldReasonSubCode,R1LaneKey")
HISTORY_FIELDS = ("ClusterId,ProcId,JobStatus,ExitCode,RemoteWallClockTime,"
                  "CumulativeRemoteUserCpu,CumulativeRemoteSysCpu,RemoteUserCpu,"
                  "RemoteSysCpu,NumJobStarts,RemoveReason,LastRemoteHost,R1LaneKey")


class Refusal(Exception):
    pass


class Busy(Exception):
    pass


ERRORS = (Refusal, htc_job.Refused, OSError, ValueError, KeyError,
          subprocess.SubprocessError, tarfile.TarError)


def need(ok, text):
    if not ok:
        raise Refusal(text)


def run(words, **options):
    return subprocess.run(words, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, universal_newlines=True, **options)


def sync_folder(folder):
    handle = os.open(folder, os.O_RDONLY)
    try:
        os.fsync(handle)
    finally:
        os.close(handle)


def write_once(path, record):
    """Durable and exclusive: the complete record or no file, and never a second one."""
    text = record if isinstance(record, str) else json.dumps(record, indent=1, sort_keys=True)
    part = "%s.%d.part" % (path, os.getpid())
    with open(part, "w") as handle:
        handle.write(text + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    try:
        os.link(part, path)  # raises FileExistsError if the record exists
    finally:
        os.unlink(part)
    sync_folder(os.path.dirname(path))


# ---------------------------------------------------------------- prepare

def lanes():
    return os.path.join(os.path.expanduser("~"), "r1_htc_lane")


def check_path(path):
    """Return the real path. Refuse /work and /ceph, also behind a symbolic link."""
    bad = {b for f in htc_job.FORBIDDEN for b in (f, os.path.realpath(f))}
    for form in (os.path.abspath(path), os.path.realpath(path)):
        form = "/" + form.lstrip("/")  # abspath keeps a leading "//"
        need(not any(form == b or form.startswith(b + "/") for b in bad),
             "transfer path is below /work or /ceph: %s" % form)
        need(PATH.fullmatch(form), "path has a character not allowed here: %s" % form)
    return form


def gpu_class(name):
    """The name without vendor words. PCIE and SXM, 40GB and 80GB are different classes."""
    return " ".join(w for w in name.upper().split() if w not in ("NVIDIA", "TESLA"))


def check_stage(stage):
    need(isinstance(stage, dict), "stage file is not a JSON object")
    names = set(NUMBERS + TEXTS + LISTS)
    given = set(stage) - {"machines"}
    need(given == names, "stage fields missing or unknown: %s" % sorted(names ^ given))
    for name in NUMBERS:
        need(type(stage[name]) is int and stage[name] > 0, name + " is not a positive integer")
    for name in TEXTS:
        need(isinstance(stage[name], str), name + " is not a text")
    machines = stage.get("machines", [])
    for name, values in [(n, stage[n]) for n in LISTS] + [("machines", machines)]:
        need(isinstance(values, list) and all(isinstance(v, str) for v in values)
             and len(set(values)) == len(values), name + " is not a list of different texts")
    need(stage["roots"] and stage["gpu_device_names"], "roots or gpu_device_names is empty")
    for value in [stage["stage_id"]] + stage["roots"]:
        need(ID.fullmatch(value), "id not allowed: %r" % value)

    need("deepthought2" not in json.dumps(stage).lower(), "the host deepthought2 is excluded")
    for name in stage["gpu_device_names"]:
        need(DEVICE.fullmatch(name), "device name not allowed: %r" % name)
        need("L40S" not in name.upper(), "the L40S of deepthought2 is excluded")
    need(len({gpu_class(n) for n in stage["gpu_device_names"]}) == 1,
         "a stage has one GPU class, not several")
    need(all(HOST.fullmatch(m) for m in machines), "machines needs plain host names")
    need(stage["pool"] in POOLS, "pool is not one of %s" % (POOLS,))
    need(IMAGE.fullmatch(stage["image"]), "image has no sha256 digest")
    need(re.fullmatch(r"[0-9a-f]{64}", stage["archive_sha256"]), "archive_sha256 is not a sha256")
    need(stage["request_disk_kb"] <= MAX_DISK_KB, "request_disk is above %d KB" % MAX_DISK_KB)

    wall, count = stage["walltime_seconds"], len(stage["roots"])
    need(wall >= 2 * TAIL, "walltime is below %d seconds" % (2 * TAIL))
    need(stage["gpu_seconds_per_root"] >= wall, "GPU reservation is below the walltime")
    need(stage["cpu_seconds_per_root"] >= wall * stage["request_cpus"],
         "CPU reservation is below walltime x request_cpus")
    need(count * stage["gpu_seconds_per_root"] <= stage["gpu_seconds_cap"],
         "reservations are above the GPU cap of the stage")
    need(count * stage["cpu_seconds_per_root"] <= stage["cpu_seconds_cap"],
         "reservations are above the CPU cap of the stage")


def one_of(field, values):
    return "(" + " || ".join('TARGET.%s =?= "%s"' % (field, v) for v in values) + ")"


def describe(stage, root, home):
    wall = stage["walltime_seconds"]
    words = ["--stage", stage["stage_id"], "--root", root,
             "--archive", os.path.basename(stage["archive"]),
             "--sha256", stage["archive_sha256"],
             "--limit", str(wall - TAIL), "--cpus", str(stage["request_cpus"])]
    for name in stage["gpu_device_names"]:
        words += ["--gpu-name", "'%s'" % name]
    rules = ["(MY.NumJobStarts =?= UNDEFINED || MY.NumJobStarts == 0)",
             one_of("GPUs_DeviceName", stage["gpu_device_names"]),
             "(TARGET.GPUs >= 1)",
             '(regexp("deepthought2", TARGET.Machine, "i") =?= False)',
             '(TARGET.Arch == "X86_64")', '(TARGET.OpSys == "LINUX")']
    if stage["machines"]:
        rules.append(one_of("Machine", stage["machines"]))
    hold = ["(NumJobStarts =!= UNDEFINED && NumJobStarts > 1)",
            "(JobStatus == 1 && ((NumJobStarts =!= UNDEFINED && NumJobStarts > 0)"
            " || (LastVacateTime =!= UNDEFINED && LastVacateTime > 0)))",
            "((JobStatus == 2 || JobStatus == 6 || JobStatus == 7)"
            " && JobStartDate =!= UNDEFINED && time() - JobStartDate > %d)" % (wall - 120)]
    return "\n".join([
        "# R1 lane, stage %s, root %s. Written by htc_lane.py prepare." % (stage["stage_id"], root),
        "universe = container",
        "container_image = " + stage["image"],
        "executable = %s/htc_job.py" % home,
        'arguments = "%s"' % " ".join(words),
        "initialdir = %s/roots/%s" % (home, root),
        "should_transfer_files = YES",
        "when_to_transfer_output = ON_EXIT_OR_EVICT",
        "transfer_input_files = " + stage["archive"],
        "transfer_output_files = receipt",
        "output = job.out",
        "error = job.err",
        "log = job.log",
        '+R1LaneKey = "%s/%s"' % (stage["stage_id"], root),
        "+RemoteJob = True",
        "+RequestWalltime = %d" % wall,
        "request_cpus = %d" % stage["request_cpus"],
        "request_memory = %d" % stage["request_memory_mb"],
        "request_disk = %d" % stage["request_disk_kb"],
        "request_gpus = 1",
        "allowed_job_duration = %d" % wall,
        "max_retries = 0",
        "periodic_hold = " + " || ".join(hold),
        'periodic_hold_reason = "R1 lane: one start or the walltime is used up"',
        "requirements = " + " && ".join(rules),
        "queue 1", ""])


def check_other_stages(stage):
    """The command sees only archive and root, so the same pair is the same work."""
    for path in glob.glob(os.path.join(lanes(), "*", "plan.json")):
        with open(path) as handle:
            old = json.load(handle)["stage"]
        need(old["archive_sha256"] != stage["archive_sha256"]
             or not set(old["roots"]) & set(stage["roots"]),
             "stage %s already has this archive with one of these roots" % old["stage_id"])


@contextlib.contextmanager
def one_prepare():
    """From the look at the other stages until the new plan is in place."""
    os.makedirs(lanes(), exist_ok=True)
    with open(os.path.join(lanes(), ".prepare.lock"), "a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Busy("another prepare is running")
        yield


def prepare(stage_file):
    with one_prepare():
        return prepare_alone(stage_file)


def prepare_alone(stage_file):
    with open(stage_file, "rb") as handle:
        data = handle.read()
    stage = json.loads(data)
    check_stage(stage)
    folder = os.path.dirname(os.path.abspath(stage_file))
    archive = check_path(os.path.join(folder, stage["archive"]))
    home = os.path.join(lanes(), stage["stage_id"])
    check_path(home)
    need(not os.path.lexists(home), "stage is already prepared: %s" % home)
    check_other_stages(stage)
    need(archive.endswith((".tar", ".tar.gz", ".tgz", ".tar.xz")), "archive is not named as a tar")
    need(htc_job.sha256_file(archive) == stage["archive_sha256"], "archive differs from its sha256")
    with tarfile.open(archive, "r:*") as tar:
        members = htc_job.check_members(tar)
    need(any(name == htc_job.COMMAND and m.isreg() and m.mode & 0o100 for m, name in members),
         "archive has no executable %s at its top" % htc_job.COMMAND)
    size = os.path.getsize(archive) + sum(m.size for m, _ in members)
    need(size <= stage["request_disk_kb"] * 1024, "archive and content do not fit request_disk")
    stage = dict(stage, archive=archive, machines=stage.get("machines", []))

    temp = tempfile.mkdtemp(prefix=".new-", dir=lanes())
    try:
        script = os.path.join(temp, "htc_job.py")
        shutil.copyfile(os.path.join(HERE, "htc_job.py"), script)
        os.chmod(script, 0o555)
        digests = {}
        for root in stage["roots"]:
            os.makedirs(os.path.join(temp, "roots", root))
            text = describe(stage, root, home)
            with open(os.path.join(temp, "roots", root, "job.sub"), "w") as handle:
                handle.write(text)
            digests[root] = hashlib.sha256(text.encode()).hexdigest()
        plan = os.path.join(temp, "plan.json")
        # The time makes every plan unique: a deleted ledger cannot come back
        # under the digest that was bound for the first one.
        write_once(plan, {"stage": stage, "descriptions": digests,
                          "prepared_ns": time.time_ns(),
                          "stage_file_sha256": hashlib.sha256(data).hexdigest(),
                          "job_script_sha256": htc_job.sha256_file(script)})
        plan_sha256 = htc_job.sha256_file(plan)
        os.rename(temp, home)  # fails if another prepare was faster
    except BaseException:
        shutil.rmtree(temp, ignore_errors=True)
        raise
    sync_folder(lanes())
    return {"stage": stage["stage_id"], "folder": home, "plan_sha256": plan_sha256,
            "roots": len(stage["roots"])}


# ---------------------------------------------------------------- ledger

class Lane:
    def __init__(self, stage_id, plan_sha256):
        need(ID.fullmatch(stage_id), "stage id not allowed")
        self.home = os.path.join(lanes(), stage_id)
        with open(os.path.join(self.home, "plan.json"), "rb") as handle:
            data = handle.read()
        need(hashlib.sha256(data).hexdigest() == plan_sha256, "plan.json is not the bound plan")
        self.plan = json.loads(data)
        self.stage = self.plan["stage"]
        self.roots = self.stage["roots"]
        self.lock = None

    @contextlib.contextmanager
    def locked(self):
        with open(os.path.join(self.home, "lock"), "a") as handle:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Busy("another pass works on this stage")
            self.lock = handle.fileno()
            yield

    def path(self, root, *names):
        return os.path.join(self.home, "roots", root, *names)

    def has(self, root, name):
        return os.path.lexists(self.path(root, name))

    def read(self, root, name):
        if not self.has(root, name):
            return None
        with open(self.path(root, name)) as handle:
            return json.load(handle)

    def key(self, root):
        return "%s/%s" % (self.stage["stage_id"], root)

    def cluster(self, root):
        record = self.read(root, "cluster.json")
        return record["cluster"] if record else None

    def unclaimed(self):
        return [r for r in self.roots if not self.has(r, "intent.json")]

    def open_roots(self):
        """Intention without an end. Held and unknown jobs keep their slot."""
        return [r for r in self.roots if self.has(r, "intent.json") and not self.has(r, "end.json")]

    def charged(self):
        """Seconds used by ended roots plus the full reservation of the open ones."""
        records = [self.read(r, "end.json") or self.read(r, "intent.json")
                   for r in self.roots if self.has(r, "intent.json")]
        return (sum(r["gpu_seconds"] for r in records), sum(r["cpu_seconds"] for r in records))

    def logged(self, root):
        try:
            with open(self.path(root, "job.log")) as handle:
                ids = re.findall(r"^000 \((\d+)\.", handle.read(), re.M)
        except FileNotFoundError:
            ids = []
        return "cluster %d" % int(ids[-1]) if ids else "no cluster"

    def stops(self):
        """Reasons why no new root may start.

        reviewed.txt lifts only what its root ended with. It never lifts a missing
        cluster id or charges above the cap.
        """
        found, failed = [], []
        if os.path.lexists(os.path.join(self.home, "STOP")):
            found.append("STOP file present")
        for root in self.roots:
            intent, end = self.read(root, "intent.json"), self.read(root, "end.json")
            if intent and not end and not self.has(root, "cluster.json"):
                found.append("%s: intention without cluster id, job.log names %s; reconcile"
                             % (root, self.logged(root)))
            fresh = bool(end) and not self.has(root, "reviewed.txt")
            failed.append(fresh and end["status"] != "complete")
            if fresh and end["status"] not in MILD:
                found.append("%s: %s, %s" % (root, end["status"], end["reason"]))
            if fresh and (end["gpu_seconds"] > intent["gpu_seconds"]
                          or end["cpu_seconds"] > intent["cpu_seconds"]):
                found.append("%s: used more than its reservation" % root)
        if any(a and b for a, b in zip(failed, failed[1:])):
            found.append("two roots in a row failed")
        gpu, cpu = self.charged()
        gpu_cap, cpu_cap = self.stage["gpu_seconds_cap"], self.stage["cpu_seconds_cap"]
        if gpu > gpu_cap or cpu > cpu_cap:
            found.append("charges are above the stage cap: GPU %d of %d, CPU %d of %d"
                         % (gpu, gpu_cap, cpu, cpu_cap))
        elif self.unclaimed() and (gpu + self.stage["gpu_seconds_per_root"] > gpu_cap
                                   or cpu + self.stage["cpu_seconds_per_root"] > cpu_cap):
            found.append("the next root does not fit the stage cap")
        return found

    def check_inputs(self):
        archive = self.stage["archive"]
        need(check_path(archive) == archive, "archive path now leads elsewhere")
        need(htc_job.sha256_file(archive) == self.stage["archive_sha256"],
             "archive differs from its sha256")
        need(htc_job.sha256_file(os.path.join(self.home, "htc_job.py"))
             == self.plan["job_script_sha256"], "htc_job.py of the stage was changed")
        need(shutil.which("condor_submit"), "condor_submit is not on PATH")


# ---------------------------------------------------------------- submit

def condor_submit(folder, lock):
    """Return the cluster id, or None if the outcome is not certain.

    condor_submit inherits the lock. If this program is killed, no other pass can
    work on the stage before condor_submit has ended too.
    """
    cluster = None
    try:
        done = run(["condor_submit", "-terse", "job.sub"], cwd=folder, timeout=300,
                   pass_fds=(lock,))
        text = "exit %d\n%s\n%s" % (done.returncode, done.stdout, done.stderr)
        match = re.search(r"^(\d+)\.0 - \1\.0\s*$", done.stdout, re.M)
        if done.returncode == 0 and match:
            cluster = int(match.group(1))
    except (OSError, subprocess.SubprocessError) as error:
        text = repr(error)
    with open(os.path.join(folder, "submit.txt"), "w") as handle:
        handle.write(text)
    return cluster


def dispatch(lane, limit):
    sent = []
    room = max(limit - len(lane.open_roots()), 0)
    waiting = lane.unclaimed()[:room]
    if not waiting or lane.stops():
        return sent
    lane.check_inputs()
    for root in waiting:
        if lane.stops():
            break
        need(htc_job.sha256_file(lane.path(root, "job.sub")) == lane.plan["descriptions"][root],
             "job.sub of %s was changed" % root)
        write_once(lane.path(root, "intent.json"), {
            "key": lane.key(root), "time": time.time(),
            "gpu_seconds": lane.stage["gpu_seconds_per_root"],
            "cpu_seconds": lane.stage["cpu_seconds_per_root"]})
        cluster = condor_submit(lane.path(root), lane.lock)
        if cluster is None:
            break  # stops() reports it from now on
        write_once(lane.path(root, "cluster.json"), {"cluster": cluster, "time": time.time()})
        sent.append(root)
    return sent


# ---------------------------------------------------------------- watch

def ask(words):
    done = run(words, timeout=120)
    need(done.returncode == 0, "%s failed: %s" % (words[0], done.stderr.strip()))
    return json.loads(done.stdout) if done.stdout.strip() else []


def queue_ads(clusters):
    if not clusters:
        return []  # without ids condor_q would list everything
    return ask(["condor_q", "-json", "-attributes", QUEUE_FIELDS] + ["%d.0" % c for c in clusters])


def history_ads(cluster):
    return ask(["condor_history", "-json", "-limit", "1", "-attributes", HISTORY_FIELDS,
                "%d.0" % cluster])


def analyse(lane, root, cluster):
    """Keep one good analysis and return True. A failed call is kept apart.

    Only the pool of the stage is asked. The default pool of the submit host would
    answer too, but about other machines.
    """
    words = ["condor_q", "-better-analyze", "-pool", lane.stage["pool"], "%d.0" % cluster]
    text = "$ %s\n" % " ".join(words)
    try:
        done = run(words, timeout=120)
        text += "%s%s\n" % (done.stdout, done.stderr)
        if done.returncode == 0 and done.stdout.strip():
            write_once(lane.path(root, "analysis.txt"), text)
            return True
    except (OSError, subprocess.SubprocessError) as error:
        text += "%r\n" % error
    with open(lane.path(root, "analysis_failed.txt"), "w") as handle:
        handle.write(text)
    return False


def look(lane):
    jobs = {lane.cluster(r): r for r in lane.open_roots() if lane.cluster(r) is not None}
    ads = {ad.get("ClusterId"): ad for ad in queue_ads(sorted(jobs))}
    found = {}
    for cluster, root in sorted(jobs.items()):
        ad = ads.get(cluster)
        if ad is None:
            found[root] = {"cluster": cluster, "state": "left the queue, run collect"}
            continue
        state = STATES.get(ad.get("JobStatus"), "unknown")
        entry = found[root] = {"cluster": cluster, "state": state}
        if state in ("held", "unknown"):
            entry.update(attention=True, reason=ad.get("HoldReason"),
                         code=[ad.get("HoldReasonCode"), ad.get("HoldReasonSubCode")])
        if state == "idle":
            since = (ad.get("EnteredCurrentStatus") or ad.get("QDate")
                     or lane.read(root, "cluster.json")["time"])
            idle = time.time() - since
            entry["idle_seconds"] = int(idle)
            if idle > IDLE_LIMIT and not lane.has(root, "analysis.txt"):
                if analyse(lane, root, cluster):
                    entry["analysis"] = "kept in analysis.txt"
                else:
                    entry.update(attention=True, analysis=NO_ANALYSIS)
    return found


def adopt(lane, text):
    """Settle an intention without cluster id: ROOT=CLUSTER or ROOT=none."""
    root, _, number = text.partition("=")
    need(root in lane.roots and re.fullmatch(r"none|[0-9]+", number),
         "--adopt needs ROOT=CLUSTER or ROOT=none")
    need(root in lane.open_roots() and not lane.has(root, "cluster.json"),
         "%s has no open intention without cluster id" % root)
    if number != "none":
        ads = queue_ads([int(number)]) or history_ads(int(number))
        need(len(ads) == 1 and ads[0].get("R1LaneKey") == lane.key(root),
             "cluster %s is not the job of %s" % (number, root))
        write_once(lane.path(root, "cluster.json"),
                   {"cluster": int(number), "time": time.time(), "adopted": True})
        return
    need(lane.logged(root) == "no cluster", "job.log of %s names %s" % (root, lane.logged(root)))
    rule = ["-constraint", 'R1LaneKey =?= "%s"' % lane.key(root)]
    need(not ask(["condor_q", "-json", "-attributes", QUEUE_FIELDS] + rule)
         and not ask(["condor_history", "-json", "-attributes", HISTORY_FIELDS] + rule),
         "the schedd knows a job of %s" % root)
    intent = lane.read(root, "intent.json")
    write_once(lane.path(root, "end.json"), {
        "key": lane.key(root), "cluster": None, "time": time.time(),
        "status": "never_submitted", "reason": "recorded by hand, reservation stays charged",
        "gpu_seconds": intent["gpu_seconds"], "cpu_seconds": intent["cpu_seconds"]})


# ---------------------------------------------------------------- collect

def check_result(lane, root):
    """Return status, reason and digest of the returned archive."""
    path, digest = lane.path(root, "receipt", "result.tar"), None
    if not os.path.exists(path):
        return "no_result", "no receipt/result.tar came back", None
    try:
        digest = htc_job.sha256_file(path)
        with open(lane.path(root, "receipt", "result.sha256")) as handle:
            need(handle.read().strip() == digest, "result.tar differs from result.sha256")
        with tarfile.open(path, "r:") as tar:
            members = {name: member for member, name in htc_job.check_members(tar)}
            manifest = json.load(tar.extractfile(members.pop("manifest.json")))
            need(manifest["key"] == lane.key(root)
                 and manifest["archive_sha256"] == lane.stage["archive_sha256"],
                 "manifest belongs to another root or archive")
            need(manifest["job_sha256"] == lane.plan["job_script_sha256"],
                 "another htc_job.py ran")
            need(set(members) == set(manifest["files"]), "file list differs from the manifest")
            for name, member in members.items():
                entry = manifest["files"][name]
                need(member.size == entry["size"]
                     and htc_job.sha256_stream(tar.extractfile(member)) == entry["sha256"],
                     "%s differs from the manifest" % name)
        return manifest["status"], manifest["reason"], digest
    except ERRORS + (TypeError, AttributeError) as error:
        return "result_rejected", str(error), digest


def largest(ad, *names):
    return max((ad[n] for n in names if type(ad.get(n)) in (int, float)), default=None)


def collect(lane):
    found = {}
    jobs = {r: lane.cluster(r) for r in lane.open_roots() if lane.cluster(r) is not None}
    queued = {ad.get("ClusterId") for ad in queue_ads(sorted(jobs.values()))}
    for root, cluster in jobs.items():
        if cluster in queued:
            found[root] = {"cluster": cluster, "state": "still in the queue"}
            continue
        ads = history_ads(cluster)
        ad = ads[0] if len(ads) == 1 else {}
        wall = largest(ad, "RemoteWallClockTime")
        user = largest(ad, "CumulativeRemoteUserCpu", "RemoteUserCpu")
        system = largest(ad, "CumulativeRemoteSysCpu", "RemoteSysCpu")
        if ad.get("JobStatus") not in (3, 4):
            left = lane.path(root, "left.json")
            if not os.path.exists(left):
                write_once(left, {"cluster": cluster, "time": time.time()})
            late = time.time() - lane.read(root, "left.json")["time"] > LEFT_LIMIT
            found[root] = {"cluster": cluster, "state": "no end in condor_history yet",
                           **({"attention": True} if late else {})}
            continue
        if ad.get("R1LaneKey") != lane.key(root) or None in (wall, user, system):
            found[root] = {"cluster": cluster, "attention": True,
                           "state": "history lacks key or seconds, reservation stays open"}
            continue
        status, reason, digest = check_result(lane, root)
        if "deepthought2" in str(ad.get("LastRemoteHost")).lower():
            status, reason = "result_rejected", "the job ran on deepthought2"
        end = {"key": lane.key(root), "cluster": cluster, "time": time.time(),
               "status": status, "reason": reason, "result_sha256": digest,
               "gpu_seconds": math.ceil(wall), "cpu_seconds": math.ceil(user + system),
               "history": ad}
        write_once(lane.path(root, "end.json"), end)
        found[root] = end
    return found


# ---------------------------------------------------------------- command line

def one_pass(lane, args):
    report, code = {"stage": lane.stage["stage_id"], "command": args.command}, 0
    if args.command == "collect":
        report["roots"] = collect(lane)
    else:
        need(args.max_jobs >= 1, "--max-jobs is below 1")
        if args.command == "watch" and args.adopt:
            adopt(lane, args.adopt)
        report["roots"], report["submitted"] = look(lane), []
        if not any(e.get("analysis") == NO_ANALYSIS for e in report["roots"].values()):
            try:
                report["submitted"] = dispatch(lane, args.max_jobs)
            except ERRORS as error:
                report["refused"], code = str(error), 2
    report.update(stops=lane.stops(), open=lane.open_roots(), unclaimed=lane.unclaimed())
    report["gpu_seconds"], report["cpu_seconds"] = lane.charged()
    attention = report["stops"] or any(e.get("attention") for e in report["roots"].values())
    return report, code or int(bool(attention))


def main(argv=None):
    parser = argparse.ArgumentParser(description="HTCondor lane for the R1 stages")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prepare").add_argument("stage_file")
    for name in ("submit", "watch", "collect"):
        command = commands.add_parser(name)
        command.add_argument("stage_id")
        command.add_argument("--plan-sha256", required=True)
        if name != "collect":
            command.add_argument("--max-jobs", type=int, required=True)
        if name == "watch":
            command.add_argument("--adopt", metavar="ROOT=CLUSTER|none")
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare":
            report, code = prepare(args.stage_file), 0
        else:
            lane = Lane(args.stage_id, args.plan_sha256)
            with lane.locked():
                report, code = one_pass(lane, args)
    except Busy as error:
        report, code = {"busy": str(error)}, 3
    except ERRORS as error:
        report, code = {"refused": str(error)}, 2
    print(json.dumps(report, indent=1, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
