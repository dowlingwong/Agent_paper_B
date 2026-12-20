#!/bin/bash
# add. 124 item 3: byte identity of the proof code manifest and the launch-path files, 1b code vs the final guarded tip.
set -euo pipefail
R=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add116
A=1efe727b82b3366eb6df3a1fd2e83624a8431195
B=32654d7d25cc2cf41ac1e4e5956bbc97ec08caab
OUT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add124/report
echo "# blob ids: 1b code $A vs final guarded tip $B" > "$OUT/manifest_blobs.txt"
printf '%-52s %-12s %-12s %s\n' path 1b final same >> "$OUT/manifest_blobs.txt"
for p in r1/c3/b4f_containment.py r1/c3/b4f_lane.py r1/c3/b4f_lane_launch.py r1/c3/b4f_busy.py r1/c3/b4f_busy_probe.sh \
         r1/c3/b4f_lane_services.py r1/c3/b4f_reservation.py r1/c3/b4f_occupancy.py tools/b4f_job_wrapper.py \
         tools/b4f_lane_settle.py tools/b4f_lane_services_stop.py tools/b4f_containment_watchdog.py \
         tools/b4f_injob_sentinel.py tools/b4f_proof_launch.py tools/b4f_proof_hold/b4f_proof_hold/__init__.py \
         tools/b4f_proof_hold/b4f_proof_hold/__main__.py r1/c3/b4f_guards.py r1/c3/b4f_runner.py; do
  a=$(git -C "$R" rev-parse --verify -q "$A:$p" || echo absent)
  b=$(git -C "$R" rev-parse --verify -q "$B:$p" || echo absent)
  s=no; [ "$a" = "$b" ] && s=yes
  printf '%-52s %-12s %-12s %s\n' "$p" "${a:0:12}" "${b:0:12}" "$s" >> "$OUT/manifest_blobs.txt"
done
git -C "$R" diff --stat "$A" "$B" >> "$OUT/manifest_blobs.txt"
git -C "$R" diff "$A" "$B" -- r1/c3/b4f_lane_launch.py tools/b4f_job_wrapper.py tools/b4f_proof_launch.py > "$OUT/launch_path_1b_to_final.diff"
git -C "$R" grep -lE 'b4f_occupancy' "$B" -- r1/c3 tools > "$OUT/occupancy_importers.txt" || true
cat "$OUT/manifest_blobs.txt"; echo; cat "$OUT/occupancy_importers.txt"
