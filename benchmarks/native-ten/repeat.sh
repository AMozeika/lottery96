#!/bin/bash
# Run in a fresh three-way build after preparing the compatible circuit and keys.
set -euo pipefail
out=$(cd "$(dirname "$0")" && pwd)
h=$(cd "$out/../native" && pwd)
cd "$1"
test ! -e ten || { echo 'Use a fresh build directory.' >&2; exit 1; }
mkdir ten
cp "$out/sample.circom" general/mantle/
(cd general && node "$h/cc.cjs" mantle/sample.circom --O2 --wasm)
node "$out/sample.cjs" >sample.txt
python3 "$out/fixtures.py"
node "$out/witness.cjs"
cp "$out/ten.rs" work/src/bin/
export RAPIDSNARK_LIB_DIR="$PWD/rapidsnark-macOS-arm64-v0.0.8/lib"
export CC="$h/zigcc" CARGO_TARGET_AARCH64_APPLE_DARWIN_LINKER="$h/zigcc"
export CARGO_PROFILE_RELEASE_STRIP=none
unset CARGO_TARGET_DIR
(cd work && cargo build --locked --release --bin ten)
work/target/release/ten >ten/runs.csv 2>ten/log
cp "$out/summarize.py" ten/
python3 ten/summarize.py
