#!/bin/bash
set -euo pipefail
mkdir receipt
exec >receipt/probe.log 2>&1
trap 'rc=$?; echo "$rc" >receipt/exit; if [ "$rc" -ne 0 ]; then echo "FAIL rc=$rc" >receipt/STOP; fi' EXIT
export PATH=/opt/r1/envs/trackp/bin:/opt/r1/llama/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
date -u
sha256sum --check checks.sha256
tar -xf support.tar
sha256sum --check - <<'HASHES'
5b2f9da7cafd6d1a2d84185f558d4daef81a72d91d01e28aca05c45aba93a5ee  artefacts/docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json
51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551  artefacts/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/calibrated/temperature.json
f829cad3d0ec27a2e5cd1d2fd60dcab0f7e2c897357e2c20dd49df48b9072739  artefacts/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/best/adapter/README.md
b3f719d970f735987567d17bebf172a21df6146b40a9be1673a869945373dc51  artefacts/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/best/adapter/adapter_config.json
6783cfd2d77b6d54ff75b12878799ae1d9c7afbffd9452306e3fa0304057b8e8  artefacts/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/best/adapter/adapter_model.safetensors
df9271c83c0966e87a28e150c7604a0ab41e7a62e16d12eabdc570661690645f  artefacts/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/best/heads.safetensors
395c313d0b8198ddd203b93ffb9b20be872b465b13f6de308742ffc98931e779  artefacts/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/best/manifest.json
HASHES
timeout --kill-after=35s 2100s /opt/r1/envs/trackp/bin/python3 -B replay75.py
