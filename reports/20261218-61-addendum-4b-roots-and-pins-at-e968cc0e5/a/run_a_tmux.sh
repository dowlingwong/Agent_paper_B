#!/bin/bash
cd /var/tmp/pbc-20261218-61-add4b-work-a
./run_add4b_a.sh > run_add4b_a.out 2> run_add4b_a.err
printf '%s\n' $? > run_add4b_a.rc
