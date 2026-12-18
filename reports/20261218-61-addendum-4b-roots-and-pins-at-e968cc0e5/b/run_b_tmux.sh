#!/bin/bash
cd /var/tmp/pbc-20261218-61-add4b-work-b
./run_add4b_b.sh > run_add4b_b.out 2> run_add4b_b.err
printf '%s\n' $? > run_add4b_b.rc
