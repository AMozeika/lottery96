#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export RAPIDSNARK_LIB_DIR="$PWD/rapidsnark-macOS-arm64-v0.0.8/lib"
export CC="$here/zigcc" CARGO_TARGET_AARCH64_APPLE_DARWIN_LINKER="$here/zigcc"
export CARGO_PROFILE_RELEASE_STRIP=none
unset CARGO_TARGET_DIR
python3 "$here/prepare.py"
(cd work && cargo build --locked --release --bins)

root=$PWD
res="$root/circuits/.github/resources/witness-generator"
for n in pol pol_c8; do
  sh "$res/fix_calcwit_leak.sh" "wg_$n"
  (
    cd "wg_$n"
    cp -R ../circuits/src/{pol,circom_adapter.cpp,circom_adapter.hpp,circom_fwd.hpp,types.hpp,assert.h} .
    # Renamed main is an ordinary non-void function.
    perl -0777 -i -pe 's/\n}\s*$/\n  return 0;\n}\n/ or die "unexpected main.cpp"' main.cpp
    flags=(-target aarch64-macos.13.0 -std=c++11 -O3 -fno-sanitize=all -fPIC
      -Wno-address-of-packed-member -Dmain=circom_main -I. -I"$root/include"
      -I"${GMP_INCLUDE:-/opt/homebrew/opt/gmp/include}" -include "$res/macos.gmp_patch.hpp")
    pids=()
    for f in main.cpp calcwit.cpp fr.cpp "$n.cpp" pol/ffi.cpp circom_adapter.cpp; do
      zig c++ "${flags[@]}" -c "$f" -o "${f%.cpp}.o" &
      pids+=("$!")
    done
    for pid in "${pids[@]}"; do wait "$pid"; done
    zig c++ "${flags[@]}" -shared -o "../$n.dylib" main.o calcwit.o fr.o "$n.o" \
      pol/ffi.o circom_adapter.o "$RAPIDSNARK_LIB_DIR/libgmp.a"
  )
done
