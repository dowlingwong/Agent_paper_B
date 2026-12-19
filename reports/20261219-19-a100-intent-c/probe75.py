#!/usr/bin/env python3
"""compute/20261219-75: isolated A100 single-card dual-service synthetic probe (engineering only)."""
from __future__ import annotations
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

IWD = Path(__file__).resolve().parent
JOB_KEY = "pbc-20261219-75-a100-probe-c"
TASK = "compute/20261219-75"
IMAGE_DIGEST = "ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949"
GEMMA_NAME = "google_gemma-4-31B-it-Q4_K_M.gguf"
GEMMA_SHA = "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75"
QWEN_DIR_NAME = "qwen3.5-4b-base"
QWEN_FILES = {
    ".gitattributes": "34448b82c17d60fec9b65b1f093c115ddbaadc04beb1b0140b6bfed2e012a930",
    "LICENSE": "50cbab8a892c5f2993b8c7351a99182507472def3b1374558308605d99b86b32",
    "README.md": "76ead24ea3de5a52610c755ffa0b6e7cb51e3c413f124a3776bc6f16b694474e",
    "config.json": "ddc63e1c717afa86c865bb5e01313d89d72bb53b97ad4a8a03ba8510c0621670",
    "merges.txt": "a9d356d7bdf1ef4949e3e748e95b8e10ad9d4e2e838eddc38a0a7b6b94d1db8d",
    "model.safetensors-00001-of-00002.safetensors": "df547074dce70532a0493e5433152bd17a65efb89088cfabc2e7e2371a93d712",
    "model.safetensors-00002-of-00002.safetensors": "590fbaac095dd31db886c322d9d2f7df47777966391acf306ddddc3e4e3a15ef",
    "model.safetensors.index.json": "eae340074abb0a5f31a6621f7ae8e8248a7c1790df04a722c4e4b70c2a6d1dbb",
    "preprocessor_config.json": "27225450ac9c6529872ee1924fcb0962ff5634834f817040f444118116f4e516",
    "tokenizer.json": "fe000e3ed39ed12b8d2481d527d44f93c65d37e87645d2dcc80d1bf9d50d2927",
    "tokenizer_config.json": "3891e840d7dc5fca0af33d3a25083a735e36fe06214e3f707024820cb6b9f89c",
    "video_preprocessor_config.json": "d039cd7d88b3502a99edd455496b75b44ecf7dd3b3669748bafac37e6cecc085",
    "vocab.json": "ce99b4cb2983d118806ce0a8b777a35b093e2000a503ebde25853284c9dfa003",
}
SIDECAR_DIGEST = "a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e"
SIDECAR_PORT = 18088
PROPOSER_PORT = 18087
CLK_TCK = os.sysconf("SC_CLK_TCK")
T0 = time.time()


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(msg):
    print(f"[{utc()}] {msg}", flush=True)


