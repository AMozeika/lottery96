# Risks of using the Taylor approximation in Cryptarchia leader election

Version 1.7.1 · 22 December 2026

## Executive summary

**The same amount of stake can give a participant different chances of winning a slot depending on how they divide it among notes.** The original Ouroboros Crypsinous security proof relies on those chances being equal. Cryptarchia therefore needs an additional security argument before we can claim the same guarantees.

### What the prototype changes

**Lottery96 now supports every coefficient representable by a proper fraction of two unsigned 32-bit integers.** In the experimental build, switching the coefficient requires updating one public input. The wider circuit adds nine constraints and 4,860 bytes to the original proving key size. Once deployed, this circuit can reuse the same keys across coefficients.

**How accurate is it?** Across ten coefficients and nine stake ratios, the largest absolute error in the probability of winning was 1.93 × 10⁻²⁸. At the smallest coefficient, a separate test showed that an extremely small positive probability can round to zero. Sections 6.8–6.9 explain the implementation and this limit.

**Does a larger coefficient take longer to prove?** All 600 measured proofs verified. With the same stake estimate across nine coefficients, median total generation took 892–941 ms and verification took 4.000–4.056 ms. There was no consistent upward trend. The tenth case used a different estimate to obtain a winning test input. Sections 7.6–7.8 distinguish the new comparisons from the original measurements.

**How does the original fixed-coefficient build compare with Taylor?** Across 60 paired rounds with a fresh native witness, median proof generation rose from 414.05 to 415.18 ms (+0.27%). Median verification fell from 1.606 to 1.498 ms (−6.74%). The proving key grew by 1.48 MiB. Sections 7.1–7.5 document these original experiments. Compare timings within each run because machine load varied between sessions.

The prototype pairs four-bit digits of a scaled exponent and uses fixed lookup tables. This reduces the lottery’s public inputs from two to one and bounds the per-note probability error before ticket discretization by 3.331 × 10⁻²⁸. Sections 6.5–6.7 quantify the effect of stake splitting. Deployment would require node integration and a consensus security analysis.

