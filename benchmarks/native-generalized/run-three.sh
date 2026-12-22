#!/bin/bash
set -eu
shasum -a 256 keys/{pol,pol_c8,pol_general}.{r1cs,zkey} *.wtns > results/artifacts.sha256
work/target/release/polbench > results/wruns.csv 2>fresh.log
for i in 1 2 3 4 5; do
  work/target/release/precomputed > results/runs$i.csv 2>>pre.log
done
wc -l results/*.csv
