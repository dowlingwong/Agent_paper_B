#!/usr/bin/env python3
"""Deploy §4A v6 root A on deepthought2 and copy root B on deepthought (tier 2, no launch)."""
from __future__ import annotations
import hashlib, json, os, shutil, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

A_HOST = "deepthought2"
A_ROOT = "/var/tmp/pbc-20261217-39-a4"
V5_ROOT = "/var/tmp/pbc-20261217-30-a4"
A_OUT = "/tmp/pbc-20261217-39-root-deploy-a1"
A_BUNDLE = "/tmp/pbc-20261217-39-bundle-v4"
B_HOST = "deepthought"
B_ROOT = "/work/dwong/pbc-20261217-39-a4/campaign-copy"
B_OUT = "/tmp/pbc-20261217-39-root-deploy-b1"
STAGE_HOST = "deepthought"
STAGE = "/dev/shm/pbc-20261217-39-staging"
EXPECT = "0792d6e6966140ab89849554e299e3f908c8e272"
BUNDLE_LOCAL = Path(__file__).resolve().parent.parent / "bundle39-v4"
EVID = Path(__file__).resolve().parent / "deploy-a1"
SSH_OPTS = ["-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=4",
            "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=4",
            "-o", "SetEnv=BASH_ENV=/dev/null"]
BASE_FILES = {
 ".gitattributes":"34448b82c17d60fec9b65b1f093c115ddbaadc04beb1b0140b6bfed2e012a930",
 "LICENSE":"50cbab8a892c5f2993b8c7351a99182507472def3b1374558308605d99b86b32",
 "README.md":"76ead24ea3de5a52610c755ffa0b6e7cb51e3c413f124a3776bc6f16b694474e",
 "config.json":"ddc63e1c717afa86c865bb5e01313d89d72bb53b97ad4a8a03ba8510c0621670",
 "merges.txt":"a9d356d7bdf1ef4949e3e748e95b8e10ad9d4e2e838eddc38a0a7b6b94d1db8d",
 "model.safetensors-00001-of-00002.safetensors":"df547074dce70532a0493e5433152bd17a65efb89088cfabc2e7e2371a93d712",
 "model.safetensors-00002-of-00002.safetensors":"590fbaac095dd31db886c322d9d2f7df47777966391acf306ddddc3e4e3a15ef",
 "model.safetensors.index.json":"eae340074abb0a5f31a6621f7ae8e8248a7c1790df04a722c4e4b70c2a6d1dbb",
 "preprocessor_config.json":"27225450ac9c6529872ee1924fcb0962ff5634834f817040f444118116f4e516",
 "tokenizer.json":"fe000e3ed39ed12b8d2481d527d44f93c65d37e87645d2dcc80d1bf9d50d2927",
 "tokenizer_config.json":"3891e840d7dc5fca0af33d3a25083a735e36fe06214e3f707024820cb6b9f89c",
 "video_preprocessor_config.json":"d039cd7d88b3502a99edd455496b75b44ecf7dd3b3669748bafac37e6cecc085",
 "vocab.json":"ce99b4cb2983d118806ce0a8b777a35b093e2000a503ebde25853284c9dfa003",
}

def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def log(msg):
    line = f"{now()} {msg}"
    print(line, flush=True)
    EVID.mkdir(parents=True, exist_ok=True)
    with (EVID / "deploy.log").open("a") as fh:
        fh.write(line + "\n")

def run_ssh(host, cmd, timeout=60, input_bytes=None, tries=6):
    last = (255, b"", b"no attempt")
    for attempt in range(tries):
        try:
            p = subprocess.run(["ssh", *SSH_OPTS, host, cmd], input=input_bytes,
                               capture_output=True, timeout=timeout)
            if p.returncode in (255, 124):
                last = (p.returncode, p.stdout, p.stderr)
                time.sleep(2)
                continue
            return p.returncode, p.stdout, p.stderr
        except subprocess.TimeoutExpired:
            last = (124, b"", b"timeout")
            log(f"SSH_RETRY host={host} attempt={attempt+1} cmd={cmd[:60]!r}")
            time.sleep(2)
    return last

def save(name, data):
    (EVID / name).write_bytes(data if isinstance(data, bytes) else data.encode())

