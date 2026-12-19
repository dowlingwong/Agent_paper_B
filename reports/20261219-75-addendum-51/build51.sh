#!/bin/bash
set -euo pipefail
umask 077
export CUDA_VISIBLE_DEVICES="" HOME="$PWD" TMPDIR="$PWD/tmp" PATH=/usr/local/cuda-12.4/bin:/usr/bin:/bin
unset LD_LIBRARY_PATH CMAKE_PREFIX_PATH CPATH LIBRARY_PATH
mkdir src tmp
echo '9dac437fe08d7b06e705979f435e6a18081bd2be9f46045c4e9c43023693460a  llama51.tar.gz' | sha256sum -c -
tar -xzf llama51.tar.gz -C src
sha256sum /usr/bin/{cmake,cc,c++,ld,make} /usr/local/cuda-12.4/bin/{nvcc,ptxas,nvlink}
cmake --version
nvcc --version
c++ --version
cmake -S src -B build -DGGML_CUDA=ON -DGGML_NATIVE=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=89 -DCMAKE_CUDA_COMPILER=/usr/local/cuda-12.4/bin/nvcc -DLLAMA_BUILD_NUMBER=11669 -DLLAMA_BUILD_COMMIT=620d2225c -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build -j 3 --target llama-server
sha256sum build/CMakeCache.txt build/compile_commands.json build/bin/llama-server
ldd build/bin/llama-server >resolved
cat resolved
if grep -q 'not found' resolved; then exit 3; fi
awk '$2=="=>" && $3~/^\// {print $3} $1~/^\// {print $1}' resolved | sort -u | xargs -r sha256sum
sha256sum /lib/x86_64-linux-gnu/libcuda.so.1
