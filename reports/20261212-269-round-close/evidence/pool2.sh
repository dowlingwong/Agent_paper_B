set -u
echo "## utc"; date -u +%FT%TZ
echo "## gpu inventory by machine/state"
condor_status -constraint 'Gpus > 0' -af Machine Gpus State 2>/dev/null | awk '{print $1, $2, $3}' | sort | uniq -c | sort -k2
echo "## nemo2 slots"
condor_status -constraint 'regexp("nemo", Machine)' -af Machine Gpus State Cpus Memory 2>/dev/null | sort | head -30
echo "## pool totals"; condor_status -totals 2>&1 | sed -n '1,12p'
echo "## dwong queue"; condor_q -submitter dwong 2>&1 | tail -3
