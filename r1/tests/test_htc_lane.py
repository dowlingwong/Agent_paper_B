"""Tests of the HTCondor lane with stand-ins on PATH. No contact with a real pool.

Run: python3 r1/tests/test_htc_lane.py
"""
import glob
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from unittest import mock

BATCH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "batch")
LANE = os.path.join(BATCH, "htc_lane.py")
sys.path.insert(0, BATCH)
import htc_job  # noqa: E402
import htc_lane  # noqa: E402

GPU = "NVIDIA A100-PCIE-40GB"
RUN_ROOT = '#!/bin/sh\necho "$1" >> "$FAKE_DIR/runs"\necho "$1" > "$2/root.txt"\n'
STAND_IN = r'''#!PYTHON
import json, os, re, signal, sys, time
base, name, words = os.environ["FAKE_DIR"], os.path.basename(sys.argv[0]), sys.argv[1:]
with open(os.path.join(base, "calls"), "a") as log:
    log.write(json.dumps([name] + words) + "\n")
def there(flag):
    return os.path.exists(os.path.join(base, flag))
if name == "nvidia-smi":
    sys.stdout.write(open(os.path.join(base, "gpus")).read())
elif name == "condor_submit":
    if there("lost"):
        sys.exit(1)
    key = re.search(r'^\+R1LaneKey = "(.+)"$', open("job.sub").read(), re.M).group(1)
    number = 100
    while True:
        try:
            handle = open(os.path.join(base, "job-%d" % number), "x")
            break
        except FileExistsError:
            number += 1
    handle.write(key)
    handle.close()
    with open("job.log", "w") as log:
        log.write("000 (%d.000.000) Job submitted from host\n" % number)
    if there("crash"):
        os.kill(os.getppid(), signal.SIGKILL)
        sys.exit(1)
    if there("slow"):
        time.sleep(0.5)
    print("%d.0 - %d.0" % (number, number))
else:
    ids = [int(w.split(".")[0]) for w in words if re.fullmatch(r"\d+\.0", w)]
    key = words[words.index("-constraint") + 1].split('"')[1] if "-constraint" in words else None
    if "-better-analyze" in words:
        if there("analysis_fails") or there("pool_fails") and "-pool" in words:
            sys.exit(1)
        print("analysis of", ids)
    else:
        path = os.path.join(base, name + ".json")
        ads = json.load(open(path)) if os.path.exists(path) else []
        ads = [ad for ad in ads if ad["ClusterId"] in ids or ad["R1LaneKey"] == key]
        if ads:
            print(json.dumps(ads))
'''


def entry(name, data=b"", mode=0o644, link=None):
    info = tarfile.TarInfo(name)
    info.size, info.mode = len(data), mode
    if link:
        info.type, info.linkname = tarfile.SYMTYPE, link
    return info, data


