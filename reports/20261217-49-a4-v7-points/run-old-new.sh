W=/tmp/pbc-20261217-49; cd $W; for d in new old; do tar xf ../pbc-49b.tar -C $d; done
export AR_HARNESS_ROOT=/ceph/dwong/pbc-20261216-16-a4/harness PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 TMPDIR=$W/t
for d in old new; do echo "== $d"; cd $W/$d; sha256sum r1/c3/a4_audit_runner.py; timeout 200 taskset -c 24-31 /ceph/dwong/r1_prepare_20261025/venv/bin/python -B -m pytest -q -s --tb=line -p no:cacheprovider --basetemp=$W/b r1/tests/test_a4_v8_points.py -k "hidden or left_out or foreign or monitor" 2>&1 | grep 'independent\|^FAILED\|passed\|failed'; done
pgrep -u dwong -f /tmp/pbc-20261217-49/b | wc -l
