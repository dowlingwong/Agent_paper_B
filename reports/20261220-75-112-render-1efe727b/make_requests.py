"""Build proof requests 1b-6b (compute/20261219-75 add. 112) from the r175 render evidence in evidence/.
Writes pub/<report dirs>; prints a summary. Nothing is submitted."""
import hashlib, json, shutil
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r175")
EV = W / "evidence"
PUB = W / "pub"
B = "/data1/zli538/paperbc_ada_20261219/b4f"
JOB = "pbc-20261220-75-r175-render-1efe727b"
TIP = "1efe727b82b3366eb6df3a1fd2e83624a8431195"
ARC = "4f163556f3cd6c9b06893f34f3d67a9c786253eadc582ee68a7db418c1001603"
MAN = "091512c4e9ca0deb52d70b48140d3b3aac353e90e351afb45e8e0ae723e26dfb"
S2A = "53354e84b613821a57a361841adcff4e5d0aaa7845e66d9eb5fa3bf7e2cdc0da"
CAP_S = 230446
SPENT = 3024
INCR = 63228
ROWS = [  # n, span, R, T, alone
    (1, "control_120", 120, 95, "in_job"), (2, "control_120", 120, 95, "external"),
    (3, "short_364", 364, 339, "in_job"), (4, "short_364", 364, 339, "external"),
    (5, "short_526", 526, 501, "in_job"), (6, "short_526", 526, 501, "external")]
OLD = {1: "30a30255", 2: "d2f2b471", 3: "b6571748", 4: "d5811956", 5: "6a80df7b", 6: "9bb49797"}


def sha(b): return hashlib.sha256(b).hexdigest()


assert (EV / "status").read_text().strip() == "status pass"
tpl = dict(line.split(" ", 1) for line in (EV / "out/templates.txt").read_text().splitlines())
digest = {}
for tag, js in tpl.items():
    d = json.loads(js)["template_sha256"]
    doc = json.loads((EV / "out" / f"{tag}.json").read_text())
    t = doc["template"]
    assert t["code_root"] == f"{B}/proof-code/{ARC[:16]}", t["code_root"]
    assert t["launch_config"]["lane_id"] == tag and t["launch_config"]["unit_id"] == tag
    digest[tag] = (d, doc)
assert len(digest) == 6

if PUB.exists():
    shutil.rmtree(PUB)
r = PUB / "20261220-75-112-render-1efe727b"
r.mkdir(parents=True)
for f in ["status", "started", "finished", "code_store.txt", "code_links.txt", "code_writable.txt", "imports.json",
          "torch_cpu.txt", "roots_before.txt", "roots_after.txt", "run.log", "manifest", "render.sh",
          "check_imports.py", "code.json", "code.manifest"]:
    shutil.copy(EV / f, r / f)
for f in ["templates.txt", "SHA256SUMS"] + [f"{t}.json" for t in digest]:
    shutil.copy(EV / "out" / f, r / f"out__{f}")
shutil.copy(W / "make_launch175.py", r / "make_launch175.py")
shutil.copy(W / "make_requests.py", r / "make_requests.py")

