#!/usr/bin/env python3
"""Run one root of one R1 stage inside an HTCondor sandbox.

Order: first start only, place, archive digest, one allowed GPU, unpack, run.
Only receipt/ returns: started.json, result.tar (with manifest.json) and result.sha256.
The archive holds an executable run_root at its top. It is called as
    run_root ROOT_ID OUTPUT_FOLDER
with the unpacked archive as working folder.
"""
import argparse
import hashlib
import io
import json
import os
import random
import re
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import time

FORBIDDEN = ("/work", "/ceph")
COMMAND = "run_root"
KILL_SECONDS = 20
ARMED = {"on": False}


class Refused(Exception):
    """A check failed before the command started."""


class SecondStart(Refused):
    pass


class Stopped(Exception):
    """HTCondor asked the job to leave the machine."""


def sha256_stream(handle):
    digest = hashlib.sha256()
    for block in iter(lambda: handle.read(1 << 20), b""):
        digest.update(block)
    return digest.hexdigest()


def sha256_file(path):
    with open(path, "rb") as handle:
        return sha256_stream(handle)


def check_members(tar):
    """Return [(member, clean relative name)] or refuse the whole archive."""
    found, seen = [], set()
    for member in tar:
        parts = [p for p in member.name.split("/") if p not in ("", ".")]
        name = "/".join(parts)
        if member.name.startswith("/") or ".." in parts:
            raise Refused("archive path leaves the scratch folder: %r" % member.name)
        if not (member.isreg() or member.isdir()):
            raise Refused("archive has a link or special file: %r" % member.name)
        if member.isdir():
            if name:
                found.append((member, name))
            continue
        if not name or name in seen:
            raise Refused("archive has an empty or repeated name: %r" % member.name)
        seen.add(name)
        found.append((member, name))
    return found