def sha256_file(path: Path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=60, env=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
        return {"cmd": cmd, "rc": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
    except Exception as exc:
        return {"cmd": cmd, "error": repr(exc), "rc": None, "stdout": "", "stderr": ""}


def http_json(url, payload=None, timeout=120):
    t0 = time.perf_counter()
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="POST" if payload is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return {"ok": True, "status": resp.status, "seconds": time.perf_counter() - t0,
                    "json": json.loads(raw.decode()), "raw_bytes": len(raw)}
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        return {"ok": False, "status": exc.code, "seconds": time.perf_counter() - t0,
                "body": raw.decode(errors="replace")[:1000], "error": f"HTTPError {exc.code}"}
    except Exception as exc:
        return {"ok": False, "status": None, "seconds": time.perf_counter() - t0, "error": repr(exc)}


def wait_health(url, pid, timeout=300, digest_expected=None):
    t0 = time.perf_counter()
    last = ""
    while time.perf_counter() - t0 < timeout:
        if pid is not None and pid.poll() is not None:
            return {"ok": False, "seconds": time.perf_counter() - t0, "error": "process exited before health",
                    "last": last}
        r = http_json(url, timeout=3)
        if r["ok"] and r.get("json", {}).get("status") == "ok":
            j = r["json"]
            if digest_expected is not None and j.get("digest") != digest_expected:
                return {"ok": False, "seconds": time.perf_counter() - t0,
                        "error": f"health digest mismatch {j.get('digest')}", "json": j}
            return {"ok": True, "seconds": time.perf_counter() - t0, "json": j,
                    "first_http_s": r["seconds"]}
        last = r.get("error") or r.get("body") or str(r.get("status"))
        time.sleep(0.5)
    return {"ok": False, "seconds": time.perf_counter() - t0, "error": "health timeout", "last": last}


def read_stat(pid):
    try:
        raw = Path(f"/proc/{pid}/stat").read_text()
        rp = raw.rfind(")")
        rest = raw[rp + 2:].split()
        # fields after comm: state(0) ppid(1) ... utime(11) stime(12)
        ppid = int(rest[1])
        utime = int(rest[11])
        stime = int(rest[12])
        return {"ppid": ppid, "ticks": utime + stime}
    except Exception:
        return None


def read_rss_kb(pid):
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    except Exception:
        pass
    return 0


def tree_pids(root_pid):
    if root_pid is None:
        return []
    stats = {}
    try:
        for p in Path("/proc").iterdir():
            if p.name.isdigit():
                s = read_stat(int(p.name))
                if s is not None:
                    stats[int(p.name)] = s
    except Exception:
        pass
    if root_pid not in stats:
        return []
    out = {root_pid}
    changed = True
    while changed:
        changed = False
        for pid, s in stats.items():
            if pid not in out and s["ppid"] in out:
                out.add(pid)
                changed = True
    return sorted(out)


def proc_metrics(root_pid):
    pids = tree_pids(root_pid)
    ticks = 0
    rss = 0
    for pid in pids:
        s = read_stat(pid)
        if s:
            ticks += s["ticks"]
        rss += read_rss_kb(pid)
    return {"pids": pids, "ticks": ticks, "rss_kb": rss}

import ctypes
import math
import uuid
import socket
import concurrent.futures
import traceback

OUT = IWD/'receipt'
BIN = Path('/opt/r1/llama/bin/llama-server')
PIN = '620d2225cc436ab0b001e3200e590e3b286ef9ab'
SERVER = 'http://127.0.0.1:'
DATA = {'key':JOB_KEY,'status':'FAIL','started':utc(),'requests':[],'services':{},'errors':[]}
PROC = {}
SAMPLES = []
STOP = threading.Event()

def check(ok,why):
    if not ok:
        raise ValueError(why)

def save():
    p=OUT/'result.tmp'
    p.write_text(json.dumps(DATA,indent=2,sort_keys=True,allow_nan=False)+'\n')
    p.replace(OUT/'result.json')

def assigned(cv,assignments):
    check(re.fullmatch(r'GPU-[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}',cv),'expected a single CUDA_VISIBLE_DEVICES full UUID')
    check(assignments,'missing independent AssignedGPUs')
    for raw in assignments:
        value=raw.strip().strip('"').lower().replace('gpu_','gpu-')
        check((value==cv.lower() or value==cv[:12].lower()),'AssignedGPUs differs or multiple devices allocated')
    return cv

def get_assignment():
    ad={}
    sources={}
    for k in ('_CONDOR_JOB_AD','_CONDOR_MACHINE_AD'):
        p=os.environ.get(k)
        if p and Path(p).is_file():
            attrs={l.split('=',1)[0].strip().lower():l.split('=',1)[1].strip().strip('"') for l in Path(p).read_text().splitlines() if '=' in l}
            if k=='_CONDOR_JOB_AD':
                ad={x:attrs.get(x) for x in ('jobstartdate','qdate','globaljobid','requestgpus','numjobstarts','containerimage')}
            if 'assignedgpus' in attrs and attrs['assignedgpus'].lower()!='undefined':
                sources[k]=attrs['assignedgpus']
    for k in ('PBC_ASSIGNED','_CONDOR_AssignedGPUs','AssignedGPUs'):
        if os.environ.get(k) and os.environ[k] not in ('UNASSIGNED','undefined'):
            sources[k]=os.environ[k]
    cv=os.environ.get('CUDA_VISIBLE_DEVICES','')
    DATA.update(job_ad=ad,assignment=sources,cuda_visible_devices=cv)
    save()
    assigned(cv,list(sources.values()))
    check(ad.get('requestgpus')=='1' and IMAGE_DIGEST in str(ad.get('containerimage')),'unexpected job ad')
    check(int(ad.get('numjobstarts') or '0')<=1,'replay')
    remaining=int(ad['jobstartdate'])+2100-int(time.time())
    check(remaining>180,'insufficient time after transfer')
    signal.alarm(min(remaining,1450))
    return cv

def verify_cuda(cv):
    lib=ctypes.CDLL('libcuda.so.1')
    count,dev,uid=ctypes.c_int(),ctypes.c_int(),(ctypes.c_ubyte*16)()
    check(lib.cuInit(0)==0 and lib.cuDeviceGetCount(ctypes.byref(count))==0 and count.value==1,'CUDA count')
    check(lib.cuDeviceGet(ctypes.byref(dev),0)==0 and lib.cuDeviceGetUuid(ctypes.byref(uid),dev)==0,'CUDA identity')
    check('GPU-'+str(uuid.UUID(bytes=bytes(uid)))==cv,'CUDA identity differs from lease')

def snapshot(cv):
    raw=run(['nvidia-smi','-i',cv,'--query-gpu=uuid,name,memory.total,memory.used,memory.free','--format=csv,noheader,nounits'],timeout=5)
    check(raw.get('rc')==0,'nvidia-smi unavailable')
    uid,name,total,used,free=[x.strip() for x in raw['stdout'].split(',')]
    check(uid==cv and name=='NVIDIA A100-PCIE-40GB','wrong accelerator')
    return dict(uuid=uid,name=name,total=int(total),used=int(used),free=int(free))

def monitor(cv):
    try:
        prior={}
        with (OUT/'monitor.jsonl').open('x') as out:
            while not STOP.is_set():
                gpu=snapshot(cv)
                now=time.monotonic()
                row=dict(t=now,used_mib=gpu['used'],free_mib=gpu['free'])
                for k,proc in list(PROC.items()):
                    m=proc_metrics(proc.pid)
                    t,ticks=prior.get(k,(now,m['ticks']))
                    m['cpu_pct']=max(0,m['ticks']-ticks)*100/(CLK_TCK*max(now-t,1e-6))
                    prior[k]=(now,m['ticks'])
                    row[k]=m
                SAMPLES.append(row)
                out.write(json.dumps(row)+'\n')
                out.flush()
                STOP.wait(0.5)
    except Exception as e:
        DATA['errors'].append('monitor '+repr(e))
        STOP.set()

def launch(name,cmd,port,cv,digest=None):
    check(not STOP.is_set() and os.environ['CUDA_VISIBLE_DEVICES']==cv,'assignment changed')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',port))
    start=time.monotonic()
    with (OUT/(name+'.log')).open('xb') as f:
        proc=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    PROC[name]=proc
    record={'pid':proc.pid,'argv':cmd,'cuda':cv}
    DATA['services'][name]=record
    health=wait_health(SERVER+str(port)+'/health',proc,digest_expected=digest)
    record.update(health=health,startup_s=time.monotonic()-start)
    save()
    check(proc.poll() is None and health['ok'],name+' health failed')

def valid(name,response):
    check(response.get('ok') and response.get('status')==200,name+' HTTP request failed')
    j=response['json']
    if name=='proposer':
        check(len(j['choices'])==1 and j['choices'][0]['message']['content'].strip(),'empty generation')
        n=j['usage']['completion_tokens']
        check(isinstance(n,int) and n>0,'empty token count')
        response['tokens_per_s']=n/response['seconds']
    else:
        probs=j['probs']
        check(j['digest']==SIDECAR_DIGEST and j['version']==DATA['services']['sidecar']['health']['json']['version'],'wrong Kev pin')
        check(isinstance(probs,list) and len(probs)==12 and all(type(x) in (float,int) and math.isfinite(x) and 0<=x<=1 for x in probs) and abs(sum(probs)-1.0)<=1e-5,'invalid probabilities')

def requests(names):
    check(not STOP.is_set() and all(p.poll() is None for p in PROC.values()),'service lost')
    payload={
        'proposer':(PROPOSER_PORT,'/v1/chat/completions',{'model':'gemma4_31b','messages':[{'role':'user','content':'Synthetic engineering probe. Reply only with OK.'}],'max_tokens':32,'temperature':0.0,'seed':123}),
        'sidecar':(SIDECAR_PORT,'/forecast',{'row':{'node':'mlgym_fmnist','features':{'synthetic':True},'prompt':{'state':'Synthetic engineering probe state for timing only.','proposal':'Synthetic proposal for timing only.'}}})
    }
    start=time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(names)) as pool:
        futures={}
        for name in names:
            port,path,body=payload[name]
            futures[name]=pool.submit(http_json,SERVER+str(port)+path,body,120)
        responses={k:v.result() for k,v in futures.items()}
    elapsed=time.monotonic()-start
    DATA['requests'].append(dict(seconds=elapsed,responses=responses))
    save()
    for name in names:
        valid(name,responses[name])
    check(all(p.poll() is None for p in PROC.values()),'child exited')

def trial(cv):
    verify_cuda(cv)
    DATA['initial']=snapshot(cv)
    check(DATA['initial']['free']>=34000,'insufficient free memory')
    root=IWD/QWEN_DIR_NAME
    for name in QWEN_FILES:
        if name.endswith('.safetensors'):
            check(not (root/name).exists(),'duplicate shard')
            (IWD/name).rename(root/name)
    check(set(p.name for p in root.iterdir())==set(QWEN_FILES),'wrong Qwen file set')
    files={**{root/k:v for k,v in QWEN_FILES.items()}, IWD/GEMMA_NAME:GEMMA_SHA}
    DATA['hashes']={}
    for path,expected in files.items():
        check(path.is_file() and not path.is_symlink(),'missing model input')
        digest=sha256_file(path)
        DATA['hashes'][path.name]=digest
        check(digest==expected,'input digest '+path.name)
    sc=[sys.executable,'-B',str(IWD/'sidecar75.py'),str(IWD)]
    bind=run(sc+['check'],timeout=160)
    DATA['bind']=bind
    save()
    check(bind['rc']==0 and bind['stdout'].strip().endswith(SIDECAR_DIGEST+' '+str(SIDECAR_PORT)),'A5 binding refused')
    commit=Path('/opt/r1/LLAMA_CPP_COMMIT').read_text().strip()
    check(commit==PIN,'llama.cpp revision')
    DATA.update(image=IMAGE_DIGEST,commit=commit,binaries={p.name:sha256_file(p) for p in BIN.parent.iterdir() if p==BIN or 'libggml-cuda' in p.name},version=run([str(BIN),'--version']))
    check(DATA['version']['rc']==0 and PIN[:9] in str(DATA['version']),'server version')
    prop=[str(BIN),'-m',str(IWD/GEMMA_NAME),'--alias','gemma4_31b','-c','32768','-ngl','999','-np','1','--jinja','--chat-template-kwargs','{"enable_thinking":false}','--cache-type-k','q8_0','--cache-type-v','q8_0','--no-webui','--host','127.0.0.1','--port',str(PROPOSER_PORT),'--threads','2']
    launch('proposer',prop,PROPOSER_PORT,cv)
    launch('sidecar',sc,SIDECAR_PORT,cv,SIDECAR_DIGEST)
    for name in ('proposer','sidecar'):
        for i in range(3):
            requests([name])
    requests(['proposer','sidecar'])
    check(len(DATA['requests'])==7,'missing requests')
    for name in PROC:
        rows=[r['responses'][name] for r in DATA['requests'] if name in r['responses']]
        check(len(rows)==4,'missing response')
        DATA['services'][name]['requests_per_s']=len(rows)/sum(r['seconds'] for r in rows)

def cleanup():
    for name,p in reversed(list(PROC.items())):
        try:
            if p.poll() is not None:
                DATA['errors'].append(name+' exited before teardown')
            else:
                os.killpg(p.pid,signal.SIGTERM)
                try:
                    p.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid,signal.SIGKILL)
                    p.wait(timeout=5)
                    DATA['errors'].append(name+' required KILL')
            DATA['services'][name]['exit']=p.poll()
            check(p.poll() is not None and not Path('/proc/'+str(p.pid)).exists(),name+' still present')
        except Exception as exc:
            DATA['errors'].append('cleanup '+repr(exc))

