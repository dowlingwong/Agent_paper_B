set -u
ROOT=/var/tmp/pbc-20261217-39-a4
echo "=== HOST ==="
hostname
echo "boot_id=$(cat /proc/sys/kernel/random/boot_id)"
echo "=== ANCHOR/TMUX ==="
tmux list-sessions 2>&1
echo "anchor_pane=$(tmux list-panes -t pbc-a4-anchor-3 -F '#{pane_pid} #{pane_current_command}' 2>&1)"
echo "=== STORAGE ==="
df -h /var/tmp | tail -1
df -B1 /var/tmp | tail -1
echo "=== CPUs 80-87 busy percent (1s) ==="
/usr/bin/python3 - <<'PY'
import time
def rd():
    d={}
    for l in open('/proc/stat'):
        if l.startswith('cpu') and l[3:5].strip().isdigit():
            p=l.split(); d[int(p[0][3:])]=list(map(int,p[1:]))
    return d
a=rd(); time.sleep(1.0); b=rd()
for c in range(80,88):
    x=a[c]; y=b[c]
    tot=sum(y)-sum(x); idle=(y[3]+y[4])-(x[3]+x[4])
    busy=100.0*(tot-idle)/tot if tot else 0.0
    print(f"cpu{c} busy={busy:.1f}%")
