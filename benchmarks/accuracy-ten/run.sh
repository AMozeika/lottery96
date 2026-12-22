#!/bin/bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
build=$(cd "${1:?Supply the generalized Circom build directory}" && pwd)
dest=$(mktemp -d)
echo "Temporary Rust build and generated results in $dest"
cp -R "$src"/../../rust/{src,Cargo.toml,Cargo.lock} "$dest/"
cp "$src/probe.rs" "$dest/src/main.rs"
cd "$dest"
cargo build --locked --release --bin lottery96
python3 "$src/check.py" "$dest/target/release/lottery96"
for file in "$src"/*.csv "$src/vectors.json"; do
  cmp "$file" "$(basename "$file")"
done
node "$src/circuit.cjs" "$build"