def interrupted(*args):
    raise TimeoutError('job shutdown or deadline')

def main():
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGALRM):
        signal.signal(sig,interrupted)
    monitor_thread=None
    ok=False
    try:
        cv=get_assignment()
        monitor_thread=threading.Thread(target=monitor,args=(cv,),daemon=True)
        monitor_thread.start()
        trial(cv)
        ok=True
    except BaseException:
        DATA['errors'].append(traceback.format_exc()[-2000:])
    finally:
        signal.alarm(0)
        STOP.set()
        if monitor_thread is not None:
            monitor_thread.join(timeout=8)
        cleanup()
        try:
            if PROC:
                time.sleep(2)
                DATA['after']=snapshot(cv)
                check(DATA['after']['used']<=DATA['initial']['used']+256,'GPU memory not released')
            if ok:
                both=[s for s in SAMPLES if 'sidecar' in s and 'proposer' in s]
                check(both,'missing paired samples')
                DATA['peak_gpu_mib']=max(s['used_mib'] for s in SAMPLES)
                DATA['min_free_mib']=min(s['free_mib'] for s in SAMPLES)
                for k,rec in DATA['services'].items():
                    rec.update(peak_cpu_pct=max(s[k]['cpu_pct'] for s in SAMPLES if k in s),peak_rss_kb=max(s[k]['rss_kb'] for s in SAMPLES if k in s))
        except BaseException:
            DATA['errors'].append(traceback.format_exc()[-1800:])
        DATA['finished']=utc()
        DATA['status']='PASS' if ok and not DATA['errors'] else 'FAIL'
        save()
    return 0 if DATA['status']=='PASS' else 2

if __name__=='__main__':
    sys.exit(main())