def make_archive(path, *extra, script=RUN_ROOT):
    with tarfile.open(path, "w") as tar:
        for info, data in (entry("run_root", script.encode(), 0o755),) + extra:
            tar.addfile(info, io.BytesIO(data))
    return htc_job.sha256_file(path)


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home, self.fake, tools = (os.path.join(self.tmp, n) for n in ("home", "fake", "bin"))
        for folder in (self.home, self.fake, tools):
            os.mkdir(folder)
        for name in ("condor_submit", "condor_q", "condor_history", "condor_release",
                     "condor_rm", "nvidia-smi"):
            path = os.path.join(tools, name)
            with open(path, "w") as handle:
                handle.write(STAND_IN.replace("PYTHON", sys.executable, 1))
            os.chmod(path, 0o755)
        self.put("gpus", "0, GPU-aaaa1111, %s\n1, GPU-bbbb2222, %s\n" % (GPU, GPU))
        self.env = dict(os.environ, HOME=self.home, FAKE_DIR=self.fake,
                        PATH=tools + os.pathsep + os.environ.get("PATH", ""))
        self.archive = os.path.join(self.tmp, "stage.tar")
        self.sha = make_archive(self.archive)
        self.forbidden = ()  # the test host itself may have /work and /ceph

    # ---- state of the stand-ins
    def put(self, name, text=""):
        with open(os.path.join(self.fake, name), "w") as handle:
            handle.write(text)

    def drop(self, name):
        os.unlink(os.path.join(self.fake, name))

    def lines(self, name):
        path = os.path.join(self.fake, name)
        if not os.path.exists(path):
            return []
        with open(path) as handle:
            return handle.read().splitlines()

    def calls(self, name, word=None):
        found = [json.loads(line) for line in self.lines("calls")]
        return [c for c in found if c[0] == name and (word is None or word in c)]

    def submitted(self):
        found = []
        for path in sorted(glob.glob(os.path.join(self.fake, "job-*"))):
            with open(path) as handle:
                found.append(handle.read())
        return found

    def queue(self, *jobs):
        """jobs: (cluster, root, status, seconds in this status)"""
        self.put("condor_q.json", json.dumps([
            {"ClusterId": c, "ProcId": 0, "JobStatus": s, "R1LaneKey": "E3/" + r,
             "EnteredCurrentStatus": int(time.time()) - age,
             "HoldReason": "used more disk" if s == 5 else None}
            for c, r, s, age in jobs]))

    def history(self, *jobs):
        """jobs: (cluster, root, wall clock seconds)"""
        self.put("condor_history.json", json.dumps([
            {"ClusterId": c, "ProcId": 0, "JobStatus": 4, "R1LaneKey": "E3/" + r,
             "RemoteWallClockTime": float(wall), "RemoteUserCpu": 10.0, "RemoteSysCpu": 1.0,
             "LastRemoteHost": "slot1@worker"} for c, r, wall in jobs]))

    # ---- the lane
    def stage_file(self, **changes):
        stage = {"stage_id": "E3", "archive": self.archive, "archive_sha256": self.sha,
                 "image": "docker://ghcr.io/example/image@sha256:" + "a" * 64,
                 "pool": "c03-001-140.gridka.de", "gpu_device_names": [GPU],
                 "roots": ["r1", "r2", "r3"], "walltime_seconds": 1200,
                 "gpu_seconds_per_root": 1200, "cpu_seconds_per_root": 2400,
                 "gpu_seconds_cap": 3600, "cpu_seconds_cap": 7200, "request_cpus": 2,
                 "request_memory_mb": 1000, "request_disk_kb": 35000000}
        stage.update(changes)
        path = os.path.join(self.tmp, "stage.json")
        with open(path, "w") as handle:
            json.dump(stage, handle)
        return path

    def lane(self, *words):
        for _ in range(50):
            done = subprocess.run([sys.executable, LANE] + list(words), env=self.env,
                                  timeout=120, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  universal_newlines=True)
            if done.returncode != 3:
                break
            time.sleep(0.1)  # an orphaned condor_submit still holds the lock
        self.assertNotIn("Traceback", done.stderr, done.stderr)
        return done.returncode, json.loads(done.stdout) if done.stdout.strip() else {}

    def prepared(self, **changes):
        code, report = self.lane("prepare", self.stage_file(**changes))
        self.assertEqual(code, 0, report)
        self.plan = report["plan_sha256"]

    def step(self, command, *words, jobs=2):
        limit = [] if command == "collect" else ["--max-jobs", str(jobs)]
        return self.lane(command, "E3", "--plan-sha256", self.plan, *limit, *words)

    def at(self, root, *names):
        return os.path.join(self.home, "r1_htc_lane", "E3", "roots", root, *names)

    # ---- the job, run in this process with the arguments of job.sub
    def job(self, root="r1", starts="0", box=None, archive=None, **env):
        box = box or tempfile.mkdtemp(dir=self.tmp)
        shutil.copy(archive or self.archive, os.path.join(box, "stage.tar"))
        with open(os.path.join(box, ".job.ad"), "w") as handle:
            handle.write('NumJobStarts = %s\nRemoteHost = "slot1@worker"\n' % starts)
        with open(self.at(root, "job.sub")) as handle:
            words = re.search(r'^arguments = "(.*)"$', handle.read(), re.M).group(1)
        place = dict(self.env, _CONDOR_SCRATCH_DIR=box, _CONDOR_JOB_AD="",
                     CUDA_VISIBLE_DEVICES="GPU-aaaa1111")
        place.update(env)
        place = {name: value for name, value in place.items() if value is not None}
        with mock.patch.dict(os.environ, place, clear=True), \
                mock.patch.object(htc_job, "FORBIDDEN", self.forbidden):
            code = htc_job.main(shlex.split(words))
        with tarfile.open(os.path.join(box, "receipt", "result.tar")) as tar:
            manifest = json.load(tar.extractfile("manifest.json"))
        return box, code, manifest

    def finish(self, root):
        box, code, manifest = self.job(root)
        self.assertEqual(code, 0, manifest)
        shutil.copytree(os.path.join(box, "receipt"), self.at(root, "receipt"))


