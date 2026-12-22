# Ten coefficients on the same generalized circuit

Apple M2, native arm64, Rust 1.100.0 release, Zig 0.14.1, Circom 2.2.3 O2, RapidSnark 0.0.8, Logos Rust proof and verification interfaces. The depth-40 generalized PoL circuit has 53,594 constraints and a 32,069,454-byte test proving key. One circuit and one key pair were used throughout.

## Synthetic winning inputs

All tests use the same synthetic 50,000,000-unit note and slot 292. The sample circuit uses the same note commitment and ticket calculation as the full PoL. It finds the first slot starting at 1 whose ticket is below P/2000. All ten full-circuit witnesses were then generated using the actual lottery condition. See config.csv for the exact rates, ticket and thresholds. The coefficient is represented by the public rate derived from f and D.

For nine coefficients D = 100,000,000. At f = 1/(2^32−1) the probability of a win for that ratio is about 1.16e−10. For this stress test alone D = 23 gives an effective win probability of about 0.000506, close to the 1/1000 case at D = 100,000,000. Other D values could work as well. This deliberately extreme underestimate is not a representative protocol state. Only the nine fixed-D cases isolate changes in f.

## Timing

Two complete warmup rounds precede 60 measured rounds, with a balanced ten-position order rotated each round. Each coefficient occurs in each position six times. Proof generation uses a fresh witness every time. Each witness must equal its Circom WASM counterpart byte for byte. The Rust harness checks the public rate and matching outputs across the ten cases, verifies each proof ten times, and requires rejection of a modified public output. The ten verification calls are averaged per proof. They are not independent samples.

Witness time includes input serialization, the native C++ computation and copying the witness. Proving measures the RapidSnark call. Total includes both steps plus proof encoding, compression and public input conversion. The verification timer includes decompression using a prepared verification key. No wallet scanning, fixture search, rate derivation, loading or setup is timed. The checks against the reference witnesses are outside the timed phases.

## Files

- runs.csv contains the 600 raw timings in execution order. Join id to config.csv.
- summary.csv contains independently calculated medians in milliseconds. Components need not sum to the median total.
- dispersion.csv gives quartiles and relative changes against 1/30 as well as paired differences in milliseconds.
- normalized.csv expresses each timing as a percentage deviation from the median of the nine fixed-D cases in the same round, then gives quartiles over the 60 rounds. This reduces sensitivity to shared timing changes, though it cannot eliminate short-lived load spikes.
- artifacts.sha256 identifies the local builds and reference witnesses. Test keys must never be used in production.

## Reproduce

Run python3 summarize.py from this directory to validate the order and recalculate the CSV summaries. No data are discarded.

Follow the [three-way instructions](../native-generalized/METHOD.md) on Apple Silicon. Then run the following command from this directory using the same three-way build path.

```sh
bash repeat.sh /path/to/three-way-build
```

The new results go to the ten directory inside that build. The wrapper assembles the steps executed in stages for this run. Rebuilding generates fresh randomized test keys.
