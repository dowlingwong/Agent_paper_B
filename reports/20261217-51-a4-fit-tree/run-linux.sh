W=/tmp/pbc-20261217-51; cd $W || exit 1
for d in new old; do tar xf ../pbc-51.tar -C $d; mv $d/test_a4_v50_attack.py $d/r1/tests/; done
git -C old checkout -q -- r1/c3/a4_audit_runner.py
export AR_HARNESS_ROOT=/ceph/dwong/pbc-20261216-16-a4/harness PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 TMPDIR=$W/t
t() { echo "== $1 $2"; cd $W/$1; timeout 900 taskset -c 24-31 /ceph/dwong/r1_prepare_20261025/venv/bin/python -B -m pytest -q -s --tb=short -p no:cacheprovider --basetemp=$W/b $2 2>&1 | grep -v 'httpx\|warnings$' | grep 'independent\|errors\|^FAILED\|^E  \|passed\|failed' | cut -c1-260; }
t new r1/tests/test_a4_v8_tree.py; t new r1/tests/test_a4_v8_points.py; t new r1/tests/test_a4_v50_attack.py
t old r1/tests/test_a4_v8_tree.py
t new "r1/tests/test_a4_v7_points.py r1/tests/test_a4_v40_independent.py r1/tests/test_a4_v6_code.py r1/tests/test_a4_pilot_batch.py"; echo ALLDONE