class Prepare(Case):
    def test_refusals(self):
        link = os.path.join(self.tmp, "link.tar")
        os.symlink("/ceph/stage.tar", link)
        cases = [
            ({"request_disk_kb": 35000001}, "request_disk"),
            ({"archive": "/work/stage.tar"}, "/work or /ceph"),
            ({"archive": "/ceph/a/stage.tar"}, "/work or /ceph"),
            ({"archive": link}, "/work or /ceph"),
            ({"image": "docker://ghcr.io/example/image:latest"}, "digest"),
            ({"machines": ["deepthought2.example.org"]}, "deepthought2"),
            ({"gpu_device_names": ["NVIDIA L40S"]}, "deepthought2"),
            ({"gpu_device_names": [GPU, "NVIDIA A100-SXM4-40GB"]}, "one GPU class"),
            ({"gpu_device_names": [GPU, "NVIDIA H100 PCIe"]}, "one GPU class"),
            ({"gpu_seconds_cap": 3599}, "GPU cap"),
            ({"cpu_seconds_cap": 7199}, "CPU cap"),
            ({"gpu_seconds_per_root": 1199}, "below the walltime"),
            ({"pool": "example.org"}, "pool"),
            ({"archive_sha256": "0" * 64}, "archive differs"),
        ]
        for changes, text in cases:
            with self.subTest(changes=changes):
                code, report = self.lane("prepare", self.stage_file(**changes))
                self.assertEqual(code, 2)
                self.assertIn(text, report["refused"])
                self.assertFalse(os.path.exists(self.at("r1")))

    def test_description(self):
        self.prepared(gpu_device_names=[GPU, "Tesla A100-PCIE-40GB"])
        with open(self.at("r1", "job.sub")) as handle:
            text = handle.read()
        for part in ("universe = container\n", "+RemoteJob = True\n",
                     "+RequestWalltime = 1200\n", "request_gpus = 1\n",
                     "request_disk = 35000000\n",
                     "transfer_input_files = %s\n" % self.archive,
                     '(regexp("deepthought2", TARGET.Machine, "i") =?= False)'):
            self.assertIn(part, text)

    def test_one_ledger(self):
        self.prepared()
        first = self.plan
        code, report = self.lane("prepare", self.stage_file(stage_id="E3b", roots=["r3"]))
        self.assertEqual(code, 2)
        self.assertIn("already has this archive", report["refused"])
        shutil.rmtree(os.path.dirname(os.path.dirname(self.at("r1"))))
        self.prepared()
        self.assertNotEqual(self.plan, first)
        self.plan = first
        self.assertEqual(self.step("submit")[0], 2)
        self.assertEqual(self.submitted(), [])

    def test_two_prepares_at_the_same_moment(self):
        first, second, seen = self.stage_file(), os.path.join(self.tmp, "second.json"), []
        with open(first) as handle:
            stage = dict(json.load(handle), stage_id="E3b", roots=["r3"])
        with open(second, "w") as handle:
            json.dump(stage, handle)
        make = tempfile.mkdtemp

        def between(*args, **options):  # the first prepare has looked and not yet renamed
            if not seen:
                seen.append(subprocess.run([sys.executable, LANE, "prepare", second], env=self.env,
                                           stdout=subprocess.PIPE, timeout=120).returncode)
            return make(*args, **options)
        with mock.patch.dict(os.environ, self.env, clear=True), \
                mock.patch.object(htc_lane.tempfile, "mkdtemp", between):
            htc_lane.prepare(first)
        plans = glob.glob(os.path.join(self.home, "r1_htc_lane", "*", "plan.json"))
        self.assertEqual((seen, len(plans)), ([3], 1))
        self.assertEqual(self.lane("prepare", second)[0], 2)

    def test_path_that_leaves_the_scratch_folder(self):
        path, target = os.path.join(self.tmp, "bad.tar"), os.path.join(self.tmp, "payload")
        for bad in (entry("../x"), entry("/x"), entry("a/../../x"), entry("x", link="/etc")):
            with self.subTest(name=bad[0].name):
                sha = make_archive(path, bad)
                code, report = self.lane(
                    "prepare", self.stage_file(archive=path, archive_sha256=sha))
                self.assertEqual(code, 2)
                self.assertRegex(report["refused"], "leaves the scratch folder|has a link")
                with self.assertRaises(htc_job.Refused):
                    htc_job.unpack(path, target)
                self.assertFalse(os.path.exists(target))
                self.assertFalse(os.path.lexists(os.path.join(self.tmp, "x")))


