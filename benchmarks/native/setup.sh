#!/bin/bash
# Build from a clean directory, without modifying upstream checkouts.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
[[ $(uname -sm) == "Darwin arm64" ]] || { echo "Requires macOS arm64" >&2; exit 1; }
for tool in node python3 zig cargo rustc curl shasum tar unzip perl; do
  command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
[[ $(zig version) == 0.14.1 && -f ${GMP_INCLUDE:-/opt/homebrew/opt/gmp/include}/gmp.h ]] ||
  { echo "Need Zig 0.14.1 and GMP headers (set GMP_INCLUDE)" >&2; exit 1; }
mkdir "${1:?Supply a new build directory}"
cd "$1"
{
  uname -smr
  sysctl -n machdep.cpu.brand_string 2>/dev/null || echo "CPU model unavailable"
  rustc --version
  cargo --version
  echo "Zig $(zig version)"
  echo "Node $(node --version)"
  python3 --version
} > toolchain.txt
cache=${LOTTERY_CACHE:-$PWD/downloads}
mkdir -p "$cache"
fetch() {
  local file="$cache/$1"
  if [[ ! -f $file ]]; then
    curl -fLsS --retry 3 "$2" -o "$file.part"
    mv "$file.part" "$file"
  fi
  [[ $(shasum -a 256 "$file" | cut -d' ' -f1) == "$3" ]] ||
    { echo "Checksum mismatch for $file" >&2; exit 1; }
}
source_tree() {
  fetch "$1.tgz" "https://codeload.github.com/$2/tar.gz/$3" "$4"
  mkdir "$1"
  tar -xzf "$cache/$1.tgz" --strip-components=1 -C "$1"
}
source_tree base logos-blockchain/logos-blockchain e9ae6bd29be85409346574e378d35a2765d52518 ab53a4551ff3592f22ba11fa68e91c5755cb796a662dbfcedacdb27427b8e194
source_tree circuits logos-blockchain/logos-blockchain-circuits d10d512253fe7d6a00d5eaeebb6d5d53d6542f63 4e02561323a47fce2fc37d4d299a61569f5ef2990551090a00abe9e75ff9f6d2
source_tree rs logos-blockchain/logos-blockchain-rust-rapidsnark e91187f8ccb5bbfc7bb00dac88169112428da78f e7b8ea9bed3f940b77a593dc2d8c115905b31b95a767ae84431df917f88d2486
source_tree lib iden3/circomlib 35e54ea21da3e8762557234298dbb553c175ea8d 5c3873903e9d035780f923d38f7218a9b17b0ecacf09bb42867646787eed46e7
fetch rapid.zip https://github.com/iden3/rapidsnark/releases/download/v0.0.8/rapidsnark-macOS-arm64-v0.0.8.zip dbd2c1498663223232f9c3ad02259d2839e62e784e9b1f6a0e9bd5070443990d
unzip -q "$cache/rapid.zip"
python3 "$here/verify.py"
fetch json.hpp https://raw.githubusercontent.com/nlohmann/json/v3.11.3/single_include/nlohmann/json.hpp 9bea4c8066ef4a1c206b2be5a36302f8926f7fdc6087af5d20b417d0cf103ea6
mkdir -p include/nlohmann
cp "$cache/json.hpp" include/nlohmann/
fetch compiler.tgz https://registry.npmjs.org/circom2/-/circom2-0.2.23.tgz 020f9985eccb8d6985d548719853b932cd28e9c929562a5a7ae919e6a0ee4f24
fetch sj.tgz https://registry.npmjs.org/snarkjs/-/snarkjs-0.7.5.tgz 5bbfae20941743f2a901bb0fc1ecd15d52f0f5d6fc629a896bd15f844d0ee84f
python3 "$repo/prepare.py" --legacy circuits lib keys
(
  cd keys
  tar -xzf "$cache/compiler.tgz" package/circom.wasm
  tar -xOf "$cache/sj.tgz" package/build/snarkjs.js >sj.cjs
  printf '\nmodule.exports=snarkjs;\n' >>sj.cjs
  cp "$here/input.json" "$here/setup.cjs" .
  cp "$repo/tests/full-input.json" exp.json
  for n in pol pol_c8; do
    node "$here/cc.cjs" "mantle/$n.circom" --O2 --wasm --r1cs
    node "$here/cc.cjs" "mantle/$n.circom" --O2 --no_asm --c
    mv "${n}_cpp" "../wg_$n"
  done
  shasum -a 256 -c "$here/circuits.sha256"
)
bash "$here/build.sh"
cd keys
if [[ -n ${BENCH_PTAU:-} ]]; then
  cp "$BENCH_PTAU" bench.ptau
fi
node setup.cjs
node "$here/export.cjs"
