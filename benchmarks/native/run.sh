#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cd "${1:?Supply the prepared build directory and a new results directory name}"
out=${2:?Missing results directory}
mkdir "$out"
if [[ -f toolchain.txt ]]; then cp toolchain.txt "$out/"; fi
shasum -a 256 keys/{pol,pol_c8}.{r1cs,zkey} > "$out/artifacts.sha256"
work/target/release/polbench > "$out/wruns.csv"
for i in "" 2 3 4 5; do
  work/target/release/precomputed > "$out/runs$i.csv"
done
cd "$out"
python3 "$here/report.py" --results .
cat summary.csv precomputed.csv
