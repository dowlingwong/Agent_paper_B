set -u
# compute -75 add. 115: read-only, CPU-only observability check for per-pid attribution on Ada.
# No write anywhere, no device acquisition, no signal. Prints classes and flags only: no user names,
# no other users' uids, commands or cgroup paths.
export LC_ALL=C
echo "== host $(hostname) now $(date -u +%FT%TZ) $(date -u +%s)"
ME=$(id -u)
echo "== proc mount options"
awk '$2=="/proc"{print $4}' /proc/mounts
echo "== kernel.yama.ptrace_scope $(cat /proc/sys/kernel/yama/ptrace_scope 2>/dev/null || echo unreadable)"
echo "== own cgroup form"
sed -E 's/user-[0-9]+/user-<own>/; s/user@[0-9]+/user@<own>/' /proc/self/cgroup
echo "== compute modes (frozen cards 4-7)"
nvidia-smi --query-gpu=index,compute_mode --format=csv,noheader -i 4,5,6,7
echo "== per-pid CSV memory visibility (index, uid class, used_memory MiB)"
declare -A IDX
while IFS=', ' read -r i u; do IDX[$u]=$i; done < <(nvidia-smi --query-gpu=index,uuid --format=csv,noheader)
APPS=$(nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader,nounits)
echo "$APPS" | while IFS=', ' read -r u p m; do
  [ -z "${p:-}" ] && continue
  if [ -e "/proc/$p" ]; then
    vis=visible
    o=$(stat -c %u "/proc/$p" 2>/dev/null || echo "?")
    if [ "$o" = "$ME" ]; then cls=same_uid; elif [ "$o" = "?" ]; then cls=unknown; else cls=other_uid; fi
    if cat "/proc/$p/cgroup" >/dev/null 2>&1; then cg=readable; else cg=unreadable; fi
    if st=$(cat "/proc/$p/stat" 2>/dev/null); then s=readable; else s=unreadable; fi
    if grep -q '^Uid:' "/proc/$p/status" 2>/dev/null; then su=readable; else su=unreadable; fi
    if readlink "/proc/$p/exe" >/dev/null 2>&1; then ex=readable; else ex=unreadable; fi
    if ls "/proc/$p/fd" >/dev/null 2>&1; then fd=readable; else fd=unreadable; fi
    if [ "$cg" = readable ]; then
      if grep -q "user@$ME.service" "/proc/$p/cgroup" 2>/dev/null; then cgc=own_user_manager; else cgc=not_own_user_manager; fi
    else cgc=na; fi
  else
    vis=absent; cls=na; cg=na; s=na; su=na; ex=na; fd=na; cgc=na
  fi
  echo "card ${IDX[$u]:-?} mem_mib $m proc $vis uid_class $cls cgroup $cg cgroup_class $cgc stat $s status_uid $su exe $ex fd $fd"
done
echo "== -q -d PIDS per-pid fields present (counts only)"
nvidia-smi -q -d PIDS -i 4,5,6,7 | grep -cE '^\s+Used GPU Memory\s+:\s+[0-9]+ MiB' || true
nvidia-smi -q -d PIDS -i 4,5,6,7 | grep -cE '^\s+Process ID\s+:' || true
echo "== pmon one sample (card, uid class, sm%) on cards 4-7"
nvidia-smi pmon -c 1 -s u -i 4,5,6,7 2>&1 | awk -v me="$ME" '
  /^#/ {next}
  NF>=4 { p=$2; c="na";
    if (p ~ /^[0-9]+$/) { cmd="stat -c %u /proc/" p " 2>/dev/null"; o=""; cmd | getline o; close(cmd);
      c = (o=="" ? "absent" : (o==me ? "same_uid" : "other_uid")) }
    print "card " $1 " pid_class " c " sm " $4 }'
echo "== -q -d COMPUTE (cards 4-7)"
nvidia-smi -q -d COMPUTE -i 4,5,6,7 | grep -E '^GPU |Compute Mode'
echo "== own uid is root: $([ "$ME" = 0 ] && echo yes || echo no)"
echo "== nvidia-smi binary mode $(stat -c '%a %U' "$(command -v nvidia-smi)")"
echo "== NVML python bindings in b4f runtimes (read-only listing)"
for v in /data1/zli538/paperbc_ada_20261219/b4f/runtime/*/; do
  n=$(find "$v" -maxdepth 5 -path '*site-packages/pynvml*' -maxdepth 6 2>/dev/null | head -1)
  echo "runtime $(basename "$v") pynvml ${n:+present}${n:-absent}"
done
echo "== libnvidia-ml visible: $(ldconfig -p 2>/dev/null | grep -c 'libnvidia-ml.so.1')"
echo "== done $(date -u +%FT%TZ)"
