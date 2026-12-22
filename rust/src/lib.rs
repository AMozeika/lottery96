//! Experimental integer reference for the paired four-bit lottery for proper u32 fractions.
//! Variable-time arithmetic. Supply tickets from a separate protocol mechanism.
mod table;
use num_bigint::BigUint;
use std::num::NonZeroU64;

const SCALE: u128 = 1 << 96;

pub fn modulus() -> BigUint {
    "21888242871839275222246405745257275088548364400416034343698204186575808495617"
        .parse()
        .unwrap()
}

/// Configuration-time constant. Construct once per agreed fraction.
#[derive(Clone, Debug)]
pub struct Lottery {
    k: BigUint,
}

// Extract the 160 fractional bits of log2(b/(b-a)) by repeated squaring.
// At each step lo/scale and hi/scale enclose the normalized argument.
// A comparison straddling 2 requires recomputation with more guard bits.
fn constant(a: u32, b: u32, precision: usize) -> Option<BigUint> {
    let n = (b / (b - a)).ilog2();
    let denom = u64::from(b - a) << n;
    let scale = BigUint::from(1u8) << precision;
    let top = &scale * b;
    let mut lo = &top / denom;
    let mut hi = (&top + (denom - 1)) / denom;
    let mut k = BigUint::from(n);
    let pivot = &scale << (precision + 1);
    for _ in 0..160 {
        let lower = &lo * &lo;
        let upper = &hi * &hi;
        let bit = if lower >= pivot {
            1usize
        } else if upper < pivot {
            0
        } else {
            return None;
        };
        k = (k << 1usize) + bit;
        let shift = precision + bit;
        lo = lower >> shift;
        hi = (upper + ((&scale << bit) - 1u8)) >> shift;
    }
    Some(k)
}

impl Lottery {
    /// Accept exactly the numerator/denominator pairs of Logos ProperU32Fraction.
    pub fn new(a: u32, b: u32) -> Option<Self> {
        if a == 0 || a >= b {
            return None;
        }
        let mut precision = 384;
        loop {
            if let Some(k) = constant(a, b, precision) {
                return Some(Self { k });
            }
            precision *= 2;
        }
    }

    /// The verifier derives this public signal from the agreed estimate.
    pub fn rate(&self, estimate: NonZeroU64) -> BigUint {
        &self.k / estimate.get()
    }

    /// First losing canonical ticket.
    pub fn threshold(&self, estimate: NonZeroU64, value: u64) -> BigUint {
        let exponent = (self.rate(estimate) * value) >> 64usize;
        // The whole part can reach 69 bits. Saturate before narrowing.
        let whole = (&exponent >> 96usize).min(BigUint::from(96u8));
        let shift = whole.to_u32_digits().first().copied().unwrap_or(0);
        let mut digits = exponent.to_bytes_le();
        digits.resize(12, 0);
        let mut loss = BigUint::from(SCALE);
        for (row, &k) in table::TABLE.iter().zip(&digits) {
            loss = (loss * row[k as usize] + (SCALE - 1)) >> 96usize;
        }
        loss = (loss * (SCALE >> shift) + (SCALE - 1)) >> 96usize;
        (modulus() * (BigUint::from(SCALE) - loss) + (SCALE - 1)) >> 96usize
    }

    pub fn wins(&self, estimate: NonZeroU64, value: u64, ticket: &BigUint) -> Option<bool> {
        if ticket >= &modulus() {
            return None;
        }
        Some(ticket < &self.threshold(estimate, value))
    }
}

// Backwards-compatible entry points for the published 1/30 lottery.
fn original() -> &'static Lottery {
    static INITIAL: std::sync::OnceLock<Lottery> = std::sync::OnceLock::new();
    INITIAL.get_or_init(|| Lottery::new(1, 30).unwrap())
}
pub fn rate(estimate: NonZeroU64) -> BigUint {
    original().rate(estimate)
}
pub fn threshold(estimate: NonZeroU64, value: u64) -> BigUint {
    original().threshold(estimate, value)
}
pub fn wins(estimate: NonZeroU64, value: u64, ticket: &BigUint) -> Option<bool> {
    original().wins(estimate, value, ticket)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn matches_vectors() {
        let cases: Vec<serde_json::Value> =
            serde_json::from_str(include_str!("../../tests/vectors.json")).unwrap();
        assert_eq!(cases.len(), 188);
        for case in cases {
            let d = case["D"].as_str().unwrap().parse().unwrap();
            let v = case["value"].as_str().unwrap().parse().unwrap();
            let t = case["ticket"].as_str().unwrap().parse().unwrap();
            assert_eq!(rate(d).to_string(), case["rate"].as_str().unwrap());
            assert_eq!(
                threshold(d, v).to_string(),
                case["threshold"].as_str().unwrap()
            );
            assert_eq!(wins(d, v, &t), Some(case["win"] == 1));
        }
        assert_eq!(wins(NonZeroU64::MIN, 1, &modulus()), None);
    }

    #[test]
    fn general_fractions() {
        for (a, b) in [(0, 1), (0, 0), (1, 0), (2, 2), (4, 3)] {
            assert!(Lottery::new(a, b).is_none());
        }
        let cases: Vec<serde_json::Value> =
            serde_json::from_str(include_str!("../../tests/fractions.json")).unwrap();
        for case in cases {
            let lottery = Lottery::new(
                case["a"].as_u64().unwrap() as u32,
                case["b"].as_u64().unwrap() as u32,
            )
            .unwrap();
            let d = case["D"].as_str().unwrap().parse().unwrap();
            let v = case["value"].as_str().unwrap().parse().unwrap();
            let cut: BigUint = case["threshold"].as_str().unwrap().parse().unwrap();
            assert_eq!(lottery.rate(d).to_string(), case["rate"].as_str().unwrap());
            assert_eq!(lottery.wins(d, v, &cut), Some(false));
            if cut != BigUint::default() {
                assert_eq!(lottery.wins(d, v, &(cut - 1u8)), Some(true));
            }
        }
    }
}
