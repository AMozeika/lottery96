//! Experimental integer reference for the paired four-bit lottery at f = 1/30.
//! Variable-time arithmetic. Supply tickets from a separate protocol mechanism.
mod table;
use num_bigint::BigUint;
use std::num::NonZeroU64;

const SCALE: u128 = 1 << 96;

pub fn modulus() -> BigUint {
    "21888242871839275222246405745257275088548364400416034343698204186575808495617"
        .parse().unwrap()
}

/// Compute the verifier's public input from the agreed positive estimate.
pub fn rate(estimate: NonZeroU64) -> BigUint {
    let k: BigUint = "71481461184103493011754997850262774630243430958".parse().unwrap();
    k / estimate.get()
}

/// First losing canonical ticket.
pub fn threshold(estimate: NonZeroU64, value: u64) -> BigUint {
    let exponent = (rate(estimate) * value) >> 64usize;
    let mut digits = exponent.to_bytes_le();
    digits.resize(20, 0); // At most 156 bits. Bytes 12..20 hold the whole part.
    let whole = u64::from_le_bytes(digits[12..].try_into().unwrap());
    let mut loss = BigUint::from(SCALE);
    for (row, &k) in table::TABLE.iter().zip(&digits[..12]) {
        loss = (loss * row[k as usize] + (SCALE - 1)) >> 96usize;
    }
    let factor = SCALE >> whole.min(96);
    loss = (loss * factor + (SCALE - 1)) >> 96usize;
    (modulus() * (BigUint::from(SCALE) - loss) + (SCALE - 1)) >> 96usize
}

/// Returns None for a noncanonical ticket, including the modulus itself.
pub fn wins(estimate: NonZeroU64, value: u64, ticket: &BigUint) -> Option<bool> {
    if ticket >= &modulus() { return None; }
    Some(ticket < &threshold(estimate, value))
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
            assert_eq!(threshold(d, v).to_string(), case["threshold"].as_str().unwrap());
            assert_eq!(wins(d,v,&t), Some(case["win"] == 1));
        }
        assert_eq!(wins(NonZeroU64::MIN, 1, &modulus()), None);
    }
}
