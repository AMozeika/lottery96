# Generalized Lottery96 across ten coefficients

All 600 proofs verified. Across nine fixed-estimate cases, median total generation ranged from 891.65 to 941.14 ms. Median verification ranged from 4.000 to 4.056 ms. The interquartile ranges overlap for each phase. We see no consistent increase with f in this run.

Medians in milliseconds, 60 fresh proofs per case. The first row uses a different estimate to produce a winning stress input.

| f | D | Witness | Prover | Total | Verify |
|---|---:|---:|---:|---:|---:|
| 1/4294967295 | 23 | 30.005 | 906.675 | 937.883 | 4.027 |
| 1/1000 | 100000000 | 29.087 | 861.645 | 891.649 | 4.000 |
| 1/100 | 100000000 | 29.908 | 889.934 | 918.054 | 4.041 |
| 1/30 | 100000000 | 29.675 | 903.436 | 935.760 | 4.025 |
| 1/20 | 100000000 | 31.091 | 905.027 | 941.144 | 4.035 |
| 1/10 | 100000000 | 29.986 | 866.396 | 898.444 | 4.056 |
| 1/2 | 100000000 | 31.010 | 903.250 | 934.189 | 4.041 |
| 9/10 | 100000000 | 30.532 | 892.225 | 922.016 | 4.027 |
| 99/100 | 100000000 | 29.627 | 877.037 | 907.186 | 4.020 |
| 4294967294/4294967295 | 100000000 | 30.694 | 884.246 | 917.185 | 4.025 |

[Chart](comparison.html) · [Methods](METHOD.md) · [Raw timings](runs.csv)
