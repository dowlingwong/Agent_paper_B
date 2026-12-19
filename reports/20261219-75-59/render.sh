set -euo pipefail
umask 077
export PATH=/usr/bin:/bin HOME="$PWD" TMPDIR="$PWD/tmp" CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1
unset LD_LIBRARY_PATH CMAKE_PREFIX_PATH CPATH LIBRARY_PATH
mkdir src tmp
m=/data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf
src=../runtime/pbc-20261219-75-ada51-build/llama51.tar.gz
echo "9dac437fe08d7b06e705979f435e6a18081bd2be9f46045c4e9c43023693460a  $src" | sha256sum -c -
tar -xzf "$src" -C src
cmake -S . -B build -DSOURCE="$PWD/src" -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_CUDA=OFF -DGGML_OPENMP=OFF -DLLAMA_BUILD_COMMON=ON -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_TOOLS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_SERVER=OFF -DLLAMA_BUILD_APP=OFF -DLLAMA_OPENSSL=OFF -DLLAMA_BUILD_NUMBER=11669 -DLLAMA_BUILD_COMMIT=620d2225c
cmake --build build -j 2 --target render
ldd build/render > resolved
cat resolved
if grep -Ei 'cuda|nvidia|not found' resolved; then exit 2; fi
echo "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75  $m" | sha256sum -c -
for run in 1 2; do
 build/render "$m" p{0..7} > ids.$run
 sha256sum p?.render > digest.$run
done
cmp ids.1 ids.2
cmp digest.1 digest.2
sha256sum build/render ids.1 p?.render
awk '{print $1,NF-1}' ids.1
