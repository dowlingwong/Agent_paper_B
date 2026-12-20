set -u
echo "== r165 read-only source read $(date -u +%FT%TZ)"
T=/data1/zli538/paperbc_ada_20261219/b4f/runtime/trackp-gpu-50238e5a/lib/python3.12/site-packages
F=$T/transformers/integrations/hub_kernels.py
sha256sum "$F" "$T/transformers/models/qwen3_5/modeling_qwen3_5.py" "$T/torch/accelerator/__init__.py" "$T/transformers/utils/import_utils.py"
echo "== hub_kernels.py 55-140"; sed -n '55,140p' "$F"
echo "== hub_kernels.py 740-806"; sed -n '740,806p' "$F"
echo "== hub_kernels.py 984-1080"; sed -n '984,1080p' "$F"
echo "== qwen3_5 490-600"; sed -n '490,600p' "$T/transformers/models/qwen3_5/modeling_qwen3_5.py"
echo "== import_utils 330-345 and 755-772"; sed -n '330,345p;755,772p' "$T/transformers/utils/import_utils.py"
echo "== torch accelerator 55-80"; sed -n '55,80p' "$T/torch/accelerator/__init__.py"
echo "== diag dir"; ls -la /data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r164-diag
echo "== done $(date -u +%FT%TZ)"
