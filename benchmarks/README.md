# Benchmark data

## Configurable Lottery96

[Accuracy tests](accuracy-ten/README.md) · [Three-way native comparison](native-generalized/README.md) · [Ten-coefficient native results](native-ten/README.md)

From the repository root, recalculate summaries from the raw CSVs with Python 3.11+.

```sh
python3 benchmarks/native-generalized/summarize.py
python3 benchmarks/native-ten/summarize.py
python3 benchmarks/native-ten/compare.py
```

For fresh proofs on Apple Silicon, install the [native prerequisites](native/README.md) and run these steps in order. Setup can take hours. Keep the two build trees together because the second reuses files from the first. Never deploy test keys.

```sh
build_root=$(mktemp -d)
bash benchmarks/native/setup.sh "$build_root/base"
bash benchmarks/native-generalized/reproduce.sh "$PWD" "$build_root/base" "$build_root/generalized"
bash benchmarks/native-ten/repeat.sh "$build_root/generalized"
```

See [three-way methods](native-generalized/METHOD.md) and [ten-coefficient methods](native-ten/METHOD.md). Results go into the generalized build’s `results/` and `ten/` folders.

## Historical 220-bit results

Use the [native harness](native/README.md) to reproduce both experiments. To verify the tables from the saved measurements without a native build, run `python3 benchmarks/native/report.py --replay` from the repository root.

The two experiments used an Apple M2, an optimized Rust 1.100.0 build, Groth16 over BN254, depth 40 and the same synthetic winning note (v = 50,000,000 and D = 100,000,000). The harness called the [Logos prover and verifier backends](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/zk/proofs/pol/src/lib.rs) with [RapidSnark 0.0.8 via Rust](https://github.com/logos-blockchain/logos-blockchain-rust-rapidsnark/tree/e91187f8ccb5bbfc7bb00dac88169112428da78f). The fresh-witness test used the [Logos in-memory adapter](https://github.com/logos-blockchain/logos-blockchain-circuits/blob/d10d512253fe7d6a00d5eaeebb6d5d53d6542f63/src/pol/ffi.cpp), Circom 2.2.3 and Zig C++ at -O3. These were isolated tests of the proof path with a generic input layout and experimental keys.

- [Fresh witnesses](wruns.csv) and [summary](summary.csv). One run of 60 pairs after two warmup pairs. Total time covers JSON serialization, witness generation and buffer copying, proving, signal conversion and proof encoding. It excludes key preparation, coefficient computation, disk reads, wallet scanning, networking and verification. Each native witness matched its respective WASM witness.
- [Precomputed witnesses](precomputed-runs.csv) and [summary](precomputed.csv). Five sets of 12 pairs with two warmup pairs each. Compare columns within a run. Subtracting these measurements from fresh-witness totals does not isolate witness time.
- [Compiled circuit counts](constraints.csv). tay is Taylor, w4 is an earlier stake-digit scheme, c4 processes single exponent digits, and c8 is the paired design released here. The fields named lottery_inputs and full_inputs exclude outputs.

pol denotes Taylor and pol_c8 denotes the prototype. Both experiments alternated the order of circuits and verified all 120 measured proofs per experiment. Verification timings average ten individual checks per proof. Both public outputs matched and a modified output caused rejection. The middle half of fresh-witness totals covered 399.69–464.71 ms for Taylor and 400.34–462.65 ms for the prototype. The prototype was slower in 33 of 60 pairs. These CSVs preserve the original measurements. Rebuilding the circuits alone does not rerun the native benchmark or generate keys.