PY
echo "=== 25 DIGESTS (source root) ==="
cd "$ROOT" || exit 2
sha256sum -c /dev/stdin <<'EOF'
25e59778c679f289a614e32c4fa4ec66dfdca9b993cf9b8d7b4638e9ad2fbd38  a4_job.py
e1e1b2a40475bc339640c333d017870bc5d6ec54acc2db20d82ffa13144f9124  a4_start_check.py
ba59d6d2e472040e2de64be251f616af82cf01a183562cd4f0f56266b9a56198  lease_runner.py
4003b2dc1ae7d91f2f4ae42898142c441a96af2e43f351c391943e89d7478713  launch_wrapper.py
5d05bd1710243054a57a856f8a1f3f43a4dbb68320815d0849a39a0230f64ceb  pins-full.json
ef7447f46182d4a9b000417b44135141cfb1fc96d28e03e7d7336d18d30b781a  pins-first-pair.json
3e7ae9623ff8870f309a9e519c025bc190f6608a18f62c8d72a15a315d4a69f4  clientdeps.sha256
04dfef6b5b83340c131adf7e2f05bd3d2b1ce841628390e72a33592930fb3f62  scripts/make_publication_list.sh
0dfb634b6e5fb2cfc205c86375af881f24755dddf34fac0dcff2d4aa1fae2d69  scripts/resume_after_stop.sh
4dd54683d5659b5316fd623117f3ab8785d40f5a8ea8b6ad5667ca70dc100751  scripts/run_audit.sh
70f3041c909d62ad7846d4c695aa642828e46b4ceea4b821eff56db2429936c2  scripts/run_blinded_summary.sh
12f30e736b08211756f3a0e487ca8cad5f08fb3f426b69454dc944b60ecc78e3  scripts/start_continuation.sh
f72511a45dc055367ee95c91a65c8726d837782a7acdb516cc758547f3f55b51  scripts/start_first_pair.sh
f8f190c168fb2a30620bc8272e1b781b3f0ae7945a7947869259926b12a4bc41  scripts/start_services.sh
2c16cde71d29e7d61b97f33bca3eca9cefd37e28fc368bf8464cfd6902ce712c  scripts/stop_services.sh
ac36b7a4ed67fda2544a0185eae90e212c6734e447d73fad7bcbe06755236872  scripts/allocation_backstop.py
f8ae208679e50c0b20a92b2e58cfff4eb92ac4419447b1a7a1855488d94a932c  scripts/allocation_common.py
f235e87cf770163e2510f76e0d8c1e482c95f278d7f5156d2a063d3696d1d576  scripts/allocation_scope.py
c38fbc02e9335dd35f5c1e5d9356988a03d6d418a48fa102b6e524fd16dab6f1  scripts/durable_copy.py
f04ae85caf7398b29448134c213513c9e65e82d5a64e6e998d41fc45e83294b1  scripts/pair_hours_watchdog.py
499f677f097167d2e941c700576ca9bc545fd0d41ceeffd267e2d22a39ecfbfb  roster.json
cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d  x_model.json
73b81bbfa75baf4318c0db055dd332542e46371622a589530cf94b47b405a4e4  donor_counts_by_cell_and_fold.json
88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984  folds.json
4fee0fcf7cedf516e21928240a6fd07195e21b384162421c2e1eac6a52ce58f2  observed.json
EOF
echo "digest_check_rc=$?"
echo "=== FORECAST DIGESTS ==="
stat -c '%s %n' "$ROOT/forecast-digests.json"
sha256sum "$ROOT/forecast-digests.json"
echo "=== NO AUDIT DIR/STATE ==="
test ! -e "$ROOT/audit" && echo "audit_dir=ABSENT" || echo "audit_dir=PRESENT"
find "$ROOT" -maxdepth 1 -name 'audit*' -printf '%f\n'
echo "=== DURABLE COPY FILES HASHES ==="
sha256sum "$ROOT/durable-copy/records.sha256" "$ROOT/durable-copy/records.filelist" "$ROOT/durable-copy/shared.sha256" "$ROOT/durable-copy/shared.filelist" "$ROOT/durable-copy/FINAL.json"
echo "=== SRC ==="
git -C "$ROOT/src" rev-parse HEAD
echo "dirty=$(git -C "$ROOT/src" status --porcelain | wc -l)"
echo "=== ATTEMPTS ==="
find "$ROOT/batch-output/attempts" -mindepth 3 -maxdepth 3 -type d -name 'attempt-*' | wc -l
find "$ROOT/batch-output/attempts" -mindepth 3 -maxdepth 3 -type d -name 'attempt-*' -printf '%f\n' | sort | uniq -c
find "$ROOT/batch-output/attempts" -mindepth 3 -maxdepth 3 -type d -name 'attempt-*' | head -3
echo "campaign_dirs=$(find "$ROOT/batch-output/attempts" -mindepth 1 -maxdepth 1 -type d | wc -l)"
echo "=== SCOPES ==="
systemctl --user list-units --type=scope --no-legend 2>&1 | grep -i 'pbc' || echo "pbc_scopes=0"
echo "=== OUR PROCESSES (ps comm/args scan) ==="
ps -u dwong -o pid,ppid,etime,comm,args --sort=pid | grep -E 'a4_|launch_wrapper|allocation_|run_audit|pbc-2026|pair_hours|start_services|stop_services' | grep -v -E 'grep|ssh|bash -c|pbc_prestart' || echo "ours=0"
echo "=== LOCK ==="
if ( exec 9<"$ROOT/audit-root.lock"; flock -n 9 ); then echo "audit_root_lock=FREE"; else echo "audit_root_lock=HELD"; fi
echo "=== COPY ROOT on deepthought ==="
ssh -o BatchMode=yes -o ConnectTimeout=15 deepthought 'ROOT=/work/dwong/pbc-20261217-39-a4/campaign-copy; hostname; test ! -e "$ROOT/audit" && echo "copy_audit_dir=ABSENT" || echo "copy_audit_dir=PRESENT"; sha256sum "$ROOT/durable-copy/records.sha256" "$ROOT/durable-copy/FINAL.json" "$ROOT/forecast-digests.json"; test ! -e "$ROOT/audit_fits_state.json" && echo "copy_audit_state=ABSENT" || echo "copy_audit_state=PRESENT"; tmux list-sessions 2>&1 | head -5; ps -u dwong -o pid,etime,comm,args | grep -E "a4_|launch_wrapper|allocation_|run_audit|pbc-2026" | grep -v grep || echo "copy_ours=0"; systemctl --user list-units --type=scope --no-legend 2>&1 | grep -i pbc || echo "copy_pbc_scopes=0"' 2>&1 | grep -v 'WARNING\|store now\|post-quantum\|insecure\|openssh\|std\^noarg'
