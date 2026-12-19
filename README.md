# Lottery96 · paired four-bit exponential lottery

**Experimental release v0.2.3** for engineers evaluating leader election with a private note value. The Python and Rust references implement the same integer decision as the Circom circuit at a slot activation coefficient of 1/30. The implementation uses 96 **fractional** bits and one public lottery coefficient.

This research prototype has not been audited or deployed. It does not generate tickets, establish eligibility on its own or prove consensus security. No license has been selected for the original code. Upstream projects retain their own licenses.

Read the [engineering brief](docs/engineering-brief.md) for a comparison with the Taylor lottery, including the effect of stake splitting, proof generation and verification times, and proving-key size.

## Mathematical analysis

The [mathematical analysis](docs/README.md) compares the Taylor approximation with the exponential lottery. It derives bounds on rounding error, the effect of splitting stake over multiple slots, and bias in total stake inference. [Figure 1](docs/assets/stake-splitting-v1.6.3.png) compares the change in winning probability when a participant splits one note into up to 100 notes.

## Try it in Python

Python 3.11 or newer is sufficient. Run from the repository root.

```sh
python3 test_reference.py
python3 reference.py 100000000 50000000 42
```

The arguments are the positive total stake estimate D, private note value v and a canonical integer ticket U. Ticket 42 is a synthetic example. The example returns win = true. The returned threshold is the **first losing ticket**. A ticket equal to it loses.

## Use the Rust reference

```sh
cargo test --locked --manifest-path rust/Cargo.toml
```

The library in [rust/src/lib.rs](rust/src/lib.rs) exposes rate, threshold and wins. It uses integer arithmetic and precomputed constants. It returns None for noncanonical tickets. The reference uses variable-time arithmetic. Evaluate side-channel requirements before integrating it with sensitive data.

## Rebuild and test both circuits

Use Circom 2.2.3, Node.js (tested with 24), Python and Git. The helper creates a new build directory and leaves the upstream checkouts unchanged. Start with a fresh directory name for each build.

```sh
git clone https://github.com/logos-blockchain/logos-blockchain-circuits.git upstream
git -C upstream checkout --detach d10d512253fe7d6a00d5eaeebb6d5d53d6542f63
git clone https://github.com/iden3/circomlib.git circomlib
git -C circomlib checkout --detach 35e54ea21da3e8762557234298dbb553c175ea8d
python3 prepare.py upstream circomlib build
(
  cd build
  circom mantle/c8.circom --O2 --wasm --r1cs
  circom mantle/pol_c8.circom --O2 --wasm --r1cs
)
node check.cjs build
```

The standalone [circuit](circuits/c8.circom) returns 0 or 1. Its public signal is rate. A verifier using it must require output 1 and bind the ticket and value to the protocol. For the full PoL example, prepare.py replaces the Taylor check in a copy of the pinned circuit, uses its existing ticket derivation and retains the constraint requiring a win. The modified full circuit has seven public inputs plus two public outputs. A production change would require new keys, public input serialization, matching node selection and a coordinated protocol upgrade.

The [188 vectors](tests/vectors.json) cover canonical boundary tickets, zero and maximum note values, estimates from 1 through 2⁶⁴ − 1 and whole exponent transitions. Large integers are decimal strings to preserve precision in JavaScript. The circuit test also checks the SHA-256 digest of a complete synthetic PoL witness against the benchmark. Witness ordering can change with compiler version or flags. No real wallet data, proving keys or setup material are needed.

## How it works

The ideal probability is 1 − (29/30)^(v/D). Write the corresponding losing probability as 2^(−t), where t = log₂(30/29) v/D. The verifier derives a single multiplier from D. The circuit multiplies by v and splits the fractional exponent into 24 four-bit digits. A pair of digits selects the row and column of a fixed 16 × 16 table. Twelve selections and one whole-part factor determine the rounded losing probability.

**The verifier must derive rate from the agreed D.** The proof does not bind rate to a separate D. Never accept a prover-selected multiplier. The [arithmetic specification](SPEC.md) gives input bounds, rounding order, test commitments and limitations.

## Experimental results

The [native benchmarking harness](benchmarks/native/README.md) rebuilds both Proof of Leadership circuits and runs the fresh and precomputed witness experiments on Apple Silicon. To check the published summaries on any platform, run `python3 benchmarks/native/report.py --replay` from the repository root.

| Full PoL | Taylor | Paired four-bit |
|---|---:|---:|
| Public inputs, excluding outputs | 8 | 7 |
| Constraints | 50,663 | 53,585 |
| Test proving key | 29.10 MiB | 30.58 MiB |
| Median native witness time | 12.79 ms | 13.97 ms |
| Median generation including witness and encoding | 414.05 ms | 415.18 ms |
| Median verification including decompression | 1.606 ms | 1.498 ms |

These are local measurements for one synthetic winning note. The observed 0.27% difference in total generation time was small relative to run-to-run variation. See [methodology and raw results](benchmarks/README.md). These timings do not measure scanning a wallet with the standalone Rust reference.