class Submit(Case):
    def test_crash_between_intention_and_cluster_id(self):
        self.prepared()
        self.put("crash")
        self.assertEqual(self.step("submit")[0], -signal.SIGKILL)
        self.drop("crash")
        with open(self.at("r1", "reviewed.txt"), "w"):
            pass  # a review must not hide the lost submission
        for _ in range(2):
            code, report = self.step("watch")
            self.assertEqual(code, 1)
            self.assertIn("job.log names cluster 100", report["stops"][0])
        self.assertEqual(self.submitted(), ["E3/r1"])
        self.queue((101, "r2", 1, 5))
        for wrong in ("r1=none", "r1=101", "r2=100"):
            self.assertEqual(self.step("watch", "--adopt", wrong)[0], 2)
        self.queue((100, "r1", 1, 5))
        code, report = self.step("watch", "--adopt", "r1=100")
        self.assertEqual((code, report["submitted"]), (0, ["r2"]))
        self.assertEqual(self.submitted(), ["E3/r1", "E3/r2"])

    def test_never_submitted_is_recorded_and_not_repeated(self):
        self.prepared()
        self.put("lost")
        code, report = self.step("submit")
        self.assertEqual((code, report["submitted"]), (1, []))
        self.drop("lost")
        self.assertEqual(self.step("watch")[0], 1)
        self.assertEqual(len(self.calls("condor_submit")), 1)
        self.queue((100, "r1", 1, 5))
        self.assertEqual(self.step("watch", "--adopt", "r1=none")[0], 2)
        self.queue()
        code, report = self.step("watch", "--adopt", "r1=none")
        self.assertEqual((code, report["submitted"]), (0, ["r2", "r3"]))
        self.assertEqual(report["gpu_seconds"], 3600)
        self.assertEqual(self.submitted(), ["E3/r2", "E3/r3"])

    def test_two_submitters(self):
        self.prepared()
        self.put("slow")
        words = [sys.executable, LANE, "submit", "E3", "--plan-sha256", self.plan,
                 "--max-jobs", "3"]
        both = [subprocess.Popen(words, env=self.env, stdout=subprocess.PIPE) for _ in range(2)]
        for process in both:
            process.communicate(timeout=120)
        self.assertIn(sorted(p.returncode for p in both), ([0, 0], [0, 3]))
        self.assertEqual(self.submitted(), ["E3/r1", "E3/r2", "E3/r3"])
        with self.assertRaises(FileExistsError):  # the record is exclusive without the lock too
            htc_lane.write_once(self.at("r1", "intent.json"), {})

    def test_changed_archive(self):
        self.prepared()
        other = os.path.join(self.tmp, "other.tar")
        make_archive(other, entry("more", b"x"))
        _, code, manifest = self.job(archive=other)
        self.assertEqual((code, manifest["status"]), (1, "refused"))
        self.assertIn("archive digest", manifest["reason"])
        self.assertEqual(self.lines("runs"), [])
        shutil.copy(other, self.archive)
        code, report = self.step("submit")
        self.assertEqual(code, 2)
        self.assertIn("archive differs", report["refused"])
        self.assertEqual(self.calls("condor_submit"), [])
        self.assertFalse(os.path.exists(self.at("r1", "intent.json")))


