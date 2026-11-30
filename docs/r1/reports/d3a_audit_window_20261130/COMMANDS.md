# Commands — compute/20261130-13

All commands are read-only except the G.5 continuation, which is an operation under the signed note
`c3_t1_labels_20261128` and the reviewed `t1_tasl_node.sh` wrapper.

## Snapshot (2026-11-30T11:04:45Z)

```sh
ssh deepthought 'date -u; hostname; uptime; nproc; free -g; who; \
  ps -eo user,pid,pcpu,pmem,etime,comm --sort=-pcpu | head -22; \
  pgrep -u dwong -af "d3|paperc|audit_g|r1.c3"; \
  nvidia-smi --query-gpu=index,uuid,memory.used,memory.total,utilization.gpu --format=csv,noheader; \
  df -h /work /ceph; condor_q -submitter dwong'

ssh ada_server 'date -u; hostname; uptime; tmux ls; \
  nvidia-smi --query-gpu=index,uuid,memory.used,memory.total,utilization.gpu --format=csv,noheader; \
  pgrep -u zli538 -af "d3a|llama-server|campaign_chunk"; \
  cd /data1/zli538/paperb_d3a_20261129; \
  sha256sum work/d3a_prod_launch_20261129/record/chunks.tsv \
            work/d3a_prod_launch_20261129/record/manifest.json \
            work/d3a_prod_launch_20261129/driver_launch_a02_20261129/driver.log; \
  ls runs/*/summary.json | wc -l; tail -6 work/d3a_prod_launch_20261129/driver_launch_a02_20261129/driver.log'

ssh tasl2 'date -u; hostname; uptime; tmux ls; \
  nvidia-smi --query-gpu=uuid,memory.used,memory.total,utilization.gpu --format=csv,noheader; \
  pgrep -u dowling -af "g5_tasl|audit_g5|llama-server"'

ssh tasl7 'date -u; hostname; uptime; \
  nvidia-smi --query-gpu=uuid,memory.used,memory.total,utilization.gpu --format=csv,noheader; \
  pgrep -u dowling -af "llama-server|g5_tasl.py serve"'

ssh deepthought2 'date -u; hostname; uptime; nproc; free -g; \
  pgrep -u dwong -af "paperc|v22|apptainer|d3b"; \
  nvidia-smi --query-gpu=uuid,memory.used,memory.total,utilization.gpu --format=csv,noheader'

ssh deepthought '/ceph/dwong/r1_prepare_20261025/venv/bin/python3 --version; \
  /ceph/dwong/r1_prepare_20261025/venv/bin/python3 -c \
    "import sklearn,numpy,pandas,scipy;print(sklearn.__version__,numpy.__version__,pandas.__version__,scipy.__version__)"; \
  git -C /work/dwong/d3-audit-harness-20261128 rev-parse HEAD'
```

## D.3a failure/kept counts

Reused the reviewed `compute/20261130-09` script verbatim (sha256 `426d7fc0…`):

```sh
scp /tmp/d3a_analysis_13.py ada_server:/tmp/d3a_analysis_13.py
ssh ada_server 'cd /data1/zli538/paperb_d3a_20261129 && python3 /tmp/d3a_analysis_13.py \
  --runs-root runs \
  --chunks-tsv work/d3a_prod_launch_20261129/record/chunks.tsv \
  --driver-log work/d3a_prod_launch_20261129/driver_launch_a02_20261129/driver.log \
  --out /tmp/d3a_failure_analysis_13.json --snapshot-label 20261130T110445Z'
```

Kept-incumbent count (counts only, no metric value printed):

```sh
ssh ada_server 'cd /data1/zli538/paperb_d3a_20261129 && python3 - <<EOF
import json,glob
kept=0; camp=0
for sp in glob.glob("runs/*/summary.json"):
    base=sp.rsplit("/",1)[0]
    for ev in glob.glob(base+"/campaigns/*/events.jsonl"):
        camp+=1
        for line in open(ev):
            e=json.loads(line)
            if e.get("event_type")=="decision_made" and (e.get("payload") or {}).get("decision")=="kept":
                kept+=1
print(camp,kept)
EOF'
```

## Projection

```sh
python3 docs/r1/reports/d3a_audit_window_20261130/analyze_window.py
```

## G.5 continuation (`mlgym_fmnist campaigns-wave2`)

Prerequisite `audits-wave1` seal check:

```sh
A=/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlgym_fmnist/audits-wave1/chunk-0/attempt-1
(cd "$A" && sha256sum -c SHA256SUMS)   # 3/3 OK
cat /home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlgym_fmnist/wave_checks_wave1.json
```

Strict note check and launch:

```sh
cd /home/dowling/r1_tracks/t1_tasl/paper_g5_launch_20261128
git fetch origin main
python3 sweep2/t1_tasl/g5_tasl.py check-note sweep2/t1_tasl/g5_tasl_spec.json \
  --note docs/r1/authorizations/c3_t1_labels_20261128.md        # ok, K 10, strict
tmux new-session -d -s g5-a2-mlgym-fmnist-campaigns2-20261130 \
  'cd /home/dowling/r1_tracks/t1_tasl/paper_g5_launch_20261128 && \
   export G5_TASL_ENABLE_REAL=1 && \
   bash sweep2/t1_tasl/t1_tasl_node.sh g5 sweep2/t1_tasl/g5_tasl_spec.json mlgym_fmnist \
     docs/r1/authorizations/c3_t1_labels_20261128.md campaigns-wave2 \
     /home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlgym_cifar10/server_record.json \
     --enable >> /home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/_logs/g5-a2-mlgym-fmnist-campaigns2-20261130.out 2>&1'
```

The launch used the cifar-record path for the same TASL-7 proposer (`server_record.json` sha256
`8069cc5588e9e02246f98d370eb34c4fd0923a9014adcad4f6841019f13e7721`), spec sha256 `7dcc5815…`,
checkout HEAD `2178bc6e1` (ancestor of `origin/main` `cc6c9bb5`), CPUs 0–7, GPU
`GPU-4d623e76-7587-ee15-a633-46f60d220d94`.
