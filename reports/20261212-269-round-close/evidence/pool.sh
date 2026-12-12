set -u
echo "## utc"; date -u +%FT%TZ
echo "## totals"; condor_status -totals 2>&1 | head -10
echo "## gpu slots"; condor_status -af Name State Gpus Machine Cpus TotalDisk Memory 2>&1 | awk 'NF>=2' | grep -Ei 'g360|g440|l40|h200|a100|v100|titan' | head -40
echo "## dwong queue"; condor_q -submitter dwong 2>&1 | tail -5
echo "## all jobs"; condor_q 2>&1 | tail -3