class Watch(Case):
    def analyses(self):
        return len(self.calls("condor_q", "-better-analyze"))

    def test_analysis_after_ten_minutes_once(self):
        self.prepared()
        self.step("submit", jobs=1)
        self.queue((100, "r1", 1, 500))
        self.assertEqual(self.step("watch", jobs=1)[0], 0)
        self.assertEqual(self.analyses(), 0)
        self.queue((100, "r1", 1, 700))
        for command in ("watch", "submit", "watch"):
            self.assertEqual(self.step(command, jobs=1)[0], 0)
            self.assertEqual(self.analyses(), 1)
        with open(self.at("r1", "analysis.txt")) as handle:
            self.assertIn("analysis of [100]", handle.read())
        polls = self.calls("condor_q", "-json")
        self.assertTrue(polls and all(c[-1] == "100.0" for c in polls))

    def test_failed_analysis_needs_attention(self):
        self.prepared()
        self.step("submit", jobs=1)
        self.queue((100, "r1", 1, 700))
        self.put("analysis_fails")
        for _ in range(2):
            self.assertEqual(self.step("watch")[0], 1)
            self.assertEqual(self.submitted(), ["E3/r1"])
            self.assertFalse(os.path.exists(self.at("r1", "analysis.txt")))
        self.drop("analysis_fails")
        before = self.analyses()
        code, report = self.step("watch")
        self.assertEqual((code, report["submitted"]), (0, ["r2"]))
        self.assertTrue(os.path.exists(self.at("r1", "analysis.txt")))
        self.step("watch")
        self.assertEqual(self.analyses(), before + 1)

    def test_only_the_named_pool_is_asked(self):
        self.prepared()
        self.step("submit", jobs=1)
        self.queue((100, "r1", 1, 700))
        self.put("pool_fails")
        code, report = self.step("watch")
        self.assertEqual((code, report["submitted"]), (1, []))
        self.assertFalse(os.path.exists(self.at("r1", "analysis.txt")))
        self.drop("pool_fails")
        for _ in range(2):
            self.assertEqual(self.step("watch")[0], 0)
        self.assertEqual(self.analyses(), 2)
        self.assertTrue(all(c[c.index("-pool") + 1] == "c03-001-140.gridka.de"
                            for c in self.calls("condor_q", "-better-analyze")))

    def test_held_job(self):
        self.prepared()
        self.step("submit", jobs=1)
        self.queue((100, "r1", 5, 30))
        code, report = self.step("watch", jobs=1)
        self.assertEqual(code, 1)
        self.assertEqual(report["roots"]["r1"]["reason"], "used more disk")
        self.assertEqual(self.calls("condor_release") + self.calls("condor_rm"), [])
        self.assertEqual(self.submitted(), ["E3/r1"])


