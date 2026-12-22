# Integer specification

Inputs are f = a/b with integers 0 < a < b < 2³², 1 ≤ D < 2⁶⁴ and 0 ≤ v < 2⁶⁴. The default f is 1/30. Use canonical integer tickets 0 ≤ U < P. Protocol eligibility rules may further restrict values. Reject invalid encodings before field conversion.

```text
P = 21888242871839275222246405745257275088548364400416034343698204186575808495617
Q = 2^96
K = floor(2^160 log₂(b/(b-a)))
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

Here ^ denotes exponentiation. The table entries are constants evaluated before circuit compilation. For 1/30, K = 71481461184103493011754997850262774630243430958. The first multiplication by Q is an identity, leaving twelve nontrivial rounded products. Multiply in the specified order. Changing the order can change a boundary decision. The low digit selects the column and the high digit the row. The 7-bit whole-part lookup and high-bit check implement the saturated shift without a large variable shift.

## Deriving the public coefficient

The verifier computes K from the agreed fraction and rate from K and D. The proof binds only rate. A verifier must reject an inconsistent rate. Equivalent ratios give the same K. The fraction is never converted to a binary floating-point input.

The Python reference uses outward decimal bounds for both logarithms and their ratio. Rust normalizes b/(b−a) to [1,2) by removing a power of two. It extracts 160 binary digits of the remaining logarithm. At each step square the enclosing interval. If the squared interval is below 2 the next digit is zero. If it is at least 2 the digit is one and both endpoints are divided by 2. Round the new bounds outwards. Retry at higher precision if the bounds disagree about a digit.

A rational number with a dyadic base-two logarithm must be an integer power of two, by unique factorization. Those cases are handled exactly in Python and normalize to exactly one in Rust. For every other input the finitely many digit comparisons have nonzero margins, so increasing precision eventually resolves them.

## Width and saturation

Since b/(b−a) ≤ b < 2³², its logarithm is below 32. Hence K < 2¹⁶⁵, rate ≤ K and v × rate < 2²²⁹ < P. The largest fraction (2³²−2)/(2³²−1) at D=1 and v=2⁶⁴−1 actually needs 229 bits. Nine extra product bits add nine Boolean constraints. The whole part can occupy 69 bits. Rust caps it at 96 before conversion to a machine integer. Circom reads seven bits and forces the whole factor to 1 if any higher bit is set. Both implement the same saturated shift. No lookup tables depend on f.

For the legacy 1/30 build, v × rate fits in 220 bits. Both factors in a rounded product are in [1,Q], so ab − 1 fits in 192 bits. The circuit computes 1 + floor((ab − 1)/Q). The final comparison UQ < P(Q − L) uses signed carries with radix 2^85. Computing these products modulo P would give the wrong comparison.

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

vectors.py regenerates tests/vectors.json and tests/fractions.json from the Python implementation. Verify packaged vectors before regenerating them. The configurable Circom 2.2.3 --O2 R1CS digests are

```text
f98ed8d795c32a58c2337fbf833f149b426ffad58e728c4ca5465eebd34c9227  c8.r1cs
59fb977bcbde26f215137f2307bba89218e17e3dab744a32822d55cd121eeb0b  pol_c8.r1cs
```

The original 220-bit build (prepare.py --legacy) has these digests

```text
3bb46f198a139200e19a43ceabf55519bcf05b0a55ba2dec3a7c9155ea780625  c8.r1cs
f455ab32eaa299a62bc665fa2d45dfccdd9b3af87cb096c13e5578f92d8dd0e0  pol_c8.r1cs
```