def stream(src_host, src_cmd, dst_host, dst_cmd, timeout=1800):
    p1 = subprocess.Popen(["ssh", *SSH_OPTS, src_host, src_cmd],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          start_new_session=True)
    p2 = subprocess.Popen(["ssh", *SSH_OPTS, dst_host, dst_cmd],
                          stdin=p1.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          start_new_session=True)
    p1.stdout.close()
    try:
        o2, e2 = p2.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        p2.kill(); p1.kill(); raise RuntimeError("stream timeout")
    try:
        o1, e1 = p1.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        p1.kill(); raise RuntimeError("source stream timeout")
    if p1.returncode != 0 or p2.returncode != 0:
        raise RuntimeError(f"stream rc src={p1.returncode} dst={p2.returncode} "
                           f"err1={e1[-300:]!r} err2={e2[-300:]!r}")
    return o1, o2

def main():
    EVID.mkdir(parents=True, exist_ok=True)
    log(f"DEPLOY_START expect={EXPECT}")
    # preflight: targets absent
    rc, out, err = run_ssh(A_HOST, f"test ! -e {A_ROOT} && test ! -e {A_OUT} && echo ABSENT")
    if not (rc == 0 and b"ABSENT" in out):
        raise SystemExit(f"HOLD: A target/out exists or unreachable rc={rc} out={out[-200:]!r} err={err[-200:]!r}")
    rc, out, err = run_ssh(B_HOST, f"test ! -e {B_ROOT} && test ! -e /var/tmp/pbc-20261217-39-a4 && test ! -e {B_OUT} && echo ABSENT")
    if not (rc == 0 and b"ABSENT" in out):
        raise SystemExit(f"HOLD: B target/alias/out exists or unreachable rc={rc} out={out[-200:]!r}")
    # staging must be at expected commit
    rc, out, err = run_ssh(STAGE_HOST, f"git -C {STAGE}/src rev-parse HEAD && git -C {STAGE}/src status --porcelain --untracked-files=all && test -f {STAGE}/pins-full.json && test -f {STAGE}/clientdeps.sha256 && test -d {STAGE}/clientdeps && echo STAGE_OK")
    if rc != 0 or EXPECT.encode() not in out or b"STAGE_OK" not in out:
        raise SystemExit(f"HOLD: staging not ready rc={rc} out={out[-300:]!r} err={err[-200:]!r}")
    log("PREFLIGHT_OK")
    # 1. make dirs and upload bundle to A
    rc, out, err = run_ssh(A_HOST, f"mkdir -p {A_ROOT} {A_OUT} {A_BUNDLE} && chmod 700 {A_ROOT} {A_OUT} && echo pbc-20261217-39-root-deploy-a1 > {A_OUT}/KEY && echo OK")
    if rc != 0:
        raise SystemExit(f"FAIL: mkdir A rc={rc} {err[-300:]!r}")
    rc, out, err = run_ssh(B_HOST, f"mkdir -p {B_OUT} && echo pbc-20261217-39-root-deploy-b1 > {B_OUT}/KEY && echo OK")
    if rc != 0:
        raise SystemExit(f"FAIL: mkdir B out rc={rc} {err[-300:]!r}")
    # build clean bundle tgz locally
    tgz = subprocess.run(["tar", "--exclude=__pycache__", "--exclude=.DS_Store", "--exclude=._*",
                          "-C", str(BUNDLE_LOCAL), "-czf", "-", "."],
                         check=True, capture_output=True, env={**os.environ, "COPYFILE_DISABLE": "1"}).stdout
    rc, out, err = run_ssh(A_HOST, f"rm -rf {A_BUNDLE} && mkdir -p {A_BUNDLE} && tar -C {A_BUNDLE} -xzf - && echo BUNDLE_OK", input_bytes=tgz, timeout=120)
    if rc != 0 or b"BUNDLE_OK" not in out:
        raise SystemExit(f"FAIL: upload bundle A rc={rc} {err[-300:]!r}")
    log(f"BUNDLE_A_UPLOADED bytes={len(tgz)}")
    # 2. copy model + data cache locally from v5 root on deepthought2, verify digests and receipt
    base_json = json.dumps(BASE_FILES, sort_keys=True)
    py = r'''
import hashlib, json, os, shutil, time
from pathlib import Path
ROOT=Path("/var/tmp/pbc-20261217-39-a4"); V5=Path("/var/tmp/pbc-20261217-30-a4")
EXPECT=json.loads(os.environ["BASE_JSON"])
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()
model_src=V5/"models"/"qwen3.5-4b-base"; model_dst=ROOT/"models"/"qwen3.5-4b-base"
cache_src=V5/"data_cache_20261127T134927Z"; cache_dst=ROOT/"data_cache_20261127T134927Z"
(ROOT/"models").mkdir(parents=True,exist_ok=True,mode=0o700)
if model_dst.exists(): raise SystemExit("STOP: model dest exists")
shutil.copytree(model_src, model_dst)
if cache_dst.exists(): raise SystemExit("STOP: cache dest exists")
shutil.copytree(cache_src, cache_dst)
def files(d):
    return sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file())
if sorted(files(model_src)) != sorted(EXPECT): raise SystemExit("STOP: v5 model file list differs from pins")
model_files={n:sha(model_dst/n) for n in sorted(EXPECT)}
if model_files != EXPECT: raise SystemExit("STOP: copied model digest mismatch")
src_cache={n:sha(cache_src/n) for n in files(cache_src)}
dst_cache={n:sha(cache_dst/n) for n in files(cache_dst)}
if src_cache != dst_cache or not dst_cache: raise SystemExit("STOP: data cache copy digest mismatch")
out=ROOT/"input-copy-receipts"; out.mkdir(parents=True,exist_ok=True,mode=0o700)
rec={
 "model":{"source":str(model_src),"destination":str(model_dst),"files":model_files,
          "all_equal_d3c_deployment_pins":True,"verified_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())},
 "data_cache":{"source":str(cache_src),"destination":str(cache_dst),"files":dst_cache,
               "file_count":len(dst_cache),"verified_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())},
 "source_run_root":str(V5),"copied_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
}
(out/"local-input-copy.json").write_text(json.dumps(rec,indent=1,sort_keys=True)+"\n")
print(json.dumps({"ok":True,"model_files":len(model_files),"cache_files":len(dst_cache)}))
'''
    quoted = base_json.replace("'", "'\"'\"'")
    rc, out, err = run_ssh(A_HOST, f"BASE_JSON='{quoted}' /usr/bin/python3 -B - <<'PYF'\n{py}\nPYF", timeout=1800)
    save("input-copy.json", out)
    log(f"INPUT_COPY rc={rc} out={out[-200:]!r} err={err[-200:]!r}")
    if rc != 0:
        raise SystemExit(f"FAIL: local input copy rc={rc} {out[-300:]!r} {err[-300:]!r}")
    rc, out, err = run_ssh(A_HOST, f"cat {A_ROOT}/input-copy-receipts/local-input-copy.json", timeout=60)
    save("local-input-copy.json", out)
    if rc != 0:
        raise SystemExit("FAIL: read local input receipt")
    rec = json.loads(out)
    if rec.get("model", {}).get("files") != BASE_FILES or rec.get("data_cache", {}).get("file_count", 0) <= 0:
        raise SystemExit("FAIL: input receipt mismatch")
    log("INPUT_COPY_VERIFIED")
    # 3. stream static root A from staging on deepthought to deepthought2
    static_paths = ("a4_job.py a4_start_check.py lease_runner.py launch_wrapper.py "
                    "roster.json x_model.json donor_counts_by_cell_and_fold.json folds.json "
                    "observed.json scripts src clientdeps clientdeps.sha256")
    log("STATIC_A_STREAM_START")
    stream(STAGE_HOST, f"tar -C {STAGE} -cf - {static_paths}",
           A_HOST, f"tar -C {A_ROOT} -xf -", timeout=1800)
    rc, out, err = run_ssh(A_HOST,
        f"set -e; test \"$(git -C {A_ROOT}/src rev-parse HEAD)\" = {EXPECT}; "
        f"git -C {A_ROOT}/src checkout -- .; "
        f"test -z \"$(git -C {A_ROOT}/src status --porcelain --untracked-files=all)\"; "
        f"chmod 755 {A_ROOT}/a4_job.py {A_ROOT}/a4_start_check.py {A_ROOT}/lease_runner.py {A_ROOT}/launch_wrapper.py {A_ROOT}/scripts/*.sh {A_ROOT}/scripts/*.py; "
        f"(cd {A_ROOT} && sha256sum -c clientdeps.sha256 >/dev/null); echo STATIC_OK", timeout=180)
    log(f"STATIC_A rc={rc} out={out[-200:]!r} err={err[-200:]!r}")
    if rc != 0:
        raise SystemExit(f"FAIL: static A check rc={rc} {err[-500:]!r}")
    # 4. run remote_finish_A.sh in remote tmux session named like the key
    runner = f'''#!/bin/bash
set -u
OUT={A_OUT}
export PYTHONDONTWRITEBYTECODE=1
bash {A_BUNDLE}/remote_finish_A.sh {A_ROOT} {A_BUNDLE} "$OUT" {EXPECT} > "$OUT/remote_finish_A.out" 2> "$OUT/remote_finish_A.err"
echo $? > "$OUT/remote_finish_A.rc"
'''
    rc, out, err = run_ssh(A_HOST, f"cat > {A_OUT}/finish_a_runner.sh <<'EOF'\n{runner}\nEOF\nchmod 755 {A_OUT}/finish_a_runner.sh && echo RUNNER_OK", timeout=60)
    if rc != 0 or b"RUNNER_OK" not in out:
        raise SystemExit(f"FAIL write finish runner rc={rc} out={out[-200:]!r} err={err[-200:]!r}")
    # upload bundle to deepthought too (copy root B finish script and helpers)
    rc, out, err = run_ssh(B_HOST, f"rm -rf {A_BUNDLE} && mkdir -p {A_BUNDLE} && tar -C {A_BUNDLE} -xzf - && echo BUNDLE_OK", input_bytes=tgz, timeout=120)
    if rc != 0 or b"BUNDLE_OK" not in out:
        raise SystemExit(f"FAIL: upload bundle B rc={rc} {err[-300:]!r}")
    rc, out, err = run_ssh(A_HOST,
        f"tmux kill-session -t pbc-20261217-39-root-deploy-a1 2>/dev/null || true; "
        f"rm -f {A_OUT}/remote_finish_A.rc; "
        f"tmux new-session -d -s pbc-20261217-39-root-deploy-a1 'bash {A_OUT}/finish_a_runner.sh'; "
        f"sleep 1; tmux display-message -p -t pbc-20261217-39-root-deploy-a1 'pane=#{{pane_id}} pid=#{{pane_pid}}'", timeout=60)
    save("finish_a_tmux.txt", out + err)
    log(f"FINISH_A_LAUNCHED rc={rc} {out[-200:]!r} {err[-100:]!r}")
    if rc != 0:
        raise SystemExit(f"FAIL launch finish A tmux rc={rc}")
    # poll remote rc
    deadline = time.monotonic() + 1200
    rcval = None
    while time.monotonic() < deadline:
        rc2, o2, e2 = run_ssh(A_HOST, f"cat {A_OUT}/remote_finish_A.rc 2>/dev/null", timeout=60, tries=2)
        if rc2 == 0 and o2.strip():
            try:
                rcval = int(o2.strip())
            except ValueError:
                rcval = None
            if rcval is not None:
                break
        time.sleep(5)
    if rcval is None:
        raise SystemExit("FAIL: finish A did not produce rc within timeout")
    for name in ("remote_finish_A.out", "remote_finish_A.err", "build_pins.json", "prep_checks.out",
                 "prep_checks.err", "wrapper_verify.json", "wrapper_verify.err", "final_sha256.txt",
                 "root_entries.txt"):
        rc2, o2, e2 = run_ssh(A_HOST, f"cat {A_OUT}/{name} 2>/dev/null || true", timeout=60, tries=2)
        save(name, o2)
    log(f"FINISH_A_DONE rc={rcval}")
    if rcval != 0:
        raise SystemExit(f"FAIL: remote_finish_A rc={rcval}; see evidence deploy-a1")
    try:
        prep = json.loads((EVID / "prep_checks.out").read_text())
        wrapper = None
        for line in (EVID / "wrapper_verify.json").read_text().splitlines():
            if line.strip().startswith("{"):
                wrapper = json.loads(line)
        if prep.get("ok") is not True or prep.get("errors"):
            raise SystemExit(f"FAIL: prep checks {prep.get('errors')}")
        if not wrapper or wrapper.get("ok") is not True or wrapper.get("durable_root") != A_ROOT:
            raise SystemExit("FAIL: wrapper A verify not ok")
        if len(wrapper.get("controller", {}).get("client_versions", {})) != 23:
            raise SystemExit("FAIL: wrapper A client versions")
        log(f"PREP_AND_WRAPPER_A_OK prep_checks={len(prep.get('checks',{}))}")
    except Exception as exc:
        raise SystemExit(f"FAIL parsing A outputs: {exc}")
    # 5. prepare copy root B on deepthought
    rc, out, err = run_ssh(B_HOST, f"mkdir -p {B_ROOT} && chmod 700 {B_ROOT} && echo OK", timeout=60)
    if rc != 0:
        raise SystemExit(f"FAIL mkdir B rc={rc} {err[-200:]!r}")
    b_static = ("a4_job.py a4_start_check.py lease_runner.py launch_wrapper.py pins-full.json "
                "pins-first-pair.json clientdeps.sha256 roster.json x_model.json "
                "donor_counts_by_cell_and_fold.json folds.json observed.json scripts")
    log("STATIC_B_STREAM_START")
    stream(A_HOST, f"tar -C {A_ROOT} -cf - {b_static}",
           B_HOST, f"tar -C {B_ROOT} -xf -", timeout=900)
    log("STATIC_B_STREAM_DONE")
    rc, out, err = run_ssh(B_HOST,
        f"bash {A_BUNDLE}/finish_B.sh {B_ROOT} {STAGE} /var/tmp/pbc-20261217-39-a4 {EXPECT} {B_OUT} > {B_OUT}/finish_B.out 2> {B_OUT}/finish_B.err; "
        f"echo $? > {B_OUT}/finish_B.rc", timeout=1800)
    for name in ("finish_B.out", "finish_B.err", "finish_B.rc", "wrapper_verify_b.json",
                 "wrapper_verify_b.err", "b_sha256.txt"):
        rc2, o2, e2 = run_ssh(B_HOST, f"cat {B_OUT}/{name} 2>/dev/null || true", timeout=60, tries=2)
        save(name, o2)
    try:
        brc = int((EVID / "finish_B.rc").read_text().strip())
    except Exception:
        brc = -1
    log(f"FINISH_B rc={brc} err_tail={(EVID/'finish_B.err').read_text()[-300:]!r}")
    if brc != 0:
        raise SystemExit(f"FAIL: finish_B rc={brc}")
    # B finish_B needs bundle path: copy bundle to deepthought too (not present in driver); it was uploaded only to A
    # (handled before call below by ensure_bundle_b)
    wrapper_b = None
    for line in (EVID / "wrapper_verify_b.json").read_text().splitlines():
        if line.strip().startswith("{"):
            wrapper_b = json.loads(line)
    if not wrapper_b or wrapper_b.get("ok") is not True or wrapper_b.get("durable_root") != B_ROOT:
        raise SystemExit("FAIL: wrapper B verify not ok")
    log("FINISH_B_VERIFIED")
    # 6. collect A root final digests and entries details
    rc, out, err = run_ssh(A_HOST, f"cd {A_ROOT} && grep -v '^SRC_HEAD=' {A_OUT}/final_sha256.txt > {A_OUT}/final_sha256_check.txt && sha256sum -c {A_OUT}/final_sha256_check.txt && echo DIGESTS_OK", timeout=180)
    save("digests_check.txt", out + err)
    if rc != 0 or b"DIGESTS_OK" not in out:
        raise SystemExit("FAIL: A final digests do not verify")
    rc, out, err = run_ssh(A_HOST, f"cat {A_OUT}/build_pins.json", timeout=60)
    save("build_pins_cat.json", out)
    receipt = {
        "schema": "paperb_compute_a4_v6_root_deploy/v1",
        "task": "compute/20261217-39",
        "code_commit": EXPECT,
        "run_root": A_ROOT, "run_host": A_HOST,
        "copy_root": B_ROOT, "copy_host": B_HOST,
        "alias_on_deepthought": A_ROOT,
        "model_files_verified": len(BASE_FILES),
        "data_cache_files": rec["data_cache"]["file_count"],
        "clientdeps_files": 2000,
        "final_digests_sha256": hashlib.sha256((EVID / "final_sha256.txt").read_bytes()).hexdigest(),
        "root_entries_sha256": hashlib.sha256((EVID / "root_entries.txt").read_bytes()).hexdigest(),
        "prep_checks": len(prep.get("checks", {})),
        "prep_errors": prep.get("errors"),
        "wrapper_a": {"ok": wrapper.get("ok"), "durable_root": wrapper.get("durable_root"),
                      "client_versions": len(wrapper.get("controller", {}).get("client_versions", {}))},
        "wrapper_b": {"ok": wrapper_b.get("ok"), "durable_root": wrapper_b.get("durable_root")},
        "deployed_utc": now(),
    }
    (EVID / "deploy-receipt.json").write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
    log("DEPLOY_ALL_DONE")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit as exc:
        log(f"DEPLOY_STOP {exc}")
        raise
    except Exception as exc:
        log(f"DEPLOY_FAIL {type(exc).__name__}: {exc}")
        sys.exit(1)