class Collect(Case):
    def ended(self, *walls):
        """Submit all roots, finish them and collect them with these GPU seconds."""
        self.prepared()
        self.assertEqual(self.step("submit", jobs=3)[0], 0)
        jobs = [(100 + n, "r%d" % (n + 1), wall) for n, wall in enumerate(walls)]
        for _, root, _ in jobs:
            self.finish(root)
        self.history(*jobs)
        return self.step("collect")

    def test_cap_reached_exactly(self):
        code, report = self.ended(1200, 1200, 1200)
        self.assertEqual((code, report["gpu_seconds"], report["stops"]), (0, 3600, []))

    def test_overrun_of_the_last_root(self):
        code, report = self.ended(1200, 1200, 1201)
        self.assertEqual((code, report["gpu_seconds"]), (1, 3601))
        self.assertIn("r3: used more than its reservation", report["stops"])
        self.assertIn("above the stage cap", " ".join(report["stops"]))

    def test_a_job_without_an_end_needs_attention_after_an_hour(self):
        self.prepared()
        self.step("submit", jobs=1)
        for _ in range(2):
            self.assertEqual(self.step("collect")[0], 0)
        path = self.at("r1", "left.json")
        with open(path) as handle:
            left = json.load(handle)
        os.chmod(path, 0o600)
        with open(path, "w") as handle:
            json.dump(dict(left, time=left["time"] - 3601), handle)
        code, report = self.step("collect")
        self.assertEqual((code, report["gpu_seconds"]), (1, 1200))
        self.assertTrue(report["roots"]["r1"]["attention"])

    def test_refill_and_altered_result(self):
        self.prepared()
        self.step("submit", jobs=1)
        self.finish("r1")
        self.history((100, "r1", 300))
        code, report = self.step("collect")
        self.assertEqual((code, report["roots"]["r1"]["status"]), (0, "complete"))
        self.assertEqual((report["gpu_seconds"], report["cpu_seconds"]), (300, 11))
        code, report = self.step("watch", jobs=1)
        self.assertEqual((code, report["submitted"]), (0, ["r2"]))
        self.finish("r2")
        with open(self.at("r2", "receipt", "result.tar"), "ab") as handle:
            handle.write(b"x")
        self.history((101, "r2", 300))
        code, report = self.step("collect")
        self.assertEqual((code, report["roots"]["r2"]["status"]), (1, "result_rejected"))
        self.assertEqual(self.step("watch", jobs=1)[1]["submitted"], [])


class Job(Case):
    def test_second_start(self):
        self.prepared()
        box, code, manifest = self.job()
        self.assertEqual((code, manifest["status"]), (0, "complete"))
        result = os.path.join(box, "receipt", "result.tar")
        before = htc_job.sha256_file(result)
        self.assertEqual(self.job(box=box)[1], 3)
        self.assertEqual(htc_job.sha256_file(result), before)
        os.unlink(result)
        self.assertEqual(self.job(box=box)[2]["status"], "refused_second_start")
        self.assertEqual(self.job(starts="1")[2]["status"], "refused_second_start")
        self.assertEqual(self.lines("runs"), ["r1"])

    def test_gpu_and_place(self):
        self.prepared()
        two = "GPU-aaaa1111,GPU-bbbb2222"
        self.assertIn("2 GPUs", self.job(CUDA_VISIBLE_DEVICES=None)[2]["reason"])
        self.assertIn("names 2 GPUs", self.job(CUDA_VISIBLE_DEVICES=two)[2]["reason"])
        self.put("gpus", "0, GPU-aaaa1111, NVIDIA L40S\n")
        self.assertIn("is not allowed", self.job()[2]["reason"])
        self.forbidden = (self.fake,)
        self.assertIn("is visible in the sandbox", self.job()[2]["reason"])
        self.assertEqual(self.lines("runs"), [])

    def test_result_after_a_failure(self):
        self.sha = make_archive(self.archive,
                                script='#!/bin/sh\necho part > "$2/part.txt"\nexit 3\n')
        self.prepared()
        _, code, manifest = self.job()
        self.assertEqual((code, manifest["status"]), (1, "command_failed"))
        self.assertIn("out/part.txt", manifest["files"])

    def test_time_limit(self):
        slow, payload, out = (os.path.join(self.tmp, n) for n in ("slow.tar", "payload", "out"))
        make_archive(slow, script="#!/bin/sh\nsleep 30\n")
        htc_job.unpack(slow, payload)
        os.mkdir(out)
        status, _ = htc_job.run_command(payload, "r1", out, 0.3, 1, {"uuid": "GPU-aaaa1111"})
        self.assertEqual(status, "time_limit")


if __name__ == "__main__":
    unittest.main()
