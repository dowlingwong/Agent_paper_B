set -u
umask 077
echo "== r164 diag (read-only, inline, CPU, offline) $(date -u +%FT%TZ)"
B=/data1/zli538/paperbc_ada_20261219/b4f
R=$B/runtime
V=$R/trackp-gpu-50238e5a
SP=$V/lib/python3.12/site-packages
PY311=$R/cpu311/bin/python
SVC=$B/pbc-20261220-75-r163-kev-50238e5a/svc
D=$B/pbc-20261220-75-r164-diag
test ! -e "$D" || { echo "diag dir exists; refusing"; exit 3; }
test -x "$V/bin/python" || { echo "runtime missing"; exit 3; }
mkdir -m 700 "$D" "$D/tmp" "$D/hf"
cd "$D"
digest() { "$PY311" -I -B -c 'import sys,json; sys.path.insert(0, sys.argv[1]); from r1.c3 import b4f_lane_services as LS; print(json.dumps({"path": sys.argv[2], "b4f_tree_sha256_v1": LS.tree_sha256(sys.argv[2])}))' "$SVC" "$SP"; }
echo "== s2a_before"; digest 2>&1
cat > diag.py <<'PYEOF'
"""compute -75 add. 100 item 1 (read-only): surface the hidden `from transformers import AutoModel` error.
Runs in the built runtime trackp-gpu-50238e5a, offline (HF_HUB_OFFLINE=1, TRANSFORMERS_OFFLINE=1, no network
namespace when available), python -B, nothing installed or written into the runtime.
Also records (static + find_spec only) which causal_conv1d / hub-kernel paths exist."""
import importlib
import importlib.util
import os
import sys
import traceback


def sec(t):
    print(f"\n===== {t}", flush=True)


def chain(e):
    n = 0
    while e is not None and n < 8:
        print(f"--- exception[{n}] {type(e).__module__}.{type(e).__name__}: {e}")
        traceback.print_exception(type(e), e, e.__traceback__, chain=False, file=sys.stdout)
        e = e.__cause__ or e.__context__
        n += 1


sec("env")
for k in sorted(os.environ):
    if k.startswith(("HF_", "TRANSFORMERS", "USE_", "PYTHON", "CUDA", "LD_", "KERNELS")):
        print(k, "=", os.environ[k])
print("python", sys.version)
print("executable", sys.executable)

sec("versions")
for name in ("torch", "transformers", "numpy", "sklearn", "scipy", "tokenizers", "safetensors", "huggingface_hub",
             "accelerate", "peft", "kev"):
    try:
        m = importlib.import_module(name)
        print(name, getattr(m, "__version__", "?"), getattr(m, "__file__", "?"))
    except BaseException as e:  # noqa: BLE001
        print(name, "IMPORT FAILED:", type(e).__name__, e)

sec("find_spec of optional kernels / deps")
for name in ("causal_conv1d", "causal_conv1d_cuda", "kernels", "fla", "flash_linear_attention", "mamba_ssm",
             "deepspeed", "flash_attn", "triton", "laya", "startlux_decide"):
    try:
        s = importlib.util.find_spec(name)
        print(name, "->", None if s is None else s.origin)
    except BaseException as e:  # noqa: BLE001
        print(name, "find_spec raised", type(e).__name__, e)

for mod in ("transformers.masking_utils", "transformers.generation.utils", "transformers.modeling_utils",
            "transformers.models.auto.modeling_auto"):
    sec(f"import {mod}")
    try:
        importlib.import_module(mod)
        print("OK")
    except BaseException as e:  # noqa: BLE001
        chain(e)

sec("from transformers import AutoModel, AutoModelForCausalLM, AutoTokenizer, DynamicCache")
try:
    from transformers import AutoModel, AutoModelForCausalLM, AutoTokenizer, DynamicCache  # noqa: F401
    print("OK")
except BaseException as e:  # noqa: BLE001
    chain(e)

sec("hub kernel integration (static source read)")
try:
    import transformers
    base = os.path.dirname(transformers.__file__)
    for rel in ("integrations/hub_kernels.py",):
        p = os.path.join(base, rel)
        print("file", p, "exists", os.path.exists(p))
        if os.path.exists(p):
            for i, line in enumerate(open(p, encoding="utf-8"), 1):
                if any(t in line for t in ("environ", "USE_HUB_KERNELS", "_kernels_available", "def use_kernel_func_from_hub",
                                           "def is_kernel", "causal_conv1d", "fallback", "import kernels", "from kernels")):
                    print(f"{rel}:{i}: {line.rstrip()}")
    q = os.path.join(base, "models/qwen3_5/modeling_qwen3_5.py")
    print("file", q, "exists", os.path.exists(q))
    if os.path.exists(q):
        for i, line in enumerate(open(q, encoding="utf-8"), 1):
            if any(t in line for t in ("causal_conv1d", "hub", "fla", "is_fast_path", "fallback", "torch_causal_conv1d")):
                print(f"qwen3_5:{i}: {line.rstrip()}")
except BaseException as e:  # noqa: BLE001
    chain(e)
print("\n===== end", flush=True)
PYEOF
sha256sum diag.py
netns=none
if unshare -rn true 2>/dev/null; then netns="unshare -rn"; fi
echo "== netns $netns"
env -i PATH=/usr/bin:/bin HOME="$D" TMPDIR="$D/tmp" CUDA_VISIBLE_DEVICES= PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 \
    OMP_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HOME="$D/hf" TRANSFORMERS_VERBOSITY=debug \
    timeout 300 $netns "$V/bin/python" -B "$D/diag.py" 2>&1
echo "== diag rc $?"
echo "== s2a_after"; digest 2>&1
echo "== pyc under site-packages newer than diag.py"; find "$SP" -newer "$D/diag.py" -name '*.pyc' 2>/dev/null | head -5
echo "== done $(date -u +%FT%TZ)"
