#!/bin/bash
# Arguments are the configurable checkout, a completed two-case build and a new output directory.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$1" && pwd)
d=$(cd "$2" && pwd)
h="$repo/benchmarks/native"
mkdir "$3"
cd "$3"
mkdir keys results
ln -s "$d"/{base,circuits,rs,rapidsnark-macOS-arm64-v0.0.8,include,pol.dylib,pol_c8.dylib,wg_pol,wg_pol_c8,pol.wtns,pol_c8.wtns,pol.vk,pol_c8.vk} .
python3 "$repo/prepare.py" circuits "$d/lib" general
cp -R "$d/keys/package" general/
(
 cd general
 node "$h/cc.cjs" mantle/pol_c8.circom --O2 --wasm --r1cs
 node "$h/cc.cjs" mantle/pol_c8.circom --O2 --no_asm --c
)
mv general/pol_c8_cpp wg_pol_general
mv wg_pol_general/pol_c8.cpp wg_pol_general/pol_general.cpp
mv wg_pol_general/pol_c8.dat wg_pol_general/pol_general.dat
export RAPIDSNARK_LIB_DIR="$PWD/rapidsnark-macOS-arm64-v0.0.8/lib"
export CC="$h/zigcc" CARGO_TARGET_AARCH64_APPLE_DARWIN_LINKER="$h/zigcc" CARGO_PROFILE_RELEASE_STRIP=none
unset CARGO_TARGET_DIR
bash -eu -o pipefail "$src/build-general.sh"
python3 "$h/prepare.py"
cp "$src/main.rs" work/src/
cp "$src/precomputed.rs" work/src/bin/
(cd work && cargo build --locked --release --bins)
(
 cd keys
 ln -s "$d/keys/"{sj.cjs,bench.ptau,pol.zkey,pol_c8.zkey,input.json,exp.json,pol.r1cs,pol_c8.r1cs} .
 cp ../general/pol_c8.r1cs pol_general.r1cs
 mkdir pol_general_js
 cp ../general/pol_c8_js/pol_c8.wasm pol_general_js/pol_general.wasm
 cp "$src/"{setup,export}.cjs .
 node setup.cjs
 node export.cjs
)
bash "$src/run-three.sh"
cp "$src/summarize.py" results/
python3 results/summarize.py
