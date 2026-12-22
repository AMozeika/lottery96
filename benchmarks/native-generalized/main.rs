use std::ffi::{CStr, CString, c_char, c_void};
#[repr(C)]
struct Input {
    dat: *const u8,
    size: usize,
    json: *const c_char,
}
#[repr(C)]
struct Output {
    data: *mut u8,
    size: usize,
}
#[repr(C)]
struct Status {
    code: i32,
    msg: [u8; 256],
}
type Generate = unsafe extern "C" fn(*const Input, *mut Output) -> Status;
unsafe extern "C" {
    fn dlopen(name: *const c_char, flags: i32) -> *mut c_void;
    fn dlsym(handle: *mut c_void, name: *const c_char) -> *mut c_void;
    fn dlerror() -> *const c_char;
    fn free(ptr: *mut c_void);
}
struct Native {
    generate: Generate,
    dat: Vec<u8>,
    input: serde_json::Value,
}
impl Native {
    fn new(n: &str) -> Self {
        let path = CString::new(format!("./{n}.dylib")).unwrap();
        // macOS RTLD_NOW | RTLD_LOCAL | RTLD_FIRST. Libraries stay loaded.
        let generate = unsafe {
            let handle = dlopen(path.as_ptr(), 2 | 4 | 256);
            assert!(!handle.is_null(), "{:?}", CStr::from_ptr(dlerror()));
            let f = dlsym(handle, c"pol_generate_witness".as_ptr());
            assert!(!f.is_null(), "{:?}", CStr::from_ptr(dlerror()));
            std::mem::transmute::<*mut c_void, Generate>(f)
        };
        let dat = fs::read(format!("wg_{n}/{n}.dat")).unwrap();
        let input = serde_json::from_slice(
            &fs::read(if n == "pol" {
                "keys/input.json"
            } else {
                "keys/exp.json"
            })
            .unwrap(),
        )
        .unwrap();
        Self {
            generate,
            dat,
            input,
        }
    }
    fn witness(&self) -> Vec<u8> {
        let json = CString::new(serde_json::to_string(&self.input).unwrap()).unwrap();
        let input = Input {
            dat: self.dat.as_ptr(),
            size: self.dat.len(),
            json: json.as_ptr(),
        };
        let mut out = Output {
            data: std::ptr::null_mut(),
            size: 0,
        };
        // Logos allocates a malloc buffer. Match the node's copy then free.
        unsafe {
            let st = (self.generate)(&input, &mut out);
            assert_eq!(st.code, 0, "{}", String::from_utf8_lossy(&st.msg));
            assert!(!out.data.is_null() && out.size > 0);
            let w = std::slice::from_raw_parts(out.data, out.size).to_vec();
            free(out.data.cast());
            w
        }
    }
}
use lb_circuits_prover::{Prover, Rapidsnark};
use lb_groth16::*;
use std::{fs, hint::black_box, time::Instant};

struct Case {
    native: Native,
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
        native: Native::new(name),
        key: fs::read(format!("keys/{name}.zkey")).unwrap(),
        witness: fs::read(format!("{name}.wtns")).unwrap(),
    }
}

fn main() {
    let cases = [load("pol"), load("pol_c8"), load("pol_general")];
    println!("round,name,witness_ms,prove_ms,encoding_ms,total_ms,verify_ms");
    for i in -2i32..60 {
        let mut outputs = None;
        let orders = [[0,1,2],[1,2,0],[2,0,1],[2,1,0],[1,0,2],[0,2,1]];
        for j in orders[i.rem_euclid(6) as usize] {
            let c = &cases[j];
            let start = Instant::now();
            let witness = c.native.witness();
            let witness_ms = start.elapsed().as_secs_f64() * 1000.;
            let result = Rapidsnark::prove(&c.key, &witness).unwrap();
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
            assert!(witness == c.witness, "witness mismatch {}", c.name);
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
            inputs[0] += Fr::from(1u64);
            assert!(!groth16_verify(&c.vk, &expanded, &inputs).unwrap());
            if i >= 0 {
                println!(
                    "{i},{},{witness_ms},{},{},{encoded},{full}",
                    c.name,
                    raw - witness_ms,
                    encoded - raw
                );
            } else {
                eprintln!(
                    "warmup {} witness {witness_ms} ms total {encoded} ms",
                    c.name
                );
            }
        }
    }
}
