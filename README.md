# Lottery96 · paired four-bit exponential lottery

**Experimental configurable build.** The Rust and Python references accept every [Logos ProperU32Fraction](https://github.com/logos-blockchain/logos-blockchain/blob/6c0dce0ac9db991f0327c87c71b4c967e9dd0150/utils/src/math.rs#L240-L257) with 0 < a < b ≤ 2³² − 1. The default remains 1/30. The same circuit handles all fractions using one public rate and 96 fractional bits. Protocol configuration can impose narrower limits.

This research prototype has not been audited or deployed. It does not generate tickets, establish eligibility on its own or prove consensus security. No license has been selected for the original code. Upstream projects retain their own licenses.

Read the [engineering brief](docs/engineering-brief.md) for a comparison with the Taylor lottery, including the effect of stake splitting, proof generation and verification times, and proving-key size.

## Mathematical analysis

The [mathematical analysis v1.7.0](docs/README.md) compares the Taylor approximation with the exponential lottery. It derives bounds on rounding error, the effect of splitting stake over multiple slots, and bias in total stake inference. [Figure 1](docs/assets/stake-splitting-v1.7.0.png) compares the change in winning probability when a participant splits one note into up to 100 notes.

## Try it in Python

Python 3.11 or newer is sufficient. Run from the repository root.

```sh
python3 test_reference.py
python3 reference.py 100000000 50000000 42
python3 reference.py 100000000 50000000 42 --f 3/4
```

In Python, pass the optional tuple `f=(3, 4)` to `multiplier`, `threshold` or `wins`. The positional CLI arguments are the positive total stake estimate D, private note value v and a canonical integer ticket U. Ticket 42 is a synthetic example. The example returns win = true. The returned threshold is the **first losing ticket**. A ticket equal to it loses.

## Use the Rust reference

```sh
cargo test --locked --manifest-path rust/Cargo.toml
```

Use `Lottery::new(a, b)` once per configuration. Invalid fractions return `None`. Call `rate`, `threshold` and `wins` on that instance. The original free functions in [rust/src/lib.rs](rust/src/lib.rs) still use 1/30. It uses integer arithmetic and precomputed constants. It returns None for noncanonical tickets. The reference uses variable-time arithmetic. Evaluate side-channel requirements before integrating it with sensitive data.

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

The [188 vectors](tests/vectors.json) cover canonical boundary tickets, zero and maximum note values, estimates from 1 through 2⁶⁴ − 1 and whole exponent transitions. Large integers are decimal strings to preserve precision in JavaScript. The circuit test also checks the [configurable cases](tests/fractions.json) at ticket boundaries and the digest of a synthetic PoL witness for each build. Witness ordering can change with compiler version or flags. No real wallet data, proving keys or setup material are needed.

## How it works

The ideal probability is 1 − (1 − f)^(v/D). Write the corresponding losing probability as 2^(−t), where t = log₂(b/(b−a)) v/D. The verifier derives a single multiplier from f and D. The circuit multiplies by v and splits the fractional exponent into 24 four-bit digits. A pair of digits selects the row and column of a fixed 16 × 16 table. Twelve selections and one whole-part factor determine the rounded losing probability.

**The verifier must derive rate from the agreed f and D.** The circuit has no separate inputs for these parameters. Never accept a prover-selected multiplier. The [arithmetic specification](SPEC.md) gives input bounds, rounding order, test commitments and limitations.

## Constraint comparison

Both builds use Circom 2.2.3 with `--O2` and the same pinned upstream sources. The only circuit change is the width of the product of the note value and the public rate. The tables are identical.

| Circuit | v0.2.3 (220 bits) | Configurable (229 bits) | Added | Public inputs / outputs |
|---|---:|---:|---:|---:|
| Standalone lottery | 4,222 | 4,231 | 9 (+0.213%) | 1 / 1 |
| Full PoL | 53,585 | 53,594 | 9 (+0.0168%) | 7 / 2 |

To reproduce after the build above, compile the original width in a second directory.

```sh
python3 prepare.py --legacy upstream circomlib build-legacy
(
  cd build-legacy
  circom mantle/c8.circom --O2 --wasm --r1cs
  circom mantle/pol_c8.circom --O2 --wasm --r1cs
)
node check.cjs build-legacy --legacy
python3 benchmarks/compare_widths.py build-legacy build
```

The 229-bit circuit needs new proving and verification keys. Changing the fraction within that build does not require recompilation. The generalized proving key grew by 4,860 bytes to 32,069,454 bytes. The original harness explicitly selects the 220-bit build for historical reproducibility.

## Configurable lottery tests and benchmarks

- [Numerical correctness](benchmarks/accuracy-ten/README.md) covers ten coefficients, nine stake ratios, 270 splits and 769 Circom boundary decisions. The largest absolute error on the main grid was 1.93 × 10⁻²⁸. A separate extreme case rounded a small positive chance to zero.
- [Three-way comparison](benchmarks/native-generalized/README.md) measures Taylor and both Lottery96 builds at f = 1/30. The results do not establish a consistent proving speedup.
- [Ten-coefficient benchmark](benchmarks/native-ten/README.md) includes all 600 measured proofs. Median total generation took 892–941 ms across the nine fixed-estimate cases. The smallest fraction used D = 23 as a separate stress test.

See the [benchmark guide](benchmarks/README.md) for reproduction instructions. Compare timings within each session. The historical table below comes from an earlier run.

## Original 1/30 benchmark results (220 bits)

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
