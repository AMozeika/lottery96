# Lottery96 numerical checks for ten coefficients

The main grid uses D = 100,000,000 and v/D in {0.000001, 0.001, 0.01, 0.1, 0.5, 1, 2, 10, 100}. The ten coefficients include the two endpoints of the supported proper u32 fractions. The largest observed absolute probability error was 1.928e-28 at f = 1/100 and x = 0.1. The largest relative error on the grid was 3.795e-13 at the smallest coefficient and x = 0.000001. All sampled errors satisfied the specification bound (25 + 2 ln 2)/2^96 plus a ticket discretization term below 1/P.

The implemented probability is the first losing ticket divided by the field modulus P, assuming uniform canonical tickets. The ideal probability is 1 − exp((v/D) ln(1−f)). Decimal calculations at 110 and 160 significant digits agreed to within 1e-100 absolute. For exponents below −500 the reference uses 1 with error below 8e-218. This is a numerical comparison, not an exhaustive proof.

- grid.csv gives the 90 primary probabilities and errors. Relative errors are fractions of the ideal probability.
- splits.csv compares independent notes with the same D. The signed difference is the probability of at least one win among N equal notes minus the unsplit probability. Integer arithmetic gives the numerator before decimal conversion. Across 270 cases the range was −2.00131e-26 to +1.26218e-29. A negative value is a disadvantage.
- other.csv covers the remaining 310 cases including zero, extreme estimates and note values, and split note sizes. For v = 1, D = 2^64−1 and f = 1/(2^32−1), the implemented probability is zero compared with an ideal 1.26218e-29. Relative error is 100% in this case. Rounding can erase tiny chances.
- monotonicity.csv compares adjacent sampled note values at fixed f and D. The Rust probe also tested v from 0 to 10,000 at D = 10^8 and D = 2^64−1 and a million-unit step sweep through 10^10 at D = 10^8. Among 300,140 comparisons there were 28,297 ties and no decreases. This does not imply strict monotonicity.
- vectors.json contains 400 Rust thresholds checked against the Python integer model. Circom receives the externally computed rate. The standalone circuit is checked at the first losing ticket and its predecessor where valid. The check concerns decision agreement, not the full PoL or a proof of circuit soundness.

## Reproduction

Follow the [configurable circuit build instructions](../../README.md#rebuild-and-test-both-circuits). From the repository root, use Rust, Python 3.11+ and Node.js to regenerate the results in a temporary directory, compare them with the saved files and check Circom decisions.

```sh
bash benchmarks/accuracy-ten/run.sh build
```

To check only the saved vectors, run the following command from this directory.

```sh
node circuit.cjs ../../build
```

The build script copies Rust sources to a fresh temporary directory. The test uses Python 3.11 or newer. The standalone c8.wasm SHA-256 for this run was f790a8223f9a542325040953c592b587a0f6f5a5fc11e0149606cb87b6ccdf02.

All 769 Circom boundary checks passed for the 400 cases.
