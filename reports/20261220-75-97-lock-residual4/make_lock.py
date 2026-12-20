"""Hash-locked requirements from the committed freeze pip_freeze_trackp-gpu.txt (sha256 50238e5a...), add. 97 item 1.

Exact versions only. Hashes from the official indexes: PyPI JSON API; torch, nvidia-* and triton from the
PyTorch cu124 index. Only wheels installable on Ada (CPython 3.12, linux x86_64, glibc <= 2.35) are kept.
A package without such a wheel (VCS installs, sdist-only) is listed as a STOP; nothing is substituted.
"""
import hashlib, html.parser, json, re, subprocess, sys, urllib.request
from pathlib import Path

REPO = "/Users/wongdowling/Documents/agent_paper_B-workers/compute"
FREEZE = "r1/scripts/htcondor/apptainer/pip_freeze_trackp-gpu.txt"
EXPECT = "50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08"
OUT = Path(sys.argv[1])
CU124 = "https://download.pytorch.org/whl/cu124"
import platform as _pf
_lv = _pf.libc_ver()
GLIBC_MAX = tuple(int(x) for x in _lv[1].split(".")[:2]) if _lv[0] == "glibc" else (2, 35)


def norm(n): return re.sub(r"[-_.]+", "-", n).lower()


def compatible(fn: str) -> bool:
    if not fn.endswith(".whl"):
        return False
    parts = fn[:-4].split("-")
    py, abi, plat = parts[-3], parts[-2], parts[-1]
    pys = py.split(".")
    # pip's tags for CPython 3.12 include py312, py3 and py3N for N < 12 (r160 fix: py312 was rejected)
    py_ok = any(p == "cp312" or (re.fullmatch(r"py3(\d{0,2})", p) and (p == "py3" or int(p[3:]) <= 12))
                for p in pys) or \
        (abi == "abi3" and any(re.fullmatch(r"cp3(\d+)", p) and int(p[3:]) <= 12 for p in pys))
    abi_ok = abi in ("none", "abi3", "cp312")
    plat_ok = False
    for p in plat.split("."):
        if p == "any" or p == "linux_x86_64":
            plat_ok = True
        m = re.fullmatch(r"manylinux_(\d+)_(\d+)_x86_64", p)
        if m and (int(m.group(1)), int(m.group(2))) <= GLIBC_MAX:
            plat_ok = True
        if p in ("manylinux1_x86_64", "manylinux2010_x86_64", "manylinux2014_x86_64"):
            plat_ok = True
    return py_ok and abi_ok and plat_ok


class Links(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href", "")
            self.links.append(href)


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "pip-lock-check"}), timeout=60).read()


def from_cu124(name, ver):
    try:
        page = get(f"{CU124}/{norm(name)}/").decode()
    except Exception as exc:  # noqa: BLE001
        return None, f"cu124 index: {exc}"
    p = Links(); p.feed(page)
    out = []
    for href in p.links:
        fn = urllib.request.unquote(href.split("#")[0].rsplit("/", 1)[-1])
        m = re.search(r"#sha256=([0-9a-f]{64})", href)
        if not m or not fn.endswith(".whl"):
            continue
        fver = fn.split("-")[1]
        if fver == ver and compatible(fn):
            out.append((fn, m.group(1)))
    return out, "cu124"


def from_pypi(name, ver):
    try:
        d = json.loads(get(f"https://pypi.org/pypi/{norm(name)}/{ver}/json"))
    except Exception as exc:  # noqa: BLE001
        return None, f"pypi: {exc}"
    return [(u["filename"], u["digests"]["sha256"]) for u in d["urls"] if compatible(u["filename"])], "pypi"


if len(sys.argv) > 2:  # on Ada: the shipped copy of the committed freeze
    data = Path(sys.argv[2]).read_bytes()
else:
    data = subprocess.run(["git", "-C", REPO, "show", f"origin/main:{FREEZE}"], capture_output=True, check=True).stdout
assert hashlib.sha256(data).hexdigest() == EXPECT, "freeze digest mismatch"
lines, record, stops = [], [], []
for raw in data.decode().splitlines():
    s = raw.strip()
    if not s or s.startswith("#"):
        continue
    if " @ " in s or s.startswith("-e"):
        stops.append({"line": s, "reason": "VCS/direct reference: no index wheel, cannot be hash-locked from an index"})
        continue
    name, ver = s.split("==", 1)
    if norm(name) == "torch" or norm(name).startswith("nvidia-") or norm(name) == "triton":
        files, src = from_cu124(name, ver)
        if not files:
            files2, src2 = from_pypi(name, ver.split("+")[0] if "+" not in ver else ver)
            if files2:
                files, src = files2, src2 + " (not on cu124 index)"
    else:
        files, src = from_pypi(name, ver)
    if not files:
        stops.append({"line": s, "reason": f"no installable wheel for cp312 linux x86_64 ({src})"})
        continue
    lines.append(f"{name}=={ver} \\\n" + " \\\n".join(f"    --hash=sha256:{h}" for _, h in sorted(files, key=lambda x: x[0])))
    record.append({"name": name, "version": ver, "source": src, "files": [{"filename": f, "sha256": h} for f, h in sorted(files)]})

hdr = ("# Hash-locked from r1/scripts/htcondor/apptainer/pip_freeze_trackp-gpu.txt (sha256 " + EXPECT + ")\n"
       "# = in-image VERSIONS trackp_gpu_freeze_sha256 (job 760181, image @sha256:49dd9900...).\n"
       "# Install: pip install --require-hashes --no-deps -r THIS --index-url https://pypi.org/simple "
       "--extra-index-url " + CU124 + "\n"
       "# Excluded (STOP, see stops.json): " + ", ".join(x["line"].split(" ")[0].split("==")[0] for x in stops) + "\n")
lock = (hdr + "\n".join(lines) + "\n").encode()
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "requirements-trackp-gpu-50238e5a.lock").write_bytes(lock)
(OUT / "lock_sources.json").write_text(json.dumps(record, indent=1))
(OUT / "stops.json").write_text(json.dumps(stops, indent=1))
print("glibc_max", GLIBC_MAX, "locked", len(record), "stops", len(stops), "lock_sha256", hashlib.sha256(lock).hexdigest())
for x in stops:
    print("STOP", x["line"], "|", x["reason"])
for r in record:
    if "pypi" not in r["source"] and r["source"] != "cu124":
        print("NOTE", r["name"], r["source"])
