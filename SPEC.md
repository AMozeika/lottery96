# Integer specification

This prototype fixes f = 1/30, 1 ≤ D < 2⁶⁴ and 0 ≤ v < 2⁶⁴. Use canonical integer tickets 0 ≤ U < P. Protocol eligibility rules may further restrict values. Reject invalid encodings before field conversion.

```text
P = 21888242871839275222246405745257275088548364400416034343698204186575808495617
Q = 2^96
K = 71481461184103493011754997850262774630243430958
rate = floor(K / D)
Z = floor(v * rate / 2^64)
n = floor(Z / Q)
L = Q
for j in 0, 8, 16, ..., 88:
    k = (Z >> j) & 255
    C = ceil(Q * 2^(-k * 2^j / Q))
    L = ceil(L * C / Q)
C_whole = Q >> min(n, 96)
L = ceil(L * C_whole / Q)
threshold = ceil(P * (Q - L) / Q)
win = (U < threshold)
```

Here ^ denotes exponentiation. The table entries are constants evaluated before circuit compilation. K is the floor of 2^160 log₂(30/29). The first multiplication by Q is an identity, leaving twelve nontrivial rounded products. Multiply in the specified order. Changing the order can change a boundary decision. The low digit selects the column and the high digit the row. The 7-bit whole-part lookup and high-bit check implement the saturated shift without a large variable shift.

The product v × rate fits in 220 bits for an authentic rate. Both factors in a rounded product are in [1,Q], so ab − 1 fits in 192 bits. The circuit computes 1 + floor((ab − 1)/Q). The final comparison UQ < P(Q − L) uses signed carries with radix 2^85. Computing these products modulo P would give the wrong comparison.

## Approximation and splitting

The exponent truncation error t − Z/Q is nonnegative and below 2/Q. One unit comes from rate and the other from dropping the low 64 product bits. The magnitude of the derivative of 2^(−t) is at most ln 2 for t ≥ 0. Thirteen factors and twelve rounded products each add less than 1/Q to the loss. Previous errors cannot grow under multiplication by factors in [0,1]. Consequently

```text
0 ≤ ideal win probability − (1 − L/Q) < B
B = (25 + 2 ln 2) / Q < 3.331 × 10^(-28)
```

For uniform integer tickets the actual winning probability is threshold/P. This adds less than 1/P to the rounded win probability. For N independent eligible notes split from one note at a common D, replacing one loss factor at a time bounds the change in probability of at least one win by (−N B − 1/P, B + N/P). This uses exact aggregation of the ideal exponential lottery. The prototype can give a small positive or negative splitting advantage. This calculation does not establish exact partition invariance or cover feedback from changing estimates.

## Reproducibility

Regenerate and compare constants with Python 3.11+.

```sh
python3 generate.py | diff - circuits/tables.circom
python3 rust_table.py | diff - rust/src/table.rs
```

vectors.py regenerates tests/vectors.json from the Python implementation. Verify packaged vectors before regenerating them. The .r1cs file digests from the tested Circom build are

```text
3bb46f198a139200e19a43ceabf55519bcf05b0a55ba2dec3a7c9155ea780625  c8.r1cs
f455ab32eaa299a62bc665fa2d45dfccdd9b3af87cb096c13e5578f92d8dd0e0  pol_c8.r1cs
```
