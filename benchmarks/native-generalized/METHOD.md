# Three-way native Proof of Leadership benchmark

The cases are Taylor (`pol`), original Lottery96 (`pol_c8`, 220-bit product) and configurable Lottery96 (`pol_general`, 229-bit product). All use the same synthetic winning note worth 50,000,000 at D = 100,000,000 and f = 1/30. Only the public lottery parameters differ between Taylor and Lottery96. Both exponential builds receive the same rate. This measures a full depth-40 PoL proof on Apple M2 arm64 with Rust 1.100.0 in release mode, RapidSnark 0.0.8, Zig 0.14.1, Circom 2.2.3 with O2, snarkjs 0.7.5 and Node 24.24.0.

Each round runs all three cases sequentially. Every six rounds use all six orders once. Each process starts with two unrecorded warmup rounds. The fresh run measures 60 rounds. Five separate 12-round runs measure precomputed witnesses. Each verification timing averages ten calls per proof using a prepared verification key. The Rust drivers compare the first two public outputs, verify valid proofs and require rejection after changing a public signal. Each native witness must match the corresponding checked WASM witness byte for byte.

Fresh witness time includes JSON serialization, native C++ execution and copying the witness. Proving measures the RapidSnark call alone. Total includes witness, proving, proof conversion and compression, and public signal conversion. Verification includes decompression. Precomputed rows also report verification without decompression. Key sizes are uncompressed .zkey file lengths in bytes. Wallet scanning, coefficient derivation, loading keys and one-time setup are outside these timings.

## Recalculate

Run `python3 summarize.py` here to check the round order, component sums and key size consistency, and regenerate both CSV summaries. Percent changes use ratios of medians. Quartiles in dispersion.csv describe individual samples and within-round differences. Timing differences from this one machine and input should not be extrapolated to all fractions or interpreted as reliable speedups.

## Repeat on Apple Silicon

Install the [native prerequisites](../native/README.md). Run both commands from the repository root using fresh absolute build paths.

```sh
bash benchmarks/native/setup.sh /path/to/new-two-case-build
bash benchmarks/native-generalized/reproduce.sh "$PWD" /path/to/new-two-case-build /path/to/new-three-case-build
```

The extension reuses the original test keys and witnesses and generates a new generalized test key from the same power-16 setup. The benchmark was run in stages. The wrapper assembles the steps for reuse. Random contributions change key hashes on a new build. Use all setup material for testing only.
