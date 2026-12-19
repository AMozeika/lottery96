# Lottery96 for Cryptarchia leader election

## Compatibility with the Ouroboros Crypsinous security analysis

The security analysis of [Ouroboros Crypsinous](https://eprint.iacr.org/2018/1132) relies on a property of the original exponential lottery. Splitting a participant’s stake across multiple notes leaves their probability of winning a slot unchanged. The second-order Taylor approximation used in Cryptarchia breaks that equality.

I implemented **Lottery96**, a 96-bit fixed-point approximation of the original exponential lottery, as an alternative to the Taylor approximation. The original function is

$$
\phi_f(x) = 1 - (1-f)^x, \qquad x = \frac{v}{D}.
$$

Here, v is the note value, D is the estimated total stake and f is the target fraction of non-empty slots. At f = 1/30, Lottery96 bounds the absolute probability error per note by **3.331 × 10⁻²⁸** before ticket discretization, across the supported range of 64-bit note values and positive 64-bit estimates.

This brings the implemented lottery closer to the one assumed in the original proof. **The full consensus security guarantees do not follow from numerical accuracy alone.** A security analysis of Cryptarchia would still need to account for finite precision, adaptive total stake inference and other protocol changes.

## Other engineering benefits

- **Robustness to incorrect stake estimates.** At f = 1/30, the Taylor threshold starts decreasing when v/D exceeds about 29.5 and becomes negative above about 59. Lottery96 avoids this downturn and the associated risk of modular wraparound. It removes the need for an estimate floor specifically to prevent Taylor wraparound.
- **Stake-splitting neutrality.** Lottery96 makes the effect of dividing a note into smaller notes extremely small. The examples below quantify the difference over a year.
- **Total Stake Inference (TSI) accuracy.** Lottery96 reduces the dependence of slot occupancy on how stake is distributed among notes. This reduces the resulting estimation bias. A mismatch between the lottery coefficient and the TSI target remains a separate source of bias.

## Effect of stake splitting

Assume the true and estimated total stake both remain fixed at 100 million, with f = 1/30 and independent tickets for each note. A participant splits one note into 100 equal notes. We count a slot as won if at least one of the participant’s tickets wins, even if several tickets win in that slot.

The table shows the **expected change in winning slots per year** relative to keeping one note, assuming one-second slots and 365.25 days per year.

| Participant’s share of total stake | Taylor (current) | Lottery96 (proposed) | Exact exponential |
| --- | ---: | ---: | ---: |
| 100% | +203.19 | −4.97 × 10⁻¹⁹ | 0 |
| 50% | +25.51 | −4.63 × 10⁻¹⁹ | 0 |

Under Taylor, a participant holding half the total stake can expect **about 25.5 additional winning slots per year, or 255 over ten years**, simply by splitting their stake into 100 notes. Block inclusion and rewards depend on other protocol rules.

With Lottery96, the negative values represent tiny expected losses for these particular splits. Rounding can also produce a small advantage. The [mathematical analysis](https://github.com/AMozeika/lottery96/tree/main/docs) derives upper bounds for that advantage over one slot and multiple years.

## Computational cost

We compared both full Proof of Leadership (PoL) circuits using the Logos Rust prover and verifier on an Apple M2. Each of 60 paired rounds used the same synthetic winning note for both circuits. The note was worth 50 million and the total stake estimate was 100 million. The timing rows report medians.

| Metric | Taylor (current) | Lottery96 (proposed) | Change |
| --- | ---: | ---: | ---: |
| Proof generation including native witness generation and encoding | 414.05 ms | 415.18 ms | +0.27% |
| Proof verification including decompression | 1.606 ms | 1.498 ms | −6.74% |
| Proving-key size | 29.10 MiB | 30.58 MiB | +5.09% |
| Constraints in the full PoL circuit | 50,663 | 53,585 | +5.77% |
| Public inputs in the full PoL circuit, excluding outputs | 8 | 7 | −12.50% |

**Median proof generation took 1.13 ms longer with Lottery96.** That difference was small compared with the variation between runs. Verification was faster in this experiment, while the proving key grew by 1.48 MiB. The benchmark covers the proof path for one winning note. Wallet scanning and network operations were outside the timed interval.

## Implementation and reproducibility

The [Lottery96 repository](https://github.com/AMozeika/lottery96) includes the Circom circuit, Rust and Python implementations, test vectors, mathematical analysis and native benchmarking harness.

- [Download the latest release](https://github.com/AMozeika/lottery96/releases/latest).
- [Read the analysis of stake splitting and TSI equilibrium bias](https://github.com/AMozeika/lottery96/tree/main/docs).
- [Reproduce the native benchmarks on Apple Silicon](https://github.com/AMozeika/lottery96/tree/main/benchmarks/native).

To check the published tables on any platform with Python 3.11 or later, run the following command from the repository root.

```sh
python3 benchmarks/native/report.py --replay
```

This command recalculates the summaries from the published measurements. The native harness generates new proofs and timings.
