use lb_circuits_prover::{Prover, Rapidsnark};
use lb_groth16::*;
use std::{fs, hint::black_box, time::Instant};

struct Case {
    name: &'static str,
    key: Vec<u8>,
    witness: Vec<u8>,
    vk: Groth16PreparedVerificationKey,
}

fn load(name: &'static str) -> Case {
    let v: Groth16VerificationKeyJsonDeser =
        serde_json::from_slice(&fs::read(format!("{name}.vk")).unwrap()).unwrap();
    let vk = Groth16VerificationKey::try_from(v).unwrap().into_prepared();
    Case {
        name,
        vk,
        key: fs::read(format!("keys/{name}.zkey")).unwrap(),
        witness: fs::read(format!("{name}.wtns")).unwrap(),
    }
}

fn main() {
    let cases = [load("pol"), load("pol_c8"), load("pol_general")];
    println!(
        "round,name,zkey_bytes,prove_ms,prove_with_encoding_ms,verify_with_expansion_ms,verify_only_ms"
    );
    for i in -2i32..12 {
        let mut outputs = None;
        let orders = [[0,1,2],[1,2,0],[2,0,1],[2,1,0],[1,0,2],[0,2,1]];
        for j in orders[i.rem_euclid(6) as usize] {
            let c = &cases[j];
            let start = Instant::now();
            let result = Rapidsnark::prove(&c.key, &c.witness).unwrap();
            let raw = start.elapsed().as_secs_f64() * 1000.;
            let proof_json: Groth16ProofJsonDeser = serde_json::from_str(&result.proof).unwrap();
            let proof = Groth16Proof::try_from(proof_json).unwrap();
            let compact = CompressedGroth16Proof::try_from(&proof).unwrap();
            let signals: Vec<Groth16InputDeser> =
                serde_json::from_str(&result.public_signals).unwrap();
            let mut inputs: Vec<Fr> = signals
                .into_iter()
                .map(|x| Groth16Input::try_from(x).unwrap().into_inner())
                .collect();
            let encoded = start.elapsed().as_secs_f64() * 1000.;
            assert_eq!(inputs.len(), if c.name == "pol" { 10 } else { 9 });
            if let Some(o) = outputs {
                assert_eq!(o, inputs[..2]);
            }
            outputs = Some(inputs[..2].to_vec());
            let start = Instant::now();
            for _ in 0..10 {
                let expanded = Groth16Proof::try_from(black_box(&compact)).unwrap();
                assert!(groth16_verify(&c.vk, &expanded, black_box(&inputs)).unwrap());
            }
            let full = start.elapsed().as_secs_f64() * 100.;
            let expanded = Groth16Proof::try_from(&compact).unwrap();
            let start = Instant::now();
            for _ in 0..10 {
                assert!(groth16_verify(&c.vk, black_box(&expanded), black_box(&inputs)).unwrap());
            }
            let verify = start.elapsed().as_secs_f64() * 100.;
            inputs[0] += Fr::from(1u64);
            assert!(!groth16_verify(&c.vk, &expanded, &inputs).unwrap());
            if i >= 0 {
                println!(
                    "{i},{},{},{raw},{encoded},{full},{verify}",
                    c.name,
                    c.key.len()
                );
            } else {
                eprintln!("warmup {} {raw} ms", c.name);
            }
        }
    }
}
