# Native Proof of Leadership benchmark

Compare the Taylor lottery (`pol`) with Lottery96 (`pol_c8`) on the same synthetic winning note. The harness builds two complete depth-40 PoL circuits and calls the Logos Rust prover and verifier. It measures the proof path in isolation. It does not time wallet scanning or run a blockchain node.

## Check the published numbers on any platform

From the repository root, with Python 3.11 or later, run

```sh
python3 benchmarks/native/report.py --replay
```

This replays 120 fresh-witness measurements and 120 precomputed-witness measurements from the [published CSVs](../README.md). It checks the paired order, totals and summary tables in a temporary directory. It does not generate proofs.

## Run the native experiments on Apple Silicon

Use a native arm64 macOS shell. The original measurements used an Apple M2, Rust and Cargo 1.100.0, Zig 0.14.1, Node.js 24.24.0, Python 3.11 and Homebrew GMP headers. Install those tools first. The scripts also use Bash, Perl, curl, shasum, tar and unzip. Set `GMP_INCLUDE` to an absolute directory containing `gmp.h` if it is outside `/opt/homebrew/opt/gmp/include`.

The Zig target, dynamic loader flags, compiler workaround and RapidSnark library are specific to macOS arm64. Linux and Intel macOS require a port. Use a fresh build directory outside the checkout, with several GB available. Run from the repository root.

```sh
build=$(mktemp -d)/lottery96
bash benchmarks/native/setup.sh "$build" &&
  bash benchmarks/native/run.sh "$build" results
```

The first command downloads pinned upstream sources and tools, builds the circuits and native code, and generates a **local test setup**. Allow several hours for a cold setup. Keep the computer awake. Never use these keys for deployment. No wallet, production keys or private data are required.

For another measurement with the same keys, close other intensive applications and run

```sh
bash benchmarks/native/run.sh "$build" repeat
```

The second argument names a **new** directory inside the build tree. Existing runs are preserved. Inspect `$build/results/summary.csv` for fresh-witness timings and `$build/results/precomputed.csv` for precomputed timings and key sizes. Raw samples are in `wruns.csv` and `precomputed-runs.csv`. Keep `toolchain.txt` and `artifacts.sha256` with the results to identify the machine, build tools, circuits and test keys. To recalculate both tables from a run's original files, use

```sh
python3 benchmarks/native/report.py --results "$build/results"
```

## What the scripts do

1. [setup.sh](setup.sh) pins source archives and checks SHA-256 before extraction. It verifies RapidSnark 0.0.8 against the wrapper's unpacked hash. Cargo uses [Cargo.lock](Cargo.lock). Circom 2.2.3 runs through the circom2 0.2.23 WASM package. The script compiles both circuits with `--O2`, checks the [R1CS hashes](circuits.sha256), and generates C++ with `--no_asm`.
2. [prepare.py](prepare.py) assembles a small workspace from the upstream prover, Groth16 verifier and serialization helpers, retaining the release profile with stripping disabled. [build.sh](build.sh) builds the two Rust executables and two isolated C++ libraries using the upstream witness adapter, destructor fix and macOS GMP patch. [zigcc](zigcc) adapts the linker flags for Zig.
3. [setup.cjs](setup.cjs) uses snarkjs 0.7.5 for a shared power-16 BN254 setup with a local random contribution and a separate random contribution for each circuit. [export.cjs](export.cjs) derives verification keys, checks both WASM witnesses against their constraints and compares the witness digests with the originals. The [Taylor input](input.json) and [Lottery96 input](../../tests/full-input.json) differ only in the lottery coefficients. Both use a note worth 50,000,000 and an estimated stake of 100,000,000.
4. [run.sh](run.sh) runs [fresh witnesses](main.rs) for 60 pairs, then [precomputed witnesses](precomputed.rs) in five independent process launches of 12 pairs each. Each launch discards two warmup pairs and alternates which circuit goes first. The native witness must match the WASM bytes. Both public outputs must agree, every proof must verify, and changing the first output must cause rejection.
5. [report.py](report.py) computes medians, inclusive quartiles, relative changes between medians and paired differences (Lottery96 minus Taylor). The last two columns in the fresh table are the 22nd and 39th ordered differences out of 60. Treat the interval as descriptive because successive timings may be correlated.

## Interpreting a rerun

The fresh timer includes JSON serialization, native witness generation and buffer copying, proving, public signal conversion and proof encoding. Verification is separate and averages ten checks per proof including decompression. The precomputed experiment also times verification alone. Disk I/O, setup, coefficient computation and chain data assembly are outside the timers. The harness uses a generic public input vector to handle the change in input count.

Compare constraint counts, witness digests and key sizes first. The original Taylor and Lottery96 keys occupied 30,511,138 and 32,064,594 bytes. Random setup changes key contents. CPU load, temperature and software versions affect timings. Do not expect identical milliseconds or subtract medians from different experiments to estimate witness time.

## Reusing local build inputs

Set `LOTTERY_CACHE` to an absolute directory to reuse downloaded archives. Cargo maintains its own cache. A checksum mismatch stops setup. Verify the source and archive version before retrying.

To skip the slow shared setup on a subsequent clean build, set `BENCH_PTAU` to the absolute path of your own previously generated `keys/bench.ptau` from this harness. Each circuit still gets a new test key. If key generation was interrupted after the shared setup completed, rerun these commands from the repository root with the original build path.

```sh
harness="$PWD/benchmarks/native"
(cd "$build/keys" && node setup.cjs && node "$harness/export.cjs")
```

This replaces the local circuit keys and their corresponding verification keys. Keep earlier measurements separate. No generated keys, witnesses, upstream source trees or native binaries are tracked in this repository.
