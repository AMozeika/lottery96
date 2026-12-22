# Lottery96 for Cryptarchia leader election

Engineering brief · [Lottery96 v0.3.0](https://github.com/AMozeika/lottery96/releases/tag/v0.3.0)

## Compatibility with the Ouroboros Crypsinous security analysis

The [Ouroboros Crypsinous analysis](https://eprint.iacr.org/2018/1132) relies on a participant having the same chance of winning a slot however they divide their stake among notes. The second-order Taylor approximation breaks that equality. In the example below, a participant holding half the stake gains about **25.5 winning slots a year** by splitting one note into 100.

Lottery96 approximates the original exponential lottery with 96 fractional bits. It limits the gain from splitting one note to less than **3.331 × 10⁻²⁸ per slot**, assuming independent uniform tickets and a common coefficient and stake estimate. Rounding can still change individual outcomes. Transferring the original security guarantees to Cryptarchia requires further analysis of finite precision, adaptive Total Stake Inference (TSI) and other protocol changes.

## What changes in v0.3.0?

**One circuit supports every valid Logos `ProperU32Fraction`.** Write the target fraction of non-empty slots as f = a/b, with 0 < a < b ≤ 2³² − 1. The default remains 1/30. For a note worth v and an estimated total stake D, the ideal win probability is

$$
\phi_f(v/D)=1-(1-f)^{v/D}.
$$

The node and verifier compute a constant once per configuration and derive one public rate per estimate.

$$
K_f=\left\lfloor 2^{160}\log_2\left(\frac{b}{b-a}\right)\right\rfloor,
\qquad R=\left\lfloor K_f/D\right\rfloor.
$$

The circuit multiplies the private note value by R and evaluates the exponential using pairs of four-bit digits and fixed tables. Widening the product from 220 to 229 bits adds **nine constraints** to the full Proof of Leadership (PoL) circuit. The fractional precision and tables stay the same.

- **Migration.** Generate new proving and verification keys for the wider circuit. Reuse those keys when f changes. The verifier must independently check R against the agreed f and D.
- **Stake estimates.** At f = 1/30, the Taylor threshold turns negative above v/D ≈ 59. Lottery96 avoids the associated modular wraparound. Keep the TSI target aligned with f because a mismatch introduces a separate estimation bias.
- **Eligibility.** A positive note can have a zero threshold at extreme parameters. Check the smallest eligible note against the permitted range of f and D before deployment.

## How much does splitting change the outcome?

Assume 100 million units of true and estimated stake, f = 1/30, independent tickets and one-second slots. A participant splits one note into 100 equal notes. The table gives the expected change in winning slots over 365.25 days. A slot counts once even if several notes win.

| Stake share | Taylor | Lottery96 | Exact exponential |
|---|---:|---:|---:|
| 100% | +203.19 | −4.97 × 10⁻¹⁹ | 0 |
| 50% | +25.51 | −4.63 × 10⁻¹⁹ | 0 |

The negative entries are tiny expected losses for these particular splits. Across 270 tests with 2, 10 or 100 equal notes, Lottery96 changed the probability of at least one win by approximately −2.00 × 10⁻²⁶ to +1.26 × 10⁻²⁹ per slot. Block inclusion and rewards depend on other protocol rules.

## Numerical correctness across ten coefficients

At D = 100 million, we tested nine ratios v/D from 10⁻⁶ to 100 for each coefficient. We compared the fraction of winning integer tickets with the ideal probability computed at 110 and 160 decimal digits. The largest absolute error was **1.93 × 10⁻²⁸**, at f = 1/100 and v/D = 0.1.

Each column reports the maximum over the nine ratios. Relative errors are fractions of the ideal probability. In both ten-coefficient tables, M = 2³² − 1.

| f | Maximum absolute error | Maximum relative error |
|---|---:|---:|
| 1/M | 1.515 × 10⁻²⁸ | 3.795 × 10⁻¹³ |
| 1/1000 | 1.920 × 10⁻²⁸ | 1.526 × 10⁻¹⁹ |
| 1/100 | 1.928 × 10⁻²⁸ | 1.477 × 10⁻²⁰ |
| 1/30 | 1.873 × 10⁻²⁸ | 3.943 × 10⁻²¹ |
| 1/20 | 1.876 × 10⁻²⁸ | 3.321 × 10⁻²¹ |
| 1/10 | 1.843 × 10⁻²⁸ | 1.318 × 10⁻²¹ |
| 1/2 | 1.777 × 10⁻²⁸ | 2.161 × 10⁻²² |
| 9/10 | 1.631 × 10⁻²⁸ | 5.856 × 10⁻²³ |
| 99/100 | 1.806 × 10⁻²⁸ | 3.404 × 10⁻²³ |
| (M−1)/M | 1.819 × 10⁻²⁸ | 8.202 × 10⁻²⁴ |

**Boundary checks.** Rust and Python agreed on all 400 rates and thresholds. All 769 Circom decisions at the first losing ticket or its valid predecessor matched Rust. A separate Rust sweep found 28,297 ties and no decreases in 300,140 comparisons of sampled note values.

**Where relative error matters.** Outside the grid, with f = 1/M, v = 1 and D = 2⁶⁴ − 1, the ideal chance was about 1.26 × 10⁻²⁹. Lottery96 rounded it to zero. The relative error is 100% even though the absolute error is small.

## Native performance

We measured the full PoL on an Apple M2 with the Logos Rust prover and verifier. Each timing is the median of 60 rounds. Total generation includes the native witness, proving and encoding. Verification includes decompression. Each column has its own median. Rate derivation, wallet scanning and networking were outside the timed interval.

### Taylor and both Lottery96 builds at f = 1/30

The [three-way experiment](https://github.com/AMozeika/lottery96/tree/v0.3.0/benchmarks/native-generalized) used the same winning note worth 50 million and D = 100 million.

| Metric | Taylor | Original Lottery96 | Generalized Lottery96 |
|---|---:|---:|---:|
| Native witness (ms) | 27.02 | 28.43 | 28.59 |
| Prover alone (ms) | 778.39 | 784.17 | 770.83 |
| Total generation (ms) | 805.97 | 813.68 | 799.03 |
| Verification (ms) | 4.274 | 3.950 | 3.950 |
| Proving key (bytes) | 30,511,138 | 32,064,594 | 32,069,454 |
| Full PoL constraints | 50,663 | 53,585 | 53,594 |
| Public inputs, excluding outputs | 8 | 7 | 7 |

The generalized proving key grew by **4,860 bytes** over the original Lottery96 key. The generalized build had the lowest median total generation time in this run. With precomputed witnesses its median prover time was the highest. The two runs do not establish a consistent proving speedup.

### Generalized Lottery96 across ten coefficients

**All 600 measured proofs verified.** This [separate experiment](https://github.com/AMozeika/lottery96/tree/v0.3.0/benchmarks/native-ten) used the same 50-million-unit note, slot and key pair throughout. Compare timings within this table because machine load differed between sessions.

| f | Witness (ms) | Prover alone (ms) | Total generation (ms) | Verification (ms) |
|---|---:|---:|---:|---:|
| 1/M (stress test) | 30.005 | 906.675 | 937.883 | 4.027 |
| 1/1000 | 29.087 | 861.645 | 891.649 | 4.000 |
| 1/100 | 29.908 | 889.934 | 918.054 | 4.041 |
| 1/30 | 29.675 | 903.436 | 935.760 | 4.025 |
| 1/20 | 31.091 | 905.027 | 941.144 | 4.035 |
| 1/10 | 29.986 | 866.396 | 898.444 | 4.056 |
| 1/2 | 31.010 | 903.250 | 934.189 | 4.041 |
| 9/10 | 30.532 | 892.225 | 922.016 | 4.027 |
| 99/100 | 29.627 | 877.037 | 907.186 | 4.020 |
| (M−1)/M | 30.694 | 884.246 | 917.185 | 4.025 |

For **nine coefficients**, D stayed at 100 million. Median total generation ranged from 892 to 941 ms and verification from 4.000 to 4.056 ms. The middle 50% of timings overlapped across these cases for each phase. We observed no consistent increase as f rose.

For **1/M**, the chance of winning at v/D = 0.5 is about 1.16 × 10⁻¹⁰. We used D = 23 to make the same note win in the same slot. This stress test changes both f and D, so we excluded it from the fixed-estimate comparison.

## Reproduce the results

Download and extract the [v0.3.0 source ZIP](https://github.com/AMozeika/lottery96/archive/refs/tags/v0.3.0.zip). From the repository root, use Python 3.11 or later to recalculate both comparisons from the recorded measurements and regenerate the timing chart.

```sh
python3 benchmarks/native-generalized/summarize.py
python3 benchmarks/native-ten/summarize.py
python3 benchmarks/native-ten/compare.py
```

Open `benchmarks/native-ten/comparison.html` locally. For fresh tests and measurements, follow these guides.

- [Numerical correctness](https://github.com/AMozeika/lottery96/tree/v0.3.0/benchmarks/accuracy-ten) — after the [generalized circuit build](https://github.com/AMozeika/lottery96/blob/v0.3.0/README.md#rebuild-and-test-both-circuits), run `bash benchmarks/accuracy-ten/run.sh build`.
- [Native benchmarks on Apple Silicon](https://github.com/AMozeika/lottery96/blob/v0.3.0/benchmarks/README.md) — build the baselines, run the three-way comparison, then reuse the generalized keys for the ten-coefficient sweep. Use test keys only for benchmarking.
- [Mathematical analysis](https://github.com/AMozeika/lottery96/blob/main/docs/README.md) — Sections 6.8–6.9 cover the implementation and numerical checks. Sections 7.6–7.9 explain the measurements and reproduction steps.

Lottery96 is an experimental, unaudited implementation.
