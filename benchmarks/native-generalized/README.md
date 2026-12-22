# Native Lottery96 comparison

Median milliseconds from 60 rounds per case per mode on Apple M2, f = 1/30.

| Metric | Taylor | Original | Generalized |
|---|---:|---:|---:|
| Full PoL constraints | 50,663 | 53,585 | 53,594 |
| Witness | 27.02 | 28.43 | 28.59 |
| Prove after witness | 778.39 | 784.17 | 770.83 |
| Total generation including encoding | 805.97 | 813.68 | 799.03 |
| Verify including decompression | 4.274 | 3.950 | 3.950 |
| Prove in separate precomputed run | 774.30 | 766.70 | 795.99 |
| Proving key in bytes | 30,511,138 | 32,064,594 | 32,069,454 |

The generalized build adds 4,860 bytes (0.0152%) over the original. Its median total time was 1.80% lower, but proving time alone changed direction between experiments. The middle half of fresh total times ranged from 771 to 847 ms for generalized and 778 to 853 ms for original Lottery96. These results do not establish a speedup or a systematic slowdown. The absolute times differ from earlier published measurements. Use the baselines measured here for comparisons.

All 360 measured proofs verified. See [methods](METHOD.md), [summary](summary.csv) and [dispersion](dispersion.csv). Each reported median is calculated independently.
