set -eu
date -u
hostname
nvidia-smi --query-gpu=index,uuid,name,memory.total,driver_version,vbios_version,mig.mode.current,ecc.mode.current,power.limit,power.default_limit,clocks.max.sm,clocks.max.memory,compute_mode,pci.bus_id,pcie.link.gen.max,pcie.link.width.max --format=csv
nvidia-smi topo -m
for i in 5 6 7 4; do
  b=$(nvidia-smi -i "$i" --query-gpu=pci.bus_id --format=csv,noheader | cut -c5- | tr A-F a-f)
  echo "$i $b"
  cat "/sys/bus/pci/devices/$b/numa_node" "/sys/bus/pci/devices/$b/local_cpulist"
  nvidia-smi -i "$i" -q -d CLOCK,POWER | grep -Ei 'Limit|Graphics|SM +:|Memory +:'
done
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv
nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv
tmux list-sessions -F '#S' 2>/dev/null | grep pbc || :
cd /data1/zli538/paperbc_ada_20261219/b4f/runtime/pbc-20261219-75-ada51-build
export CUDA_VISIBLE_DEVICES="" PATH=/usr/local/cuda-12.4/bin:/usr/bin:/bin
unset LD_LIBRARY_PATH
sha256sum build/bin/llama-server
test "$(sha256sum build/bin/llama-server | cut -d' ' -f1)" = 7a9465659b4c5ddb25ff6e717ec7334090e432c7d797073bc3aabb97d2d55607
echo BEGIN_LIBS
ldd build/bin/llama-server | awk '$2=="=>" && $3~/^\// {print $3} $1~/^\// {print $1}' | sort -u | xargs -r sha256sum
sha256sum /lib/x86_64-linux-gnu/libcuda.so.1
echo END_LIBS
