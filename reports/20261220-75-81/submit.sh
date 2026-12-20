#!/bin/bash
# compute -75 add. 81: start the R6.3 job in tmux (stable name = key). Refuses an existing session.
set -u
RUN=/data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r81-openml-fetch
KEY=pbc-20261220-75-r81-openml-fetch
if tmux has-session -t "=$KEY" 2>/dev/null; then echo "SESSION_EXISTS $KEY"; exit 9; fi
(cd "$RUN/in" && sha256sum -c inputs.sha256) || { echo INPUTS_BAD; exit 8; }
tmux new-session -d -s "$KEY" -c "$RUN" "bash $RUN/in/job.sh"
sleep 1
echo "SUBMITTED $KEY pane_pid $(tmux list-panes -t "=$KEY" -F '#{pane_pid}' 2>/dev/null)"
date -u
