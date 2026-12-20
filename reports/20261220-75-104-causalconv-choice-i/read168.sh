set -u
# r168 read-only: P.4 causal_conv1d wheel provenance vs R1-TRACKP-IMAGE-V22-B (compute -75 add. 104 item 1).
# Reads only: nothing is written, moved or changed anywhere, in particular not under paperb_p4_20261127 (HOLD).
echo "== r168 read-only P.4 causal_conv1d provenance $(date -u +%FT%TZ) host $(hostname)"
P=/data1/zli538/paperb_p4_20261127
echo "== top level"; ls -la "$P" | head -40
echo "== causal_wheel"; ls -la --time-style=full-iso "$P/causal_wheel"; sha256sum "$P"/causal_wheel/* 2>&1 | head
echo "== candidate build logs and sources (maxdepth 3)"
find "$P" -maxdepth 3 \( -iname '*setup*.log' -o -iname '*build*.log' -o -iname '*causal*' -o -iname '*.tar.gz' \) -not -path '*/site-packages/*' 2>/dev/null | head -40
echo "== sdist hashes (pinned 3202758494eaa7b597ce1c282dfa188889506bfcb92cad3c407d26736bfcd32b)"
find "$P" -maxdepth 4 -name 'causal_conv1d-1.7.0.tar.gz' -not -path '*/site-packages/*' -exec sha256sum {} + 2>/dev/null | head
echo "== build-log lines (causal / flags / sha / cuda)"
for L in $(find "$P" -maxdepth 3 \( -iname '*setup*.log' -o -iname '*build*.log' -o -iname '*causal*.log' \) -not -path '*/site-packages/*' 2>/dev/null | head -8); do
  echo "-- $L $(sha256sum "$L" | cut -c1-64) $(wc -l < "$L") lines"
  grep -n -iE 'causal|ARCH_LIST|CXX11_ABI|gencode|FORCE_BUILD|sha256|nvcc|cuda-1|CUDA_HOME|torch==|torch-2|bdist_wheel|setup.py|cc_flag' "$L" | cut -c1-300 | head -60
done
echo "== build scripts mentioning causal (maxdepth 3)"
grep -rl -iE 'causal' "$P" --include='*.sh' --include='*.py' --include='*.txt' --include='*.json' --include='*.md' -s 2>/dev/null | grep -v site-packages | head -20
echo "== venvs"; find "$P" -maxdepth 4 -name pyvenv.cfg 2>/dev/null | head
for V in $(find "$P" -maxdepth 4 -name pyvenv.cfg 2>/dev/null | head -3); do
  D=$(dirname "$V"); echo "-- venv $D"; cat "$V"
  SP=$(ls -d "$D"/lib/python3*/site-packages 2>/dev/null | head -1)
  grep -E '^(__version__|cuda|git_version)' "$SP/torch/version.py" 2>/dev/null
  ls -la "$SP" | grep -iE 'causal' 2>/dev/null
  for S in "$SP"/causal_conv1d_cuda*.so; do
    [ -f "$S" ] || continue
    echo "   so $S"; sha256sum "$S"
    echo "   cxx11-mangled undefined symbols: $(nm -D --undefined-only "$S" 2>/dev/null | grep -c '__cxx11')"
    echo "   total undefined c10/torch symbols: $(nm -D --undefined-only "$S" 2>/dev/null | grep -cE 'c10|torch|at[0-9]')"
    ldd "$S" 2>&1 | head -20
    for C in cuobjdump /usr/local/cuda/bin/cuobjdump /usr/local/cuda-12.4/bin/cuobjdump; do
      if command -v "$C" >/dev/null 2>&1; then echo "   cuobjdump $C"; "$C" --list-elf "$S" 2>&1 | sed 's/.*\.\(sm_[0-9]*\)\..*/\1/' | sort | uniq -c; break; fi
    done
  done
  for R in "$SP"/causal_conv1d-1.7.0*.dist-info; do
    [ -d "$R" ] || continue
    echo "   dist-info $R"; ls "$R"; cat "$R/WHEEL" 2>/dev/null; cat "$R/direct_url.json" 2>/dev/null; echo
    grep -E 'causal_conv1d_cuda' "$R/RECORD" 2>/dev/null
  done
done
echo "== wheel members and RECORD"
for W in "$P"/causal_wheel/*.whl; do
  [ -f "$W" ] || continue
  echo "-- $W"; unzip -l "$W" 2>&1 | tail -n +1 | head -30
  unzip -p "$W" '*.dist-info/RECORD' 2>/dev/null | grep -E 'causal_conv1d_cuda'
  unzip -p "$W" '*.dist-info/WHEEL' 2>/dev/null
done
echo "== toolkits"; ls -d /usr/local/cuda* 2>/dev/null; command -v nvcc; nvcc --version 2>&1 | tail -3
for N in /usr/local/cuda-12.4/bin/nvcc /usr/local/cuda/bin/nvcc; do [ -x "$N" ] && { echo "-- $N"; "$N" --version | tail -2; }; done
gcc --version 2>&1 | head -1
echo "== done $(date -u +%FT%TZ)"
