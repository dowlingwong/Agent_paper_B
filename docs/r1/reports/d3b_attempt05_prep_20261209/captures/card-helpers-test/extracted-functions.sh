card_memory() {
  # Print "<total> <used>" in MiB for an Ada index, or return 1 on a bad read.
  local index=$1 total used
  total=$(nvidia-smi -i "$index" --query-gpu=memory.total --format=csv,noheader,nounits 2>/dev/null | tr -d ' ')
  used=$(nvidia-smi -i "$index" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ')
  [[ "$total" =~ ^[0-9]+$ ]] && [[ "$used" =~ ^[0-9]+$ ]] || return 1
  printf '%s %s\n' "$total" "$used"
}

card_pids() {
  local index=$1
  nvidia-smi -i "$index" --query-compute-apps=pid --format=csv,noheader 2>/dev/null | tr -d '[:space:]'
}

card_free() {
  # Completely empty: no compute PIDs and no more than 256 MiB used.
  local index=$1 mem used pids
  mem=$(card_memory "$index") || return 1
  used=${mem#* }
  pids=$(card_pids "$index")
  [ -z "$pids" ] && [ "$used" -le 256 ]
}

card_mode() {
  # Print the admission mode for an Ada index: "empty", "shared" or "wait".
  # "shared" is the R1-D3B-SHARED-ADMISSION case: a foreign process is present
  # but at least MIN_FREE_MIB (34 GiB) of card memory is free.
  local index=$1 mem total used free pids
  mem=$(card_memory "$index") || { echo wait; return 1; }
  total=${mem% *}; used=${mem#* }; free=$((total-used))
  pids=$(card_pids "$index")
  if [ -z "$pids" ] && [ "$used" -le 256 ]; then
    echo empty; return 0
  fi
  if [ "$free" -ge "$MIN_FREE_MIB" ]; then
    echo shared; return 0
  fi
  echo wait; return 1
}

card_co_tenants() {
  # Print "<count> <sum_mib>" for the foreign compute processes on the card.
  # Count and memory only; no user or process name is recorded.
  local index=$1 out count sum
  out=$(nvidia-smi -i "$index" --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>/dev/null) || true
  count=$(printf '%s\n' "$out" | grep -c '[0-9]' || true)
  sum=$(printf '%s\n' "$out" | awk -F, '{gsub(/ /,"",$2); if ($2 ~ /^[0-9]+$/) s+=$2} END{print s+0}')
  printf '%s %s\n' "${count:-0}" "${sum:-0}"
}
