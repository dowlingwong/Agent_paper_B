#!/bin/bash
# compute/20261219-75 add. 137 condition 1: prove the corrected cpu.sh probe (fbe5d835) on its own path with
# AR_HARNESS_ROOT absent from the outer environment (env -i: no outer variable at all), in a fresh job dir staged
# like cpu.sh stages it: code = git archive of r1/ tools/ at 01e23e4cc, harness = depth-1 .git at 9bb41680 reset.
# Negative control: the attempt-1 probe (cpu.sh 6736af8a) in an identical fresh dir must refuse.
# Local substitution (disclosed): the Ada candidate path B/runtime/venv-9bb4168/bin/python is, on the Mac, a
# symlink to the Mac venv interpreter; the second Ada candidate is absent. CPU only, no network, no Ada contact.
# usage: probe_proof.sh new|old
set -eu
W=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add137
SRC=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add116
HS=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add129/harness-shallow
FIX=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r178-read/fix/cpu.sh
OLD=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add129/ada/cpu.sh
VPY=/Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python
case "$1" in
  new) S=$FIX; WANT=fbe5d835d6345a104ca7bf9f06c9906034cf54325c1b61c15f4a634c3ff84998 ;;
  old) S=$OLD; WANT=6736af8a75e2e84d7f9b491fc37c8361c2f92f775e13c66202831b27d50f1089 ;;
  *) echo usage; exit 2 ;;
esac
test "$(shasum -a 256 "$S" | cut -d' ' -f1)" = "$WANT"
# the whole venv dir is linked (linking bin/python alone hides pyvenv.cfg: run 1 of this script, kept as
# probe-job-new, refused for that reason, not because of the probe)
FB=$W/fakeb2
mkdir -p "$FB/runtime"
ln -sfn "$(dirname "$(dirname "$VPY")")" "$FB/runtime/venv-9bb4168"
J=$W/probe-job-$1-2
test ! -e "$J"
mkdir "$J" "$J/code" "$J/harness"
git -C "$SRC" cat-file -e 01e23e4ccfa5002f765b8bd9b762d991933b9725^{commit}
git -C "$SRC" archive --format=tar 01e23e4ccfa5002f765b8bd9b762d991933b9725 r1 tools | tar xf - -C "$J/code"
test "$(git -C "$HS" rev-parse HEAD)" = 9bb416805175149eb87b71f28d77530572aa4bce
tar cf - -C "$HS" .git | tar xf - -C "$J/harness"
git -C "$J/harness" reset -q --hard
git -C "$J/harness" rev-parse HEAD > "$J/harness_head.txt"
# the probe script: cpu.sh lines 9-13 (J, key, exports, out/) and 40-51 (the interpreter probe), verbatim,
# with only line 8 (B=) replaced by the local root
{ echo "set -u"; echo "B=$FB"; sed -n '9,13p;40,51p' "$S"; echo 'echo "probe_exit 0"'; } > "$J/probe.sh"
cd "$J"
set +e
/usr/bin/env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin /bin/bash -c 'echo "outer AR_HARNESS_ROOT=${AR_HARNESS_ROOT-<unset>} PYTHONPATH=${PYTHONPATH-<unset>}"; env | sort | sed "s/=.*//" | tr "\n" " "; echo' > outer_env.txt 2>&1
/usr/bin/env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin /bin/bash probe.sh > probe.stdout 2>&1
echo "rc $?" >> probe.stdout
set -e
echo "== $1 ($WANT)"; cat outer_env.txt; cat probe.stdout
echo "== out/runtime.txt"; cat out/runtime.txt
echo "== out/runtime_probe.txt (head)"; head -c 1500 out/runtime_probe.txt