**Code and data.** [Lottery96 v0.3.0](https://github.com/AMozeika/lottery96/releases/tag/v0.3.0) includes the generalized implementation, numerical tests, native benchmarking harness, raw measurements and [analysis v1.7.0](https://github.com/AMozeika/lottery96/blob/v0.3.0/docs/README.md). This document revision adds reproduction instructions in Section 7.9. Section 7.5 retains v0.2.2 for the original experiments. For future updates, see the [repository](https://github.com/AMozeika/lottery96) or the [latest release](https://github.com/AMozeika/lottery96/releases/latest).

**How much can splitting help?** For a single 64-bit note split into any number of eligible positive integer notes, the prototype limits the increase in the probability of at least one win to less than 3.331 × 10⁻²⁸ per slot. This assumes independent uniform tickets and a common estimate. Rounding can move the probability in either direction. Proposition 1 proves the bound, and Figure 1 compares the effect with Taylor.

**What does this mean over ten years?** With the same stake estimates in both cases, the expected gain from splitting one note under the 96-bit prototype is below 1.052 × 10⁻¹⁹ winning slots. For comparison, a participant holding half of 100 million stake units would expect about 255 additional winning slots under Taylor by splitting into 100 equal notes at a fixed, accurate estimate. Section 8 gives the proof and explains when feedback from TSI requires a separate analysis.

### A separate source of bias in total stake inference

At a lottery coefficient of 1/30, truncating the inference target to 0.033 lowers the target by **48 occupied slots per 40-hour window**. Under complete observation, the continuous Taylor model then places the equilibrium **1.008% to 1.027% above true stake**, approximately, across all note distributions. Theorem 1 in Section 4 separates this effect from the smaller bias caused by the quadratic lottery. Aligning the two coefficients addresses the target discrepancy independently of the choice of lottery.

### How the lottery works

Each eligible note gets a lottery ticket. A participant wins a slot if at least one of their tickets falls below the threshold for its note. The [Ouroboros Crypsinous paper](https://eprint.iacr.org/2018/1132.pdf) uses an exponential function to set the winning probability. Cryptarchia uses a quadratic approximation to reduce the cost of checking the threshold inside a zero-knowledge circuit.

The Rust node uses this approximation to select a winning note. The Proof of Leadership (PoL) circuit checks the same rule without revealing the note’s value.

Let x denote a note’s value divided by the total stake used for the lottery, and f the target fraction of occupied slots. Cryptarchia uses an estimate of total stake. The original function and its second-order Taylor approximation are

$$
\phi_f(x)=1-(1-f)^x,\qquad
\phi_T(x)=Ax-\frac{A^2x^2}{2},\qquad A=-\log(1-f).
$$

### What are the risks?

| Risk | Consequence for the protocol |
|---|---|
| Stake splitting | Dividing a stake into smaller notes can increase the chance of winning at least once in a slot. |
| Larger notes can win less often | If the estimate is far below the true stake, increasing a note’s value can lower its winning probability. At f = 1/30, the quadratic starts decreasing at x ≈ 29.5. |
| Incorrect lottery thresholds | At f = 1/30, the quadratic becomes negative above x ≈ 59. Finite-field arithmetic can turn that negative threshold into a large positive one. RFC 608 proposes a minimum estimate to prevent this wraparound. |
| Bias in Total Stake Inference (TSI) | TSI uses the fraction of occupied slots to update the estimate. With the quadratic lottery, that fraction depends on the note distribution. With matching coefficients, the Taylor approximation pushes the equilibrium down. Truncating the target to 0.033 when the lottery uses 1/30 reverses the sign of the bias. |

### What can we claim about security?

In [Step 3 of the proof of Theorem 1](https://eprint.iacr.org/2018/1132.pdf#page=24), the authors use stake-splitting neutrality to match a participant’s leadership probability in Crypsinous with that in Ouroboros Genesis. The quadratic lottery breaks this equality. Preventing modular wraparound leaves this issue unresolved.

**This is a gap in the security argument. It does not establish that Cryptarchia is insecure.** Even if we restore the original lottery, estimating total stake changes the probability of an occupied slot over time. A security analysis must address both effects.

### Possible approaches

1. Evaluate the prototype in Section 6 for integration. The node and circuit must agree on every rounding step, and the verifier must derive the public coefficient from the agreed stake estimate.
2. Evaluate alternatives such as the rational approximation in Section 3. It preserves monotonicity but still rewards splitting.
3. Establish security guarantees directly for the implemented lottery and adaptive stake estimator.

### Article, specifications and source code

| Reference | What to check |
|---|---|
| Kerber, Kohlweiss, Kiayias and Zikas (2019), [Ouroboros Crypsinous: Privacy-Preserving Proof-of-Stake](https://eprint.iacr.org/2018/1132.pdf) | [Leadership leakage, p. 15](https://eprint.iacr.org/2018/1132.pdf#page=15), [coin-level election, p. 20](https://eprint.iacr.org/2018/1132.pdf#page=20) and [Theorem 1, Step 3, p. 24](https://eprint.iacr.org/2018/1132.pdf#page=24) |
| [Proof of Leadership specification](https://github.com/logos-co/logos-lips/blob/3015d8e0642c5b5bdf68ff6838b852e496a74bde/docs/blockchain/raw/cryptarchia-proof-of-leadership.md#lottery-approximation) | Why the circuit uses a second-order Taylor approximation |
| [Rust TSI target](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/ledger/src/cryptarchia/stake.rs#L8-L60) | How the inference update truncates the activation coefficient |
| [Rust lottery coefficients](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/zk/proofs/pol/src/lottery.rs#L130-L140) | How the node derives the two public coefficients from the stake estimate |
| [Rust leader election](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/core/src/proofs/leader_proof.rs#L282-L294) | How the node calculates the threshold and compares the ticket before proving |
| [Circom Proof of Leadership](https://github.com/logos-blockchain/logos-blockchain-circuits/blob/262aeda8a51f26fa3f32d979348183b102a3eb1d/mantle/pol_lib.circom#L106-L119) | How the proof circuit enforces the same quadratic comparison |
| [RFC 571](https://github.com/logos-co/logos-lips/pull/571) and [RFC 608](https://github.com/logos-co/logos-lips/pull/608) | Proposed minimum stake estimates to prevent threshold wraparound |

## How splitting changes the chance of winning

Suppose a single participant holds all eligible stake, the estimate is accurate and f = 1/30. Keep the total stake fixed and divide it into equal notes. Each note gets an independent ticket. The table shows the probability of **at least one win in a single slot**, before integer rounding.

| Stake distribution | Original lottery | Taylor approximation |
|---|---:|---:|
| One note | 3.333333% | 3.332689% |
| Two equal notes | 3.333333% | 3.333174% |
| Ten equal notes | 3.333333% | 3.333327% |

With ten notes instead of one, the Taylor lottery increases the participant’s winning probability by about **0.000638 percentage points**. The difference is small in this example, but it shows that the equality used in the proof fails even with an accurate estimate.

---

## 1. Where the Crypsinous proof uses the lottery function

Let f denote the target probability of an occupied slot and x the relative stake of an eligible note. The original lottery function is

$$
\phi_f(x)=1-(1-f)^x,\qquad 0<f<1.
$$

Suppose a participant divides their stake among N eligible notes with relative stakes x₁, …, xₙ. If the notes enter independent lotteries, the probability that at least one wins is

$$
1-\prod_{i=1}^{N}\bigl(1-\phi_f(x_i)\bigr)
=1-(1-f)^{\sum_{i=1}^{N}x_i}
=\phi_f\left(\sum_{i=1}^{N}x_i\right).
$$

This is the **independent aggregation property**. A participant can divide the same eligible stake among any number of notes without changing their probability of winning at least once in a slot. The expected number of winning notes can still change.

The [Ouroboros Crypsinous paper](https://eprint.iacr.org/2018/1132.pdf) uses this property in several places. Page numbers refer to the 15 May 2019 version.

| Location | Role in the argument |
|---|---|
| [Page 15](https://eprint.iacr.org/2018/1132.pdf#page=15) | The leadership leakage model uses the election probability associated with a party’s relative stake. |
| [Pages 17–20](https://eprint.iacr.org/2018/1132.pdf#page=20) | Each coin enters the lottery separately. Aggregation explains why a party’s initial winning probability agrees with Ouroboros Genesis for the same eligible stake. |
| [Page 24, Theorem 1, Step 3](https://eprint.iacr.org/2018/1132.pdf#page=24) | The proof uses equality of leadership probabilities to connect Crypsinous leadership transactions to Genesis leadership proofs. Step 4 then draws on the Genesis security analysis. |

## 2. What changes with the quadratic lottery

The [Rust node](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/core/src/proofs/leader_proof.rs#L282-L294) and the [Proof of Leadership circuit](https://github.com/logos-blockchain/logos-blockchain-circuits/blob/262aeda8a51f26fa3f32d979348183b102a3eb1d/mantle/pol_lib.circom#L106-L119) use the same quadratic threshold. Before integer rounding and finite-field reduction, the corresponding second-order Taylor approximation is

$$
\phi_T(x)=Ax-\frac{A^2x^2}{2},\qquad A=-\log(1-f).
$$

Consider splitting one note into two positive notes with relative stakes x₁ and x₂. The gain in the probability of at least one win is

$$
\Delta_T=1-(1-\phi_T(x_1))(1-\phi_T(x_2))-\phi_T(x_1+x_2).
$$

Expanding gives

$$
\Delta_T=\frac{A^3}{2}x_1x_2(x_1+x_2)-\frac{A^4}{4}x_1^2x_2^2.
$$

This quantity is strictly positive whenever both notes have positive stake and A(x₁ + x₂) ≤ 2. Thus the same total stake can yield different leadership probabilities even where the quadratic gives valid probabilities.

**The equality used in Step 3 of Theorem 1 therefore fails in general.** A valid proof of leadership establishes that a note passed the implemented threshold. It does not establish that this threshold reproduces the Crypsinous election distribution.

## 3. Would the rational approximation restore the property?

The proposed rational alternative is

$$
\phi_R(x)=1-\frac{1}{1+Ax+A^2x^2/2}.
$$

| Property for real-valued functions | Exponential | Quadratic | Rational |
|---|---|---|---|
| Valid probability for every nonnegative stake ratio | Yes | No | Yes |
| Increasing over the entire nonnegative domain | Yes | No | Yes |
| Independent aggregation | Yes | No | No |
| Splitting can increase the probability of at least one win | No | Yes | Yes |

The rational function stays increasing and bounded even when the estimate severely understates total stake. It also reduces the splitting advantage within the quadratic’s valid range. Neither improvement restores the equality required by the original proof.

Likewise, the estimate floor proposed in [RFC 608](https://github.com/logos-co/logos-lips/pull/608) addresses the quadratic threshold’s zero crossing. The splitting advantage remains even below that crossing.

## 4. What changes when TSI estimates total stake

Suppose we restore the exact exponential lottery. Let Wℓ be the total eligible stake in epoch ℓ and Dℓ the estimate used by all participants. For independent elections, the probability of at least one winning note in a slot is

$$
p_\ell=1-\prod_i\left(1-\phi_f\left(\frac{w_i}{D_\ell}\right)\right)
=1-(1-f)^{W_\ell/D_\ell}.
$$

The result is independent of the stake partition. However, it equals f only when the estimate equals the true eligible stake. Underestimation increases slot occupancy and overestimation decreases it.

Under complete observation, our tracking analysis gives a way to quantify this effect. Whenever the relative estimation error is at most ε < 1,

$$
1-(1-f)^{1/(1+\epsilon)}
\leq p_\ell\leq
1-(1-f)^{1/(1-\epsilon)}.
$$

These bounds describe total occupancy. A consensus security argument must also account for which parties win, how honest and adversarial stake are distributed, and how the observations used for future estimates depend on protocol behaviour.

**Theorem 5.6 of the TSI manuscript gives a finite-horizon tracking and election-count guarantee under idealized assumptions.** Its numerical 95% guarantee cannot be interpreted as a 95% probability of consensus security.

### 4.1. Why the lottery coefficient and the inference target matter separately

In a 40-hour observation window with 144,000 one-second slots, a target of 1/30 corresponds to **4,800 occupied slots**. A target of 0.033 corresponds to **4,752**. If the lottery produces more occupied slots than TSI targets, the mean-field update raises the estimate. A higher estimate reduces each note’s chance of winning on the branch studied below.

The [Rust TSI calculation](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/ledger/src/cryptarchia/stake.rs#L8-L60) truncates the activation coefficient after multiplying by 1,000. The [epoch update](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/ledger/src/cryptarchia/mod.rs#L284-L295) uses that precision. At a configured coefficient of 1/30, this produces an effective TSI target of 33/1,000. The analysis below isolates this discrepancy by holding both coefficients constant.

Let the lottery coefficient be f_L and the inference target be f_T. Define

$$
A=-\ln(1-f_L),\qquad B=-\ln(1-f_T),\qquad \kappa=\frac{A}{B}.
$$

Here B denotes the transformed TSI target throughout Section 4. The rounding bound in Section 6 uses a separate local definition of B.

Let W be the fixed total eligible stake. For the exact exponential lottery, the expected fraction of occupied slots at estimate D is

$$
p_E(D)=1-\exp(-AW/D).
$$

Setting this probability equal to the inference target gives the exponential equilibrium

$$
p_E(D_E)=f_T
\quad\Longleftrightarrow\quad
\frac{AW}{D_E}=B
\quad\Longleftrightarrow\quad
D_E=\kappa W.
$$

Thus even an exact exponential lottery gives a relative equilibrium bias of κ − 1 if the coefficients differ. The next result separates this effect from the contribution of the Taylor approximation.

### 4.2. Theorem 1. Equilibrium bias for different lottery and inference coefficients

Assume 0 < f_L < 1 and 0 < f_T ≤ 1/2. Let N positive note values remain fixed. Write

$$
W=\sum_{i=1}^{N}w_i,\qquad
\alpha_i=\frac{w_i}{W},\qquad
M_3=\sum_{i=1}^{N}\alpha_i^3.
$$

The concentration measure M₃ is 1 for a single note and 1/N² for N equal notes. It measures concentration across notes, even if one participant owns several of them.

Assume independent note lotteries within each slot and complete observation of occupied slots. Use the continuous quadratic lottery, with no additional integer rounding, modular reduction or binding floor or cap on D. The mean-field update with positive gain h and its slot occupancy probability are

$$
D_{\ell+1}=D_\ell[1+h(p_T(D_\ell)-f_T)],
$$

$$
p_T(D)=1-\prod_{i=1}^{N}
\left(1-\frac{Aw_i}{D}+\frac{A^2w_i^2}{2D^2}\right).
$$

Only the positive fixed-point equation matters here. Scaling h by a positive constant, as in an update based on the relative occupancy error, leaves that equation unchanged.

Define

$$
r_0=1-\sqrt{1-2f_T},\qquad
c_1=\frac{B^2}{6},\qquad
c_2=1-\frac{B}{r_0}.
$$

**Existence and location.** On the branch D ≥ AW, the mean-field update has exactly one equilibrium D∗. It satisfies

$$
\frac{A}{r_0}W\leq D_*<D_E=\frac{A}{B}W.
$$

**Taylor contribution.** The relative downward shift from the exponential equilibrium satisfies

$$
\boxed{c_1 M_3\leq b_T:=\frac{D_E-D_*}{D_E}\leq c_2 M_3.}
$$

**Total signed bias.** Positive values indicate overestimation of W. The bias decomposes exactly as

$$
\frac{D_*-W}{W}=\underbrace{\kappa-1}_{\text{coefficient mismatch}}
-\underbrace{\kappa b_T}_{\text{Taylor contribution}}.
$$

Consequently,

$$
\boxed{
\kappa-1-\kappa c_2M_3
\leq\frac{D_*-W}{W}
\leq\kappa-1-\kappa c_1M_3.}
$$

**Sharpness.** Both constants are optimal over all finite positive note distributions in the continuous model. One note attains the upper bound on the Taylor contribution. Increasingly many equal notes approach the lower constant in the ratio of that contribution to M₃.

### 4.3. Detailed proof

**Step 1. Transform the equilibrium equation.** Since h and D are positive, the update fixes D precisely when the occupancy probability equals f_T. Introduce

$$
r=\frac{AW}{D},\qquad
F(x)=-\ln(1-x+x^2/2),\qquad
H(r)=\sum_{i=1}^{N}F(r\alpha_i).
$$

The region D ≥ AW corresponds to 0 < r ≤ 1. The probability of an empty slot at equilibrium is

$$
\prod_{i=1}^{N}\left(1-r_*\alpha_i+\frac{r_*^2\alpha_i^2}{2}\right)=1-f_T.
$$

Every factor is positive because 1 − x + x²/2 = [1 + (1 − x)²]/2. Taking negative logarithms gives

$$
H(r_*)=B,\qquad D_*=\frac{AW}{r_*}.
$$

The transformed equation depends on the inference target and the note shares. The lottery coefficient enters when we convert back to D.

**Step 2. Locate the unique solution.** Differentiation gives

$$
F'(x)=\frac{1-x}{1-x+x^2/2},\qquad
F''(x)=\frac{-x+x^2/2}{(1-x+x^2/2)^2}.
$$

Thus F is strictly increasing and strictly concave on [0, 1]. Its derivative is positive up to 1, where it vanishes. Since F(0) = 0 and F′(0) = 1, strict concavity places F below its tangent at zero for x > 0. Hence

$$
H(r)<\sum_i r\alpha_i=r.
$$

For the other direction, concavity applied between 0 and r gives

$$
F(r\alpha_i)\geq\alpha_iF(r)+(1-\alpha_i)F(0)=\alpha_iF(r).
$$

Summing and using the fact that the shares add to one yields

$$
F(r)\leq H(r)<r,\qquad 0<r\leq1.
$$

The solution of F(r₀) = B in [0, 1] solves r₀ − r₀²/2 = f_T. The smaller quadratic root is r₀ = 1 − √(1 − 2f_T), which belongs to (0, 1] under the assumed target range. Since B = F(r₀) < r₀, we may evaluate H at both B and r₀. We obtain

$$
H(B)<B=F(r_0)\leq H(r_0).
$$

Continuity and strict increase of H give exactly one root in (0, 1], with B < r∗ ≤ r₀. Substituting into D∗ = AW/r∗ reverses the order of the endpoints and proves the claimed location.

**Step 3. Factor the error exactly.** Define R(x) = x − F(x). Since R(0) = 0,

$$
R'(x)=1-F'(x)=\frac{x^2}{2(1-x+x^2/2)},
\qquad
R(x)=\frac12\int_0^x\frac{t^2}{1-t+t^2/2}\,dt.
$$

Substituting t = xu gives the exact factorization

$$
R(x)=x^3 K(x),\qquad
K(x)=\frac12\int_0^1\frac{u^2}{1-xu+x^2u^2/2}\,du.
$$

In particular K(0) = 1/6. The denominator is at least 1/2 on the unit square, so the integrand and its derivative in x are continuous there. Differentiating under the integral gives

$$
K'(x)=\frac12\int_0^1
\frac{u^3(1-xu)}{(1-xu+x^2u^2/2)^2}\,du>0
\qquad(0\leq x\leq1).
$$

The integrand is positive for 0 < u < 1. Consequently,

$$
\frac16\leq K(r_*\alpha_i)\leq K(r_0)
=\frac{r_0-F(r_0)}{r_0^3}=\frac{r_0-B}{r_0^3}.
$$

**Step 4. Bound the Taylor contribution.** Substituting F(x) = x − R(x) into the transformed equilibrium equation gives

$$
B=\sum_i [r_*\alpha_i-R(r_*\alpha_i)]
=r_*-\sum_i R(r_*\alpha_i).
$$

Divide the resulting expression for r∗ − B by r∗. Using the two equilibrium formulas gives

$$
\begin{aligned}
b_T&=1-\frac{D_*}{D_E}=1-\frac{B}{r_*}\\
&=\frac{1}{r_*}\sum_i R(r_*\alpha_i)
=r_*^2\sum_i\alpha_i^3 K(r_*\alpha_i).
\end{aligned}
$$

This identity explains why the third power of the note shares appears. Applying the bounds on K and B < r∗ ≤ r₀ yields

$$
\frac{B^2}{6}M_3
\leq b_T
\leq r_0^2\frac{r_0-B}{r_0^3}M_3
=\left(1-\frac{B}{r_0}\right)M_3.
$$

**Step 5. Convert to bias relative to true stake.** Add and subtract D_E in the numerator.

$$
\frac{D_*-W}{W}
=\frac{D_E-W}{W}-\frac{D_E}{W}\frac{D_E-D_*}{D_E}
=\kappa-1-\kappa b_T.
$$

Since κ > 0, multiplying the bounds on b_T by −κ reverses the inequalities. Adding κ − 1 gives the stated two-sided bound.

**Step 6. Prove sharpness.** With one note, H = F and M₃ = 1. Hence r∗ = r₀ and b_T = c₂ exactly. No smaller upper constant can work for all partitions.

For N equal notes write r_N for the transformed equilibrium. Then M₃ = 1/N² and Step 4 gives

$$
0<1-\frac{B}{r_N}\leq\frac{c_2}{N^2},
\qquad
\frac{b_T}{M_3}=r_N^2 K(r_N/N).
$$

The first inequality forces r_N to converge to B. Since r_N/N tends to zero and K is continuous, the ratio on the right tends to B²K(0) = B²/6. No larger lower constant can work uniformly. The affine identity in Step 5 transfers this sharpness to the signed bias bounds. ∎

### 4.4. When does the estimate cross the true stake?

If the two coefficients agree, κ = 1 and Theorem 1 reduces to

$$
c_1 M_3\leq\frac{W-D_*}{W}\leq c_2 M_3.
$$

Every finite positive note distribution gives an underestimate in this case. If the inference target exceeds the lottery coefficient, both contributions push the estimate down.

When the target is lower than the lottery coefficient, the two effects oppose each other. For A ≤ 1, the true stake W lies on the branch studied above. Occupancy decreases as D increases there. At D = W the one-note Taylor probability is the smallest possible occupancy, and the ideal exponential value is the limiting upper value.

$$
\phi_T(1)=A-A^2/2\leq p_T(W)<f_L.
$$

This follows from Step 2 by setting r = A and using the increasing function 1 − exp(−H). Comparing the target with these endpoints gives the direction of the bias.

| Inference target | Mean-field equilibrium for A ≤ 1 |
|---|---|
| f_T ≥ f_L | Below W for every finite partition |
| φ_T(1) < f_T < f_L | Can fall on either side of W, depending on the partition |
| f_T = φ_T(1) | Equal to W for one note and above W for multiple positive notes |
| f_T < φ_T(1) | Above W for every partition |

### 4.5. Numerical results for a lottery coefficient of 1/30 and a TSI target of 0.033

At these settings, φ_T(1) ≈ 0.0333268941 exceeds the inference target of 0.033. The equilibrium therefore **overestimates total stake for every note distribution**. With the exact exponential lottery the mismatch alone would give a bias of +1.02741714%. The Taylor contribution partially offsets that increase.

| Quantity | Value |
|---|---:|
| A | 0.03390155168 |
| B | 0.03355678353 |
| κ | 1.01027417144 |
| r₀ | 0.03356324573 |
| c₁ | 0.00018767629 |
| c₂ | 0.00019253809 |

With no information about note concentration, the location bound in Theorem 1 gives

$$
\frac{A}{r_0}-1\leq\frac{D_*-W}{W}<\frac{A}{B}-1.
$$

Expressed as percentages and rounded outwards, this becomes

$$
\boxed{1.0079655\%\leq\frac{D_*-W}{W}<1.0274172\%.}
$$

For W = 100,000,000 stake units, this places the equilibrium between approximately 101,007,966 and 101,027,417 units. The lower endpoint corresponds to one note. The upper endpoint is approached as the stake is divided among increasingly many equal notes.

**How the note distribution changes the result.** The table reports signed relative bias as a percentage of W. The lower and upper columns use the concentration bounds in Theorem 1, rounded outwards. The middle result comes from solving the occupancy equation directly, rounded to the nearest displayed unit.

| Relative note values | M₃ | Lower bound | Direct solution | Upper bound |
|---|---:|---:|---:|---:|
| One note | 1 | +1.00796551% | +1.00796552% | +1.00845670% |
| 70% and 30% | 0.37 | +1.02022004% | +1.02028123% | +1.02040178% |
| 70% and 30% finely divided | 0.343 | +1.02074523% | +1.02079718% | +1.02091371% |
| Two equal notes | 0.25 | +1.02255423% | +1.02261652% | +1.02267704% |
| Ten equal notes | 0.01 | +1.02722262% | +1.02722706% | +1.02722754% |
| 100 equal notes | 0.0001 | +1.02741519% | +1.02741525% | +1.02741525% |

In the finely divided limit one note holds 70% of W and the remaining 30% is split into increasingly many equal notes. Its contribution to M₃ tends to zero. The limiting equilibrium solves

$$
\left(1-0.7r_*+\frac{(0.7r_*)^2}{2}\right)e^{-0.3r_*}=1-f_T.
$$

**Practical implication.** The target discrepancy amounts to 48 slots per 40-hour window. At the true estimate D = W, the largest reduction in expected occupancy caused by the continuous Taylor approximation over the same window is only

$$
144{,}000\,[f_L-\phi_T(1)]\approx0.9273\text{ slots}.
$$

Preserving 1/30 as a rational target would remove the mismatch at these settings. With matching coefficients, the Taylor contribution would still cause an underestimate of at most 0.019657% of W. Adopting the 96-bit prototype alone would leave the target mismatch in place.

**Scope.** These bounds concern the location of a deterministic equilibrium. They do not prove convergence, bound instantaneous stochastic tracking error or include the other rounding operations in the Rust update. The gain and observation length affect the dynamics and sampling noise, but neither changes the fixed-point equation under the stated assumptions.

## 5. Why numerical accuracy alone is insufficient

For fixed f and a fixed stake partition, the quadratic splitting advantage does not decrease as the cryptographic security parameter grows. A small numerical error therefore cannot automatically be treated as negligible in a cryptographic proof.

There are two possible approaches. One is to bound the difference between the implemented and ideal election processes over all relevant lottery checks. The other is to prove consensus security directly for the modified election probabilities, with an explicit allowance for the deviation. The second approach may tolerate a small fixed error if the proof establishes sufficient security margins.

## 6. A 96-bit exponential lottery using paired four-bit digits

The prototype moves all dependence on the epoch’s stake estimate into **one public integer**. The circuit can then use the same lookup tables in every epoch. The 96 bits specify the number of fractional bits in the calculation. The note value remains a private 64-bit integer.

### 6.1. What the verifier computes for the original coefficient

Let v be the note value and D the stake estimate for the epoch, with 0 ≤ v < 2⁶⁴ and 1 ≤ D < 2⁶⁴. For f = 1/30, rewrite the probability of losing as a power of two.

$$
1-\phi_f(v/D)=(29/30)^{v/D}=2^{-t},
\qquad t=\frac{v}{D}\log_2(30/29).
$$

Define a constant K once. The verifier then needs one integer division per estimate to compute the public input R.

$$
K=\left\lfloor 2^{160}\log_2(30/29)\right\rfloor,
\qquad R=\left\lfloor K/D\right\rfloor.
$$

For this choice of f, K is `71481461184103493011754997850262774630243430958`. Taking the floor before dividing by a positive integer D gives the same R as rounding down after division.

**The verifier must derive R from the protocol’s agreed D or check it independently.** The proof checks a ticket against the supplied R. It cannot establish on its own that R corresponds to the correct epoch estimate.

### 6.2. What the node and circuit compute

Set Q = 2⁹⁶. Both implementations must use the same integer operations and rounding order.

1. **Scale the exponent.** Compute Z = ⌊vR / 2⁶⁴⌋. Then Z/Q approximates t from below. At f = 1/30 the product vR fits in 220 bits. Section 6.8 derives the width for the full coefficient range.
2. **Read twelve table entries.** Split the 96 fractional bits of Z/Q into 24 four-bit digits. Pair adjacent digits. One digit selects a row and the other a column of a fixed 16 × 16 table for that position. Each pair represents an eight-bit value k from 0 to 255.
3. **Combine the factors.** Start with the least significant pair’s factor, multiply by the remaining eleven factors in order, then by the whole-part factor. Round up after each multiplication. This gives twelve fixed-point multiplications.
4. **Compare the ticket.** Use the resulting integer loss L to decide whether the note wins.

For a pair starting at bit position j = 0, 8, …, 88, the stored factor and the whole-part factor are

$$
C_{j,k}=\left\lceil Q\,2^{-k2^j/Q}\right\rceil,
\qquad C_{\mathrm{whole}}=\max(1,\lfloor Q/2^n\rfloor),
\qquad n=\lfloor Z/Q\rfloor.
$$

The whole-part factor equals 1 for n ≥ 96. Each multiplication of two scaled factors a and b returns

$$
\left\lceil\frac{ab}{Q}\right\rceil
=1+\left\lfloor\frac{ab-1}{Q}\right\rfloor.
$$

Since both factors lie between 1 and Q, the integer ab − 1 fits in 192 bits. The final winning threshold and the strict comparison for a ticket U in the range 0 ≤ U < P, where P is the BN254 scalar field modulus, are

$$
\widehat{\phi}(v/D)=1-\frac{L}{Q},
\qquad UQ<P(Q-L).
$$

The circuit compares these products as integers using several limbs. Reducing the products modulo P would change the comparison.

### 6.3. Why pair the digits?

An earlier design split the note value itself into 16 four-bit digits. Each position needed 15 nontrivial coefficients that changed with D, giving 240 public inputs for the lottery alone. Splitting the **scaled exponent** makes the tables independent of D. Pairing the digits halves the number of rounded multiplications compared with processing the 24 fractional digits individually.

| Circuit | Lottery inputs | Lottery constraints | Full PoL inputs | Full PoL constraints |
|---|---:|---:|---:|---:|
| Taylor baseline | 2 | 1,300 | 8 | 50,663 |
| Four-bit digits of the note value | 240 | 4,263 | 246 | 53,626 |
| Four-bit digits of the scaled exponent | 1 | 6,346 | 7 | 55,709 |
| **Paired four-bit digits of the scaled exponent** | **1** | **4,222** | **7** | **53,585** |

Counts come from the compiled constraint systems. Public input counts exclude two public outputs in each full circuit. The paired version adds 2,922 constraints to the Taylor PoL circuit, an increase of 5.77%.

### 6.4. How much can rounding change an election?

The exponent calculation loses less than 1/Q from rounding R and less than 1/Q from truncating the product. Since the absolute derivative of the losing probability is at most ln 2 for nonnegative t, this changes the probability by less than 2 ln 2 / Q. Each of the thirteen factors and twelve rounded multiplications contributes less than 1/Q. Multiplication by a factor in [0, 1] cannot amplify an earlier error.

Rounding the exponent down and the losses up gives a one-sided bound before ticket discretization.

$$
0\leq \phi_f(v/D)-\widehat{\phi}(v/D)
<\frac{25+2\ln 2}{2^{96}}
<3.331\times10^{-28}.
$$

With a uniform integer ticket, the strict comparison adds less than 1/P in absolute probability error. Write η = (25 + 2 ln 2) / 2⁹⁶ + 1/P. For N independent note tickets at a fixed estimate, the probability of at least one win differs from the ideal exponential result by at most Nη. To see this, replace one losing probability at a time in the product in Section 1. Each replacement changes the product by at most η because all other factors are at most one.

Two partitions of the same stake into N and M notes therefore differ in their chances of at least one win by at most (N + M)η. This bounds the effect of splitting for one slot under the stated assumptions. Exact aggregation and the security of an adaptive sequence of elections remain separate questions.

### 6.5. How much can a participant gain by splitting one note?

Fix the estimate D for one slot. Suppose a participant replaces one note of value v with N eligible notes of positive integer values that sum to v. Let g(w) denote the winning probability of a note of value w at this estimate. For independent tickets, define the **stake-splitting advantage** as the change in the probability of at least one win.

$$
\Delta_N(g)=
\left[1-\prod_{i=1}^{N}\bigl(1-g(v_i)\bigr)\right]-g(v),
\qquad \sum_{i=1}^{N}v_i=v.
$$

A positive value means the split helps. A negative value means it hurts. This comparison concerns the chance of winning at least once, even if several notes win in the same slot. Section 1 gives zero for every partition under the exact exponential lottery.

**Taylor approximation.** For N equal notes, let x = v/D and y = Ax. Before integer rounding, the probability of at least one win under the quadratic rule is

$$
P_N^{(T)}=1-\left(1-\frac{y}{N}+\frac{y^2}{2N^2}\right)^N.
$$

For fixed N and small y, expanding the power and subtracting the single-note probability gives

$$
\Delta_N^{(T)}=\frac{y^3}{6}\left(1-\frac{1}{N^2}\right)+O(y^4).
$$

The leading term is positive for N > 1. In the continuous model, the probability tends to the ideal exponential value as N grows, since the probability of losing all N lotteries tends to exp(−y). Integer-valued notes impose a finite limit on N.

**Proposition 1. Stake-splitting advantage for the 96-bit paired four-bit lottery**

Assume f = 1/30, a common integer estimate 1 ≤ D < 2⁶⁴, a single note of integer value 1 ≤ v < 2⁶⁴ and any partition as above. Assume independent uniform integer tickets from 0 to P − 1, where P is the BN254 scalar field modulus. Use the rounding order and strict comparison in Section 6.2. Define

$$
B=\frac{25+2\ln 2}{2^{96}}.
$$

Then the implemented stake-splitting advantage satisfies

$$
\boxed{-NB-\frac{1}{P}<\Delta_N< B+\frac{N}{P}.}
$$

In particular, **the gain from splitting one note is less than 3.331 × 10⁻²⁸ per slot**, even for unequal notes. The bound on a possible loss grows with N.

**Proof.** Write p(w) for the ideal probability, h(w) for the rounded threshold before ticket discretization and g(w) for the implemented probability. Section 6.4 gives

$$
0\leq p(w)-h(w)<B.
$$

The ticket wins precisely when U < P h(w). Exactly ⌈P h(w)⌉ integer tickets satisfy this strict inequality, including when P h(w) is an integer. Therefore

$$
g(w)=\frac{\lceil P h(w)\rceil}{P},
\qquad 0\leq g(w)-h(w)<\frac{1}{P}.
$$

Combining the two inequalities gives the signed error for a single note.

$$
-B<g(w)-p(w)<\frac{1}{P}.
$$

Now replace the ideal probabilities in the product one at a time. Let Sⱼ be the probability of at least one win when the first j notes use the implemented probabilities and the remaining notes use the ideal probabilities. Only the jth factor changes at step j, so

$$
S_j-S_{j-1}=
\bigl(g(v_j)-p(v_j)\bigr)
\prod_{i<j}(1-g(v_i))
\prod_{i>j}(1-p(v_i)).
$$

Both products lie in [0, 1], with an empty product equal to one. Each change thus lies strictly between −B and 1/P. Summing the N changes and using the exact aggregation identity S₀ = p(v) yields

$$
-NB<S_N-p(v)<\frac{N}{P}.
$$

Finally, subtract the error of the original unsplit note. Since

$$
\Delta_N=\bigl(S_N-p(v)\bigr)-\bigl(g(v)-p(v)\bigr),
$$

the lower bound follows by subtracting 1/P from −NB, and the upper bound by subtracting −B from N/P. Positive integer note values imply N ≤ v ≤ 2⁶⁴ − 1, so N/P < 8.43 × 10⁻⁵⁸. Substituting this into the upper bound proves the numerical claim. ∎

**Why the bound is asymmetric.** Rounding the losses upward can make the original note miss the ideal winning probability by almost B. Splitting can recover at most that shortfall plus the small ticket-rounding contribution from each new note. In the opposite direction, each new note can incur its own shortfall. Comparing two arbitrary partitions still requires accounting for both partitions as in Section 6.4.

### 6.6. Numerical comparison at an accurate estimate

Take v = D = 100,000,000 and f = 1/30. The ideal probability is 1/30 for every partition. We used the [integer Taylor coefficients from the Logos node](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/zk/proofs/pol/src/lottery.rs#L130-L164) and the paired four-bit threshold from Section 6.2. We calculated the probabilities directly with 110 decimal digits of working precision. Ordinary floating-point subtraction would hide the small differences in the last column.

Each row uses equal notes. The probability columns are percentages. The two Δ columns give **absolute probability changes** from one note under the same rule.

| Notes | Taylor win probability | 96-bit win probability | Taylor Δ | 96-bit Δ |
|---:|---:|---:|---:|---:|
| 1 | 3.33268941% | 3.33333333% | 0 | 0 |
| 2 | 3.33317439% | 3.33333333% | +4.850 × 10⁻⁶ | −1.248 × 10⁻²⁸ |
| 5 | 3.33330810% | 3.33333333% | +6.187 × 10⁻⁶ | −6.432 × 10⁻²⁸ |
| 10 | 3.33332704% | 3.33333333% | +6.376 × 10⁻⁶ | −1.633 × 10⁻²⁷ |
| 100 | 3.33333327% | 3.33333333% | +6.439 × 10⁻⁶ | −1.575 × 10⁻²⁶ |
| 1,000 | 3.33333333% | 3.33333333% | +6.439 × 10⁻⁶ | −1.709 × 10⁻²⁵ |
| 100,000,000 | 3.33333333% | 3.33333333% | +6.439 × 10⁻⁶ | −1.425 × 10⁻²⁰ |

![Change in the probability of at least one win per slot as the number of notes increases from 1 to 100. Taylor gives a gain, while the 96-bit lottery gives a tiny loss in this example.](assets/stake-splitting-v1.7.1.png)

*Figure 1. Effect of dividing 100,000,000 stake units among 1 to 100 notes at D = 100,000,000 and f = 1/30. Each dot compares a partition with the original single note. When equal division is impossible, note values differ by at most one unit. The left panel uses units of 10⁻⁶ and the right panel uses 10⁻²⁶. The vertical scales differ by a factor of 10²⁰.*

For 100 notes, Taylor increases the winning probability by about 6.439 × 10⁻⁶. The prototype decreases it by about 1.575 × 10⁻²⁶. Even splitting into 100 million unit notes in this mathematical example gives a loss of only 1.425 × 10⁻²⁰. Whether that many notes would be eligible in a deployed protocol depends on its rules.

### 6.7. Can rounding ever make splitting profitable?

**Yes.** The sign in the right panel of Figure 1 depends on the note values and the estimate. For example, take D = 934,466,094,201,709 and split a note of value 298,531,015,962,598 into two notes of 149,265,507,981,299 each.

| Lottery | Change in probability of at least one win |
|---|---:|
| Exact exponential | 0 |
| Taylor implementation | +1.586 × 10⁻⁷ |
| 96-bit paired four-bit implementation | +7.771 × 10⁻³⁰ |

We checked the sign using integer arithmetic. If H(w) is the number of winning tickets for a note of value w, the numerator of the two-note advantage is

$$
P^2\Delta_2=P\bigl(P-H(2w)\bigr)-\bigl(P-H(w)\bigr)^2.
$$

For the prototype this integer is positive. Thus even a two-way equal split can increase the chance of winning. Proposition 1 limits the size of that increase for one slot. A consensus analysis must still address repeated elections, changes in D and the joint distribution of honest and adversarial wins.

### 6.8. Generalizing Lottery96 to configurable coefficients

The original implementation fixes f = 1/30. The generalized implementation accepts a Logos `ProperU32Fraction` with numerator a and denominator b satisfying 0 < a < b < 2³². Write M = 2³² − 1. The endpoints are 1/M and (M−1)/M. Zero and one are excluded.

The key observation is that the tables in Section 6.2 depend on the bits of the exponent. Changing f changes how we compute the exponent, while the same tables still evaluate the losing probability.

$$
1-\phi_f(v/D)=2^{-t},\qquad
t=\frac{v}{D}\log_2\!\left(\frac{b}{b-a}\right).
$$

**At configuration time**, compute the integer constant

$$
K_f=\left\lfloor 2^{160}\log_2\!\left(\frac{b}{b-a}\right)\right\rfloor.
$$

**For each estimate D**, derive the public input R. For each note, use its private value v to form the scaled exponent Z.

$$
R=\left\lfloor\frac{K_f}{D}\right\rfloor,\qquad
Z=\left\lfloor\frac{vR}{2^{64}}\right\rfloor.
$$

The Rust implementation extracts the logarithm’s binary digits by repeated squaring with integer lower and upper bounds. It increases precision if the bounds disagree about a digit. The Python reference independently brackets the logarithm using decimal arithmetic and handles exact powers of two separately. Equivalent fractions yield the same constant. This avoids making a floating-point rounding decision part of consensus.

**What must the verifier check?** The proof binds the election to R. The verifier must derive R from the agreed fraction and epoch estimate, or reject a supplied value that differs. The proof alone cannot identify which pair of f and D produced R.

**Why nine additional constraints?** Since b/(b−a) ≤ b < 2³², its base-two logarithm is less than 32. Therefore

$$
K_f<2^{165},\qquad R\leq K_f,\qquad vR<2^{229}<P.
$$

The largest coefficient at D = 1 and v = 2⁶⁴ − 1 requires all 229 bits. The extra nine bits each require a Boolean constraint. The fractional precision remains 96 bits. The integer part of Z/Q may occupy 69 bits, so the implementation caps the shift at 96 before narrowing it to a machine integer. This gives the whole-part factor in Section 6.2 even for extreme estimates.

| Property | Original Lottery96 | Generalized Lottery96 |
|---|---:|---:|
| Product width | 220 bits | 229 bits |
| Standalone lottery constraints | 4,222 | 4,231 |
| Full Proof of Leadership constraints | 53,585 | 53,594 |
| Full circuit public inputs / outputs | 7 / 2 | 7 / 2 |
| Proving key in bytes | 32,064,594 | 32,069,454 |

The full circuit grows by 0.0168%. Migrating to the wider circuit requires a new proving and verification key pair. Subsequent coefficient changes within this build reuse those keys.

**Does the error analysis change?** For every supported f, rounding R and truncating vR still contribute less than 2/Q in total to the exponent error. The table factors and multiplication order are unchanged. The proof in Section 6.4 therefore gives the same absolute error bound. At a common f and D the ideal losing probabilities still multiply to the ideal loss for the combined stake. Consequently the argument of Proposition 1 also applies to the wider build under the same ticket and partition assumptions.

### 6.9. Numerical correctness across ten coefficients

The [numerical test suite](https://github.com/AMozeika/lottery96/tree/v0.3.0/benchmarks/accuracy-ten) includes the input vectors and results. Section 7.9 explains how to rerun it.

We fixed D = 100,000,000 and tested each coefficient at nine exact ratios x = v/D.

$$
x\in\{10^{-6},10^{-3},0.01,0.1,0.5,1,2,10,100\}.
$$

For uniform canonical tickets the implemented probability p is the first losing ticket divided by P. This includes the final integer threshold rounding. We compared it with the ideal probability at 110 and 160 decimal digits of precision. The references agreed to within 10⁻¹⁰⁰ in absolute probability. We used the following errors.

$$
e_{\rm abs}=\left|p-\phi_f(x)\right|,\qquad
e_{\rm rel}=\frac{e_{\rm abs}}{\phi_f(x)}.
$$

Each column reports its maximum over the nine ratios. Relative errors are expressed as fractions. Here and in Section 7.7, M = 4,294,967,295.

| Coefficient f | Maximum absolute error | Maximum relative error |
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

The largest absolute error occurred at f = 1/100 and x = 0.1. It was below the Section 6.4 bound even before adding the ticket correction of less than 1/P. The largest relative error on this grid occurred at f = 1/M and x = 10⁻⁶.

**Where can a positive chance disappear?** In a separate boundary test with f = 1/M, v = 1 and D = 2⁶⁴ − 1, the ideal win probability was about 1.26218 × 10⁻²⁹. The implemented threshold was zero. This chance is close to one unit of the fixed-point scale, 2⁻⁹⁶. The absolute error remains within the bound, but the relative error is 100%. A protocol requiring every eligible note to have a positive chance must address this case explicitly.

**What happens when a note is split?** For each of the 90 grid points we divided the note into N = 2, 10 and 100 equal integer notes. With independent tickets and a common estimate, write p(v) for the implemented probability at fixed f and D. We evaluated

$$
\Delta_N=1-\bigl(1-p(v/N)\bigr)^N-p(v).
$$

Across 270 comparisons the signed change ranged from approximately −2.0013 × 10⁻²⁶ to +1.2622 × 10⁻²⁹ per slot. The largest loss occurred for 100 notes at f = 1/100 and x = 0.5. The largest gain occurred for two notes at f = 9/10 and x = 100. Rounding can affect either side of the comparison.

**Do the implementations agree?** The Rust and Python rates and thresholds matched in all 400 cases, including extreme estimates and split note sizes. For each threshold we tested the first losing ticket and, when positive, its predecessor. All 769 standalone Circom decisions agreed with Rust. Circom received the externally derived rate.

A separate Rust sweep covered 300,170 distinct inputs. Among 300,140 comparisons of consecutive sampled note values at fixed f and D, there were 28,297 ties and no decreases. These tests provide evidence for the sampled inputs. They do not prove monotonicity over the entire integer domain.

## 7. Native Proof of Leadership benchmarks

### 7.1. How long does it take to generate a proof from a fresh witness?

A witness contains the private and intermediate values needed to prove that the note satisfies the circuit. We timed the path from in-memory inputs through native witness generation, RapidSnark proving and proof encoding. **Median total generation time was 414.05 ms for Taylor and 415.18 ms for the exponential prototype.** Verification was timed separately.

| Stage | Taylor | Paired four-bit exponential | Change in median |
|---|---:|---:|---:|
| Native witness generation | 12.79 ms | 13.97 ms | +9.28% |
| RapidSnark proving | 401.49 ms | 400.10 ms | −0.35% |
| Proof encoding and public signal conversion | 0.0152 ms | 0.0147 ms | −3.56% |
| **Total proof generation** | **414.05 ms** | **415.18 ms** | **+0.27%** |
| Verification including decompression | 1.606 ms | 1.498 ms | −6.74% |

The witness took about 1.19 ms longer by comparison of medians. It accounted for roughly 3% of total generation time in each circuit. The prover dominated both runs. We timed the total directly, so the component medians need not sum to the total median.

**How consistent was the difference?** The middle 50% of total generation times ranged from 399.69 to 464.71 ms for Taylor and from 400.34 to 462.65 ms for the exponential prototype. The prototype took longer in 33 of 60 pairs. The median within-pair increase was 2.07 ms. The difference between the two sample medians was 1.13 ms. Both are small compared with the variation across runs. We retained all measured rounds, including peaks of 887 ms and 1,356 ms respectively.

Verification was faster for the prototype in 45 of 60 pairs. One fewer public input may contribute to this result. The experiment also changed the input values and verification key, so it cannot isolate that effect.

### 7.2. What changes if the witness is already available?

An earlier native run used the same test keys and precomputed witnesses. This isolated the cost of the proof and verification backends. The proving-key sizes apply to both experiments.

| Measure | Taylor | Paired four-bit exponential | Change |
|---|---:|---:|---:|
| Proving key on disk | 29.10 MiB | 30.58 MiB | +5.09% |
| RapidSnark proving | 363.61 ms | 367.76 ms | +1.14% |
| Proving including encoding | 363.62 ms | 367.77 ms | +1.14% |
| Verification including decompression | 1.534 ms | 1.407 ms | −8.25% |
| Verification of an expanded proof | 1.361 ms | 1.246 ms | −8.48% |

The prototype verified faster in 53 of 60 pairs in this run. Both experiments show similar generation costs for the two circuits. **Compare columns within each experiment.** Subtracting these proving times from the totals in Section 7.1 would overstate witness cost because the prover itself ran at different speeds in the two sessions.

### 7.3. What we measured and checked

- **Machine and build.** Apple M2, Rust 1.100.0 release build, Circom 2.2.3 with `--O2`, full PoL circuit with Merkle depth 40, Groth16 over BN254 and RapidSnark 0.0.8. The C++ witness generators used `--no_asm` and were compiled with Zig C++ at `-O3`.
- **Test case.** Both circuits used the same synthetic winning note with v = 50,000,000, D = 100,000,000 and f = 1/30. The two test proving keys were 30,511,138 and 32,064,594 bytes. They are experimental keys.
- **Timing.** Each experiment used 60 paired rounds with alternating order after warm-up. The precomputed experiment used five runs of twelve pairs. The fresh-witness experiment used one run of sixty pairs. Each verification timing averaged ten individual checks of the same proof.
- **Correctness.** All 120 measured proofs in each experiment verified, and changing a public output caused rejection. The two public outputs agreed across circuits. Each native witness matched its own circuit’s WebAssembly reference byte for byte. A common winning note tests the proof path without establishing agreement of the two lottery rules on other tickets.
- **Scope.** The harness used the Logos backends with separate native libraries and a Rust adapter for the two input layouts. The fresh-witness timer included JSON serialization, witness computation, buffer copying, proving and encoding. It excluded wallet and chain data preparation, deriving lottery coefficients, disk access, key preparation and networking. These measurements cover a single fixture on one machine.

### 7.4. Implementation references

| Source | Role |
|---|---|
| [Lottery96 v0.3.0](https://github.com/AMozeika/lottery96/releases/tag/v0.3.0) and [benchmark guide](https://github.com/AMozeika/lottery96/blob/v0.3.0/benchmarks/README.md) | Configurable circuit, accuracy tests and native experiments in Sections 6.8–6.9 and 7.6–7.8 |
| [Logos PoL entry points](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/zk/proofs/pol/src/lib.rs) | Witness generation, proving, compression and verification in the node |
| [Native witness adapter](https://github.com/logos-blockchain/logos-blockchain-circuits/blob/d10d512253fe7d6a00d5eaeebb6d5d53d6542f63/src/pol/ffi.cpp) | In-memory C++ entry point used in the fresh-witness experiment |
| [Rust prover wrapper](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/zk/circuits/prover/src/rapidsnark.rs) and [RapidSnark binding](https://github.com/logos-blockchain/logos-blockchain-rust-rapidsnark/tree/e91187f8ccb5bbfc7bb00dac88169112428da78f) | Proving from a key and witness in memory |
| [Logos Groth16 verifier](https://github.com/logos-blockchain/logos-blockchain/blob/e9ae6bd29be85409346574e378d35a2765d52518/zk/groth16/src/verifier.rs) | Verification with a prepared key |

The Logos links document the baseline and the shared backends. Lottery96 implements the experimental change to the lottery circuit separately.

### 7.5. How to reproduce the original native benchmarks

For the configurable v0.3.0 experiments, go directly to Section 7.9. To reproduce the historical tables in Sections 7.1 and 7.2, start with [Lottery96 v0.2.2](https://github.com/AMozeika/lottery96/releases/tag/v0.2.2). Download and extract the [source ZIP](https://github.com/AMozeika/lottery96/archive/refs/tags/v0.2.2.zip), then open a terminal in the extracted folder containing `benchmarks/`. Run the following commands from that folder.

**Check the published numbers on any platform.** With Python 3.11 or later, run

```sh
python3 benchmarks/native/report.py --replay
```

This command recalculates the summaries from the [published measurements](https://github.com/AMozeika/lottery96/tree/v0.2.2/benchmarks) without generating new proofs. It checks 120 measurements for each experiment. A successful run prints “matches published data” for `summary.csv`, `precomputed-runs.csv` and `precomputed.csv`. The tables in Sections 7.1 and 7.2 show rounded values.

**Generate new proofs and measure their performance on Apple Silicon.** The [native harness](https://github.com/AMozeika/lottery96/blob/v0.2.2/benchmarks/native/README.md) targets macOS arm64. The original measurements used an Apple M2, Rust and Cargo 1.100.0, Zig 0.14.1, Node.js 24.24.0, Python 3.11 and Homebrew GMP headers. See the linked instructions for prerequisites and the GMP include path. Allow several GB of free space and several hours for the first setup.

```sh
build=$(mktemp -d)/lottery96
echo "$build"
bash benchmarks/native/setup.sh "$build" &&
  bash benchmarks/native/run.sh "$build" results
```

Save the printed build path. The setup script downloads and checks the pinned dependencies, builds both circuits and generates local test keys. **Use these keys only for benchmarking.** The run script compares Taylor (`pol`) and Lottery96 (`pol_c8`) on the same synthetic winning note. It runs 60 pairs with fresh witnesses and five sets of 12 pairs with precomputed witnesses. The harness checks the witnesses, proof verification and rejection of a modified public output as described in Section 7.3.

**Read the results.** In the `results/` folder under the printed build path, use the following files.

| Experiment | Raw measurements | Summary | Compare with |
|---|---|---|---|
| Fresh witnesses | `wruns.csv` | `summary.csv` | Section 7.1 |
| Precomputed witnesses | `precomputed-runs.csv` | `precomputed.csv` | Section 7.2 |

For example, compare the two medians in the `total_ms` row of `summary.csv` with 414.05 ms and 415.18 ms in Section 7.1. A new run can give different times because CPU load, temperature and software versions affect both circuits. Compare the two circuits within the same run and keep `toolchain.txt` and `artifacts.sha256` with the measurements.

To repeat the experiment with the same keys, close other intensive applications and run the following command in the same terminal. The new measurements go into a separate `repeat/` folder.

```sh
bash benchmarks/native/run.sh "$build" repeat
```

### 7.6. Comparing Taylor and both Lottery96 builds at f = 1/30

To isolate the cost of the wider product, we reran all three implementations in the same session on an Apple M2. Each used a synthetic winning note worth 50,000,000 at D = 100,000,000. We balanced the order across 60 rounds per implementation. The last row comes from a second experiment using precomputed witnesses. All 360 measured proofs verified across the two experiments.

| Median time in milliseconds | Taylor | Original Lottery96 | Generalized Lottery96 |
|---|---:|---:|---:|
| Native witness | 27.02 | 28.43 | 28.59 |
| Prover alone after a fresh witness | 778.39 | 784.17 | 770.83 |
| Total generation including encoding | 805.97 | 813.68 | 799.03 |
| Verification including decompression | 4.274 | 3.950 | 3.950 |
| Prover alone with a precomputed witness | 774.30 | 766.70 | 795.99 |

The generalized build had a 1.80% lower median total time than the original Lottery96 build in the fresh-witness run. With a precomputed witness its median proving time was 3.82% higher. The ordering reversed, so these measurements do not establish a consistent speed advantage. The key size increase of 4,860 bytes (0.0152%) is independent of timing variability.

### 7.7. Does native performance depend on the coefficient?

We used the same depth-40 Proof of Leadership circuit and the same key pair for all ten coefficients. The synthetic note was worth 50,000,000 throughout. We selected slot 292 using the protocol’s ticket calculation for the test note. Nine coefficients produced valid wins at the same D = 100,000,000.

**Why is the first row different?** At f = 1/M and v/D = 0.5, the chance of winning is about 1.16 × 10⁻¹⁰ per slot. To produce a valid proof with the same note and slot, we deliberately set D = 23 for this case. This is a stress test of an extreme underestimate. Only the remaining nine rows hold D fixed.

All times are medians in milliseconds over 60 measured rounds per coefficient. Total generation includes witness generation, proving and encoding. Verification is separate. Each column has its own median, so component medians need not sum to the total.

| Coefficient f | Estimate D | Witness | Prover alone | Total generation | Verification |
|---|---:|---:|---:|---:|---:|
| 1/M | 23 | 30.005 | 906.675 | 937.883 | 4.027 |
| 1/1000 | 100,000,000 | 29.087 | 861.645 | 891.649 | 4.000 |
| 1/100 | 100,000,000 | 29.908 | 889.934 | 918.054 | 4.041 |
| 1/30 | 100,000,000 | 29.675 | 903.436 | 935.760 | 4.025 |
| 1/20 | 100,000,000 | 31.091 | 905.027 | 941.144 | 4.035 |
| 1/10 | 100,000,000 | 29.986 | 866.396 | 898.444 | 4.056 |
| 1/2 | 100,000,000 | 31.010 | 903.250 | 934.189 | 4.041 |
| 9/10 | 100,000,000 | 30.532 | 892.225 | 922.016 | 4.027 |
| 99/100 | 100,000,000 | 29.627 | 877.037 | 907.186 | 4.020 |
| (M−1)/M | 100,000,000 | 30.694 | 884.246 | 917.185 | 4.025 |

**How large is the variation?** Across the nine fixed-estimate cases, median witness time ranged from 29.09 to 31.09 ms, prover time from 861.65 to 905.03 ms, total generation from 891.65 to 941.14 ms and verification from 4.000 to 4.056 ms. The middle 50% of timings overlapped across all nine coefficients for each phase. We found no consistent increase as f rose.

To reduce the influence of fluctuations in machine load, we also divided each timing by the median of the nine fixed-estimate timings for that phase in the same round. Across those nine coefficients, the median percentage deviations for total generation ranged from −1.48% to +2.17%. The experiment cannot rule out smaller effects or establish constant execution time.

### 7.8. What the generalized benchmarks cover

The tests used an Apple M2, native arm64 Rust 1.100.0 in release mode, Circom 2.2.3 with O2 optimization, native C++ witness generation and the Logos Rust proving and verification interfaces with RapidSnark 0.0.8. The three-way comparison and ten-coefficient sweep were separate sessions. Differences between their absolute timings at f = 1/30 should not be attributed to the circuit.

- **Run order.** Two warmup rounds preceded the 60 measured rounds. Each coefficient appeared in each position six times. We retained all measured timings, including spikes.
- **Witness and proof.** The witness timer includes input serialization, native execution and copying the result. The prover timer covers the RapidSnark call alone. Total generation also includes proof conversion, compression and public input conversion.
- **Verification.** Each reported sample averages ten verification calls for the same proof, including decompression with a prepared verification key. The 60 proofs per coefficient are the measurement units.
- **Correctness.** All 600 measured proofs verified. Each native witness matched its Circom WebAssembly reference byte for byte. The harness checked the public rate, compared the two outputs across cases and required rejection after modifying a public output.
- **Scope.** The timers exclude rate derivation, slot selection, wallet scanning, key loading and setup. These experiments measure the cost of proving and verifying a winning note. They do not measure throughput of a running node or establish consensus security.

### 7.9. Reproducing the generalized Lottery96 results with v0.3.0

Download the [v0.3.0 source ZIP](https://github.com/AMozeika/lottery96/archive/refs/tags/v0.3.0.zip) and extract it, or use the Git commands below. The release points to [commit 4ab4f77](https://github.com/AMozeika/lottery96/commit/4ab4f7769def2792d4260d4ac29e101ee6673b4f). Run each experiment from the v0.3.0 directory containing `prepare.py` and `benchmarks/`. The three procedures are independent.

```sh
git clone --branch v0.3.0 --depth 1 https://github.com/AMozeika/lottery96.git lottery96-0.3.0
cd lottery96-0.3.0
```

| Goal | Requirements | Expected output |
|---|---|---|
| A. Check the published benchmark tables | Python 3.11 or later | Recalculated medians, quartiles and timing chart |
| B. Repeat the numerical tests | Python, Git, Rust and Cargo, Node.js, Circom and Bash | Probability errors, splitting results and Circom decisions |
| C. Measure new proofs | Apple Silicon Mac with the native toolchain | Fresh timing samples and verification checks |

**A. Recalculate the published benchmark tables**

This is the quickest way to check the numbers in Sections 7.6 and 7.7. The scripts read the saved timing samples, check the round order and component sums, and rewrite the summary files in the checkout. No proof keys or native build are needed.

```sh
python3 benchmarks/native-generalized/summarize.py
python3 benchmarks/native-ten/summarize.py
python3 benchmarks/native-ten/compare.py
```

Compare [the three-way summary](https://github.com/AMozeika/lottery96/blob/v0.3.0/benchmarks/native-generalized/summary.csv) with Section 7.6 and [the ten-coefficient summary](https://github.com/AMozeika/lottery96/blob/v0.3.0/benchmarks/native-ten/summary.csv) with Section 7.7. Open `benchmarks/native-ten/comparison.html` locally to inspect the medians and interquartile ranges. For example, the ten-coefficient run at f = 1/30 gives 935.760 ms for total generation and 4.025 ms for verification.

**B. Repeat the numerical correctness tests**

Use Python 3.11 or later, Rust with Cargo, Node.js 24, Circom 2.2.3, Git and Bash. Start with a clean checkout so the directories `upstream/`, `circomlib/` and `build/` are available. The first two commands check the Python and Rust implementations. The remaining commands pin both circuit dependencies, compile the standalone generalized lottery and run the [ten-coefficient suite](https://github.com/AMozeika/lottery96/blob/v0.3.0/benchmarks/accuracy-ten/README.md).

```sh
python3 test_reference.py
cargo test --locked --manifest-path rust/Cargo.toml
git clone https://github.com/logos-blockchain/logos-blockchain-circuits.git upstream
git -C upstream checkout --detach d10d512253fe7d6a00d5eaeebb6d5d53d6542f63
git clone https://github.com/iden3/circomlib.git circomlib
git -C circomlib checkout --detach 35e54ea21da3e8762557234298dbb553c175ea8d
python3 prepare.py upstream circomlib build
(cd build && circom mantle/c8.circom --O2 --wasm --r1cs)
bash benchmarks/accuracy-ten/run.sh build
```

The runner prints the temporary output directory and compares the regenerated CSVs and ticket vectors byte for byte with the release. Expect 90 probability comparisons, 270 equal-split cases, 300,140 sampled monotonicity comparisons with no decreases, and the final message `400 cases, 769 Circom boundary checks passed`. See [summary.csv](https://github.com/AMozeika/lottery96/blob/v0.3.0/benchmarks/accuracy-ten/summary.csv) for the main grid and [other.csv](https://github.com/AMozeika/lottery96/blob/v0.3.0/benchmarks/accuracy-ten/other.csv) for the additional cases, including the zero-threshold example.

To check the full Proof of Leadership witness as well, run these two commands after the standalone build.

```sh
(cd build && circom mantle/pol_c8.circom --O2 --wasm --r1cs)
node check.cjs build
```

**C. Generate and time fresh native proofs**

The [native prerequisites](https://github.com/AMozeika/lottery96/blob/v0.3.0/benchmarks/native/README.md) target macOS arm64. The measurements used an Apple M2, Rust and Cargo 1.100.0, Zig 0.14.1, Node.js 24.24.0, Python 3.11 and Homebrew GMP headers. Set `GMP_INCLUDE` to the directory containing `gmp.h` if it is outside `/opt/homebrew/opt/gmp/include`. Allow several GB of disk space and several hours for the first setup.

Run the commands in order in the same terminal. Save the printed path. The second build reuses files from the first, so keep both directories in place. The scripts download pinned dependencies and generate fresh local test keys. **Never deploy these keys.**

```sh
build_root=$(mktemp -d)
echo "$build_root"
bash benchmarks/native/setup.sh "$build_root/base" &&
  bash benchmarks/native-generalized/reproduce.sh "$PWD" "$build_root/base" "$build_root/generalized" &&
  bash benchmarks/native-ten/repeat.sh "$build_root/generalized"
```

The first step builds the Taylor and original Lottery96 baselines. The second adds the generalized circuit and runs the three-way comparison. The third reuses the generalized keys for all ten coefficients. The new files appear under the printed build path.

| Experiment | Measured proofs | Output directory | Files to inspect |
|---|---:|---|---|
| [Three implementations at f = 1/30](https://github.com/AMozeika/lottery96/blob/v0.3.0/benchmarks/native-generalized/METHOD.md) | 360 | `generalized/results/` | `summary.csv`, `wruns.csv`, `runs1.csv` through `runs5.csv` |
| [Ten coefficients](https://github.com/AMozeika/lottery96/blob/v0.3.0/benchmarks/native-ten/METHOD.md) | 600 | `generalized/ten/` | `config.csv`, `runs.csv`, `summary.csv`, `dispersion.csv`, `normalized.csv` |

Expect timing differences across machines and sessions. Compare implementations within the same run. For the coefficient comparison, use the nine rows with D = 100,000,000. The smallest coefficient uses D = 23 and should be reported separately as a stress test.

## 8. What can a participant gain by splitting stake over several years?

A participant who wins regularly will almost certainly win at least once over ten years, whether they split their stake or keep one note. For that participant, the more informative question is **how many additional slots they can expect to win**. We count each slot once, even when several of the participant’s notes win in it.

### 8.1. Expected number of slots won

**Proposition 2. Cumulative advantage from splitting a single note**

Consider S slots. Compare one eligible 64-bit note with a fixed partition of its value into N positive integer notes. Assume the conditions of Proposition 1 in every slot, including f = 1/30 and independent uniform tickets within a slot. Both cases use the same prescribed sequence of admissible estimates. The estimate can change from slot to slot.

Write K with subscript 1 for the number of slots won with the original note and subscript N for the count with the split notes. Using B and the field modulus P from Proposition 1, the difference in expected counts satisfies

$$
-S\left(NB+\frac{1}{P}\right)
<\mathbb E[K_N]-\mathbb E[K_1]
<S\left(B+\frac{N}{P}\right).
$$

Since N ≤ 2⁶⁴ − 1, a uniform bound on the possible increase is

$$
\mathbb E[K_N]-\mathbb E[K_1]<S\epsilon_{\mathrm{split}},
\qquad
\epsilon_{\mathrm{split}}=B+\frac{2^{64}-1}{P},
\qquad B=\frac{25+2\ln 2}{2^{96}}.
$$

**Proof.** For each slot s, define two indicators, one for each partition. Each indicator is one if the participant wins that slot and zero otherwise. Write their winning probabilities as

$$
p_s=\Pr(X_{1,s}=1),\qquad q_s=\Pr(X_{N,s}=1).
$$

Each indicator has expectation equal to its winning probability. By linearity of expectation,

$$
\begin{aligned}
\mathbb E[K_N]-\mathbb E[K_1]
&=\mathbb E\left[\sum_{s=1}^{S}X_{N,s}\right]
-\mathbb E\left[\sum_{s=1}^{S}X_{1,s}\right]\\
&=\sum_{s=1}^{S}(q_s-p_s).
\end{aligned}
$$

Proposition 1 applies at the common estimate in slot s, so

$$
-NB-\frac{1}{P}<q_s-p_s<B+\frac{N}{P}.
$$

Summing the lower and upper bounds over all S slots gives the first result. Substituting the largest possible N into the upper bound gives the second. ∎

**Independence between slots is unnecessary for the expected count.** The proof only uses the marginal probabilities in each slot. It also works for a shared random estimate if the single-slot bounds hold conditionally on the common information available before each election. Taking expectations of those conditional bounds gives the same conclusion.

### 8.2. Probability of winning at least once over the horizon

For this comparison assume independent elections across slots within each case and a prescribed common estimate sequence. Use subscripts 1 and N for the respective probabilities of winning at least once over the S slots. Multiplying the probabilities of losing every slot gives

$$
F_1=1-\prod_{s=1}^{S}(1-p_s),
\qquad F_N=1-\prod_{s=1}^{S}(1-q_s).
$$

Replace the unsplit probabilities with the split probabilities one slot at a time, as in Proposition 1. This gives

$$
F_N-F_1=\sum_{s=1}^{S}(q_s-p_s)
\prod_{j<s}(1-q_j)\prod_{j>s}(1-p_j)
\leq S\epsilon_{\mathrm{split}}.
$$

Every product lies in [0, 1]. A positive contribution is at most the single-slot upper bound, and a negative one can only reduce the sum.

When the probabilities are constant and splitting gives a positive per-slot advantage Δ = q − p, we can sharpen this result. Every factor in the products is at most 1 − p, and there are S − 1 factors in each term. Hence

$$
F_N-F_1=(1-p)^S-(1-p-\Delta)^S
\leq S\Delta(1-p)^{S-1}.
$$

For fixed p > 0, the upper bound tends to zero as the horizon grows. In contrast, the expected number of additional slots won grows as SΔ. These quantities answer different questions.

### 8.3. Bounds over 1, 2, 5 and 10 years

We use one-second slots and 365.25 days per year, giving 31,557,600 slots per year. Elections occur throughout each 60-hour epoch, including the 20 hours outside the 40-hour TSI observation window. We count elapsed slots directly, including any partial epoch.

The last column bounds the **increase in expected slots won** under Proposition 2. Under the additional independence assumption in Section 8.2, the same numbers also bound the **increase in the probability of at least one win** over the horizon. We round the bounds upwards to four significant figures.

| Horizon | Slots S | Upper bound on the increase |
|---|---:|---:|
| 1 year | 31,557,600 | 1.052 × 10⁻²⁰ |
| 2 years | 63,115,200 | 2.103 × 10⁻²⁰ |
| 5 years | 157,788,000 | 5.256 × 10⁻²⁰ |
| 10 years | 315,576,000 | 1.052 × 10⁻¹⁹ |

For ten years the expected gain is below **1.052 × 10⁻¹⁹ slots**. This one-sided result limits the benefit of splitting one note. A possible loss has a different bound that depends on N. The table gives no probability that the two election histories differ.

### 8.4. Comparison with Taylor for 100 equal notes

Hold D fixed at 100,000,000 throughout the experiment. Split one note into 100 equal notes and compare the participant’s expected number of winning slots with the unsplit case. We consider the full eligible stake and half of it, assuming the estimate is accurate. The second case uses the same unsplit note value as the native benchmarks in Section 7.

For each lottery and stake value we multiply the single-slot advantage calculated from the integer thresholds in Section 6 by S. Positive entries indicate additional expected slots won. Negative entries indicate a loss. These are calculated expectations, with no simulation or extrapolation from benchmark timings.

| Horizon | Taylor, 100% stake | 96-bit, 100% stake | Taylor, 50% stake | 96-bit, 50% stake |
|---|---:|---:|---:|---:|
| 1 year | +203.19 | −4.970 × 10⁻¹⁹ | +25.51 | −4.631 × 10⁻¹⁹ |
| 2 years | +406.38 | −9.940 × 10⁻¹⁹ | +51.01 | −9.262 × 10⁻¹⁹ |
| 5 years | +1,015.94 | −2.485 × 10⁻¹⁸ | +127.53 | −2.316 × 10⁻¹⁸ |
| 10 years | +2,031.88 | −4.970 × 10⁻¹⁸ | +255.06 | −4.631 × 10⁻¹⁸ |

For a participant holding half the stake, the Taylor rule gives about **255 additional winning slots over ten years** in this example. The 96-bit rule gives a loss of about 4.63 × 10⁻¹⁸ expected slots. The negative values are specific to these partitions. Section 6.7 gives an example where rounding helps the participant. Winning a slot here means obtaining at least one winning ticket. Block inclusion and rewards depend on additional protocol rules.

### 8.5. Where adaptive stake inference changes the comparison

The estimate can vary because the true stake changes or because the protocol updates its estimate. Proposition 2 remains applicable when both cases face the same estimate in each slot and the relevant single-slot assumptions hold.

A feedback loop arises if splitting changes whether a slot is occupied. A different observation can change the next estimate, which then changes the thresholds for every participant. Once the two estimates differ, Proposition 1 no longer bounds the full difference in winning probabilities.

A further analysis could couple the two protocols while their observed histories agree, bound the probability of a first difference in slot occupancy, and then quantify how the estimates evolve after that difference. This requires control of changes in both directions. The one-sided gain bound alone cannot provide a consensus security guarantee.

## 9. Questions for integration and further analysis

1. **Lottery implementation.** How should the node validate the public rate at an era transition, and should eligibility rules require a positive threshold for the smallest note? Integration would require a coordinated change to the node, public input schema and proof keys.
2. **Adaptive stake inference.** Which steps of the Genesis and Crypsinous arguments continue to hold when the effective slot activation probability depends on the history of stake estimates?
3. **Inference precision.** Can the node preserve the exact rational activation target across era changes and reproduce the equilibrium predictions of Section 4.5 in simulations?
4. **Robustness to splitting.** How often can splitting change the observed occupancy history, and how much can the resulting divergence in TSI estimates affect honest and adversarial elections?

Proposition 2.1 of the TSI manuscript explains why the exponential function is unique under exact expected occupancy across all finite stake partitions in the continuous model. A useful next step is to identify precisely where the consensus proof needs that equality and where a one-sided probability bound would suffice.