summary = []
debited = 0
for n, span, R, T, alone in ROWS:
    tag = f"proof-{n:02d}b-t{T}-{alone.replace('_', '')}"
    d, doc = digest[tag]
    plan = doc["template"]["plan"]
    assert plan["span"] == span and plan["R"] == R and plan["T"] == T, plan
    assert plan["disabled_path"] == ("external" if alone == "in_job" else "in_job")
    debited += R
    left = INCR - debited
    charged = SPENT + debited
    bal = CAP_S - charged
    key = f"pbc-20261220-75-proof{n:02d}b-{d[:8]}"
    runner = f"""set -eu
umask 077
# §4F GPU containment proof {n}b (compute/20261219-75 add. 112). Runs only after the Coordinator receipt
# reports/20261220-proof-receipts/proof-{n}b.txt. The tmux session key is the job directory name.
B={B}
CODE=$B/proof-code/{ARC[:16]}
PYW=$B/runtime/venv-9bb4168/bin/python
T=$B/{JOB}/out/{tag}.json
X={d}
base=$PWD
key=$(basename "$base")
mkdir "$base/tmp"
(cd "$CODE" && sha256sum --quiet -c code.manifest)
echo "$X" > template_sha256.txt
date -u +%FT%TZ > started
uid=$(id -u)
env -i HOME="$base" PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 TZ=UTC TMPDIR="$base/tmp" \\
  PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 XDG_RUNTIME_DIR="/run/user/$uid" \\
  DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$uid/bus" \\
  /usr/bin/systemd-run --user --scope -p Delegate=yes --quiet --unit="$key" \\
  "$PYW" -B "$CODE/tools/b4f_proof_launch.py" run --template "$T" --template-sha256 "$X"
"""
    first = ("the hold service's **CUDA initialisation on driver 545** (the first real GPU step of the proof series); "
             "failure → no readiness → the lane start fails, the lease is removed → **STOP and report**") if n == 1 else \
        "the hold service's CUDA initialisation; failure → no readiness → lane start fails, lease removed → **STOP and report**"
    order = ("**1b and 2b first** (add. 112); this request is submitted only after its receipt"
             if n <= 2 else
             "**held until 1b and 2b pass and the Coordinator has read their evidence** (add. 112), then its receipt")
    md = f"""# proof request {n}b · compute/20261219-75 add. 112 · §4F GPU containment proof {n} of 8 (re-attempt series b)

**Nothing is submitted before `coord/coordinator:reports/20261220-proof-receipts/proof-{n}b.txt` exists and names this request.**
Order: {order}. Proofs run serially; never two at once.

| Field | Value |
|---|---|
| Proof | **{n} of 8** (series b; supersedes request {n}, whose receipt{' was revoked' if n <= 2 else ' was never issued'}; template {OLD[n]}… at be3470c1a is void) |
| Tag | **`{tag}`** (lane id = unit id; reserved prefix `proof-`; proof root `b4f/proofs/{tag}/` does not exist yet) |
| Span | `{span}`: **T = {T} s, R = {R} s**, F = t0 + {T + 4} s, hard end t0 + {R} s |
| Path left enabled | **{alone} ({'path 1' if alone == 'in_job' else 'path 2'}) alone**; {plan['disabled_path']} disabled in the sealed plan |
| Plan | sealed by `b4f_proof_launch.py run` at t0; the receipt binds the **template**, which `run` re-verifies before sealing. **Template sha256 `{d}`** (`{tag}.json`, rendered on Ada by job `{JOB}`, evidence in `reports/20261220-75-112-render-1efe727b/`). The sealed plan digest is reported with the submission. |
| Code tip | **`{TIP}`** (Local ACCEPT -80 add. 38–40, `coord/local` ad9a3b2b2: launcher A–F, start-identity fix, lane run root in `production_binder`) |
| Bundle | `code.tgz` sha256 **`{ARC}`** (manifest `{MAN[:16]}…`, 79 files), stored read-only once at `b4f/proof-code/{ARC[:16]}/` (node-local `/data1`, owner canon f9c235462); the runner re-verifies the manifest before start |
| Runtimes | wrapper/containment `runtime/venv-9bb4168` (3.11.12, lock-exact); hold service `runtime/trackp-gpu-50238e5a` (S2a `{S2A[:16]}…`, re-hashed at render and again before the service spawns) |
| Placement | `ada_lane`; binder **frozen order 5 → 6 → 7 → 4**, pinned busy probe, under the lane lock; first completely idle card only; a busy set is a **hold** (no lease, no card), never a shared card |
| Lane root | created by `production_binder` (exclusive `mkdir` 0700 under the lanes-parent lock) only in the `first_k` case (add. 109) |
| First step | {first} |
| Ledger after this debit (cumulative, series b) | proof increment {INCR:,} → **{left:,} GPU-s** remaining; charged {SPENT:,} + {debited:,} = **{charged:,} GPU-s**; balance vs 64.012778 GPU-h = **{bal:,} GPU-s ({bal / 3600:.6f} GPU-h)**; no retry room (a failure or overrun is a STOP → Coordinator → owner) |
| Remote job | tmux `{key}`, runner `proof{n:02d}b.sh` (this directory, sha256 in SHA256SUMS): `env -i` allowlist → `systemd-run --user --scope -p Delegate=yes --unit=<key>` → `b4f_proof_launch.py run`; intent before, submitted after (key = stable name) |
| Spacing | ≥ 5 min since the last Ada contact (guard), one loop; card probes ≤ 1 per 30 min until a card among 4–7 is idle (add. 111/112) |

**Evidence the run writes** (`b4f/proofs/{tag}/receipt.json`, `run/`, `job/proof_job.json`, `hold.json`): bound code manifest,
sealed configuration, placement and identities (lane journal, billed UUID = hold UUID = CUDA_VISIBLE_DEVICES = post-probe UUID =
bound UUID), sealed deadline; specific production-refusal reason; hold tree alive and card busy before F (one pinned probe row);
observed inertness of the disabled path; TERM at F; tree gone by F + 5; drain by F + 15; release confirmed by F + 18; settlement
within R by the enabled path; cgroup killed and empty; nothing alive after; card idle after; lease released; billed card-seconds
from the C8 marker / lease creation to release. Short proof: no wait entry; the result is committed after the read.

wait: none (nothing running for this proof; awaiting the receipt)
"""
    dd = PUB / f"20261220-75-proof-request-{n}b"
    dd.mkdir()
    (dd / f"PROOF_REQUEST_{n}b.md").write_text(md)
    (dd / f"proof{n:02d}b.sh").write_text(runner)
    (dd / "SHA256SUMS").write_text("".join(f"{sha((dd / f).read_bytes())}  {f}\n"
                                           for f in sorted(p.name for p in dd.iterdir())))
    summary.append({"n": f"{n}b", "tag": tag, "template_sha256": d, "R": R, "key": key,
                    "increment_left": left, "charged": charged, "balance_s": bal})
(r / "SHA256SUMS").write_text("".join(f"{sha((r / f).read_bytes())}  {f}\n" for f in sorted(p.name for p in r.iterdir())))
(W / "requests_summary.json").write_text(json.dumps(summary, indent=1))
print(json.dumps(summary, indent=1))