def unpack(archive, target):
    with tarfile.open(archive, "r:*") as tar:
        members = check_members(tar)
        os.mkdir(target)
        base = os.path.realpath(target)
        for member, name in members:
            path = os.path.join(base, name)
            if os.path.commonpath([base, os.path.realpath(path)]) != base:
                raise Refused("archive path leaves the scratch folder: %r" % name)
            if member.isdir():
                os.makedirs(path, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with tar.extractfile(member) as source, open(path, "xb") as sink:
                shutil.copyfileobj(source, sink, 1 << 20)
            os.chmod(path, 0o755 if member.mode & 0o100 else 0o644)


def read_job_ad(scratch):
    for path in (os.environ.get("_CONDOR_JOB_AD"), os.path.join(scratch, ".job.ad")):
        if path and os.path.isfile(path):
            ad = {}
            with open(path, errors="replace") as handle:
                for line in handle:
                    name, found, value = line.partition(" = ")
                    if found:
                        ad[name.strip().lower()] = value.strip()
            return ad
    raise Refused("no job ad in the sandbox, a second start cannot be excluded")


def claim_start(scratch, receipt):
    """Two marks: our file in receipt/ and NumJobStarts, which counts earlier starts."""
    marker = os.path.join(receipt, "started.json")
    if os.path.exists(marker):
        raise SecondStart("receipt/started.json came back with the job")
    ad = read_job_ad(scratch)
    starts = ad.get("numjobstarts", "0").lower()
    if starts not in ("0", "undefined"):
        raise SecondStart("NumJobStarts was already %s" % starts)
    with open(marker, "x") as handle:
        json.dump({"time": time.time(), "host": os.uname().nodename}, handle)
        handle.flush()
        os.fsync(handle.fileno())
    return ad


def check_place(ad):
    if "deepthought2" in (os.uname().nodename + " " + ad.get("remotehost", "")).lower():
        raise Refused("this host is deepthought2")
    for path in FORBIDDEN:
        try:
            seen = os.path.ismount(path) or bool(os.listdir(path))
        except (FileNotFoundError, NotADirectoryError):
            seen = False
        except OSError:
            seen = True
        if seen:
            raise Refused("%s is visible in the sandbox" % path)


def check_gpu(allowed):
    done = subprocess.run(
        ["nvidia-smi", "--query-gpu=index,uuid,name", "--format=csv,noheader"],
        stdout=subprocess.PIPE, universal_newlines=True, timeout=60, check=True)
    rows = [[cell.strip() for cell in line.split(",", 2)]
            for line in done.stdout.splitlines() if line.count(",") >= 2]
    given = os.environ.get("CUDA_VISIBLE_DEVICES")
    if given is not None:
        # nvidia-smi lists every card of the host, HTCondor names ours here
        marks = [m.strip() for m in given.split(",") if m.strip()]
        if len(marks) != 1:
            raise Refused("CUDA_VISIBLE_DEVICES names %d GPUs, not one" % len(marks))
        mark = marks[0]
        rows = [r for r in rows
                if r[0] == mark or (mark.startswith("GPU-") and r[1].startswith(mark))]
    if len(rows) != 1:
        raise Refused("%d GPUs are visible, not one" % len(rows))
    if rows[0][2] not in allowed:
        raise Refused("GPU %r is not allowed" % rows[0][2])
    return {"uuid": rows[0][1], "name": rows[0][2]}


def pin_to(cpus):
    """Hold the command on its cores, so that CPU seconds stay below cores x time."""
    if not hasattr(os, "sched_setaffinity"):
        return None
    cores = sorted(os.sched_getaffinity(0))
    chosen = random.sample(cores, min(cpus, len(cores)))
    return lambda: os.sched_setaffinity(0, chosen)


def end_group(child):
    for number in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(child.pid, number)
        except (ProcessLookupError, PermissionError):
            return
        try:
            child.wait(timeout=KILL_SECONDS)
        except subprocess.TimeoutExpired:
            pass


def run_command(payload, root, out, seconds, cpus, gpu):
    command = os.path.join(payload, COMMAND)
    if not os.access(command, os.X_OK):
        raise Refused("archive has no executable %s" % COMMAND)
    env = dict(os.environ, CUDA_DEVICE_ORDER="PCI_BUS_ID",
               CUDA_VISIBLE_DEVICES=gpu["uuid"], OMP_NUM_THREADS=str(cpus))
    with open(os.path.join(out, "stdout.txt"), "xb") as stdout, \
            open(os.path.join(out, "stderr.txt"), "xb") as stderr:
        child = subprocess.Popen([command, root, out], cwd=payload, env=env,
                                 stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                 start_new_session=True, preexec_fn=pin_to(cpus))
        try:
            code = child.wait(timeout=seconds)
            return ("complete" if code == 0 else "command_failed"), "exit code %d" % code
        except subprocess.TimeoutExpired:
            return "time_limit", "stopped after %d seconds" % seconds
        finally:
            end_group(child)


def write_result(scratch, receipt, record, out):
    files, skipped = {}, []
    for folder, names, leaves in (os.walk(out) if out else ()):
        for leaf in sorted(names + leaves):
            path = os.path.join(folder, leaf)
            name = "out/" + os.path.relpath(path, out)
            mode = os.lstat(path).st_mode
            if stat.S_ISREG(mode):
                files[name] = {"size": os.path.getsize(path), "sha256": sha256_file(path)}
            elif not stat.S_ISDIR(mode):
                skipped.append(name)
    manifest = json.dumps(dict(record, files=files, skipped=skipped),
                          indent=1, sort_keys=True).encode()
    part = os.path.join(scratch, "result.part")
    with tarfile.open(part, "w") as tar:
        info = tarfile.TarInfo("manifest.json")
        info.size = len(manifest)
        tar.addfile(info, io.BytesIO(manifest))
        for name in sorted(files):
            info = tarfile.TarInfo(name)
            info.size = files[name]["size"]
            with open(os.path.join(out, name[len("out/"):]), "rb") as source:
                tar.addfile(info, source)
    digest = sha256_file(part)
    os.replace(part, os.path.join(receipt, "result.tar"))
    with open(os.path.join(receipt, "result.sha256"), "w") as handle:
        handle.write(digest + "\n")


def on_term(*_):
    if ARMED["on"]:
        ARMED["on"] = False
        raise Stopped()


def main(argv=None):
    parser = argparse.ArgumentParser()
    for name in ("--stage", "--root", "--archive", "--sha256"):
        parser.add_argument(name, required=True)
    parser.add_argument("--limit", type=int, required=True)
    parser.add_argument("--cpus", type=int, required=True)
    parser.add_argument("--gpu-name", action="append", required=True)
    args = parser.parse_args(argv)

    began = time.time()
    scratch = os.path.abspath(os.environ.get("_CONDOR_SCRATCH_DIR") or os.getcwd())
    receipt, out = os.path.join(scratch, "receipt"), os.path.join(scratch, "out")
    os.makedirs(receipt, exist_ok=True)
    record = {"key": args.stage + "/" + args.root, "archive_sha256": args.sha256,
              "job_sha256": sha256_file(os.path.abspath(__file__)),
              "host": os.uname().nodename, "gpu": None, "began": began}
    try:
        ARMED["on"] = True
        ad = claim_start(scratch, receipt)
        check_place(ad)
        archive = os.path.join(scratch, os.path.basename(args.archive))
        found = sha256_file(archive)
        if found != args.sha256:
            raise Refused("archive digest is %s" % found)
        record["gpu"] = check_gpu(args.gpu_name)
        payload = os.path.join(scratch, "payload")
        unpack(archive, payload)
        os.mkdir(out)
        # the input transfer counts: start from the time in the job ad if there is one
        start = ad.get("jobcurrentstartdate", "")
        start = min(began, int(start)) if re.fullmatch(r"\d+", start) else began
        seconds = start + args.limit - time.time()
        if seconds <= 0:
            raise Refused("no time left after transfer and checks")
        status, reason = run_command(payload, args.root, out, seconds, args.cpus, record["gpu"])
    except SecondStart as error:
        if os.path.exists(os.path.join(receipt, "result.tar")):
            return 3  # the result of the first start stays as it is
        status, reason, out = "refused_second_start", str(error), None
    except Refused as error:
        status, reason = "refused", str(error)
    except Stopped:
        status, reason = "evicted", "SIGTERM from HTCondor"
    except Exception as error:  # every failure still returns a result archive
        status, reason = "failed", repr(error)
    finally:
        ARMED["on"] = False
    record.update(status=status, reason=reason, ended=time.time())
    try:
        write_result(scratch, receipt, record, out)
    except Exception as error:
        record.update(status="failed", reason="output not packed: %r, before that %s, %s"
                      % (error, status, reason))
        write_result(scratch, receipt, record, None)
    return 0 if record["status"] == "complete" else 1


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, on_term)
    sys.exit(main())
