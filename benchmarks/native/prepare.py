"""Assemble a small Rust workspace from the pinned Logos sources."""
from pathlib import Path
import re
import shutil

here = Path(__file__).resolve().parent
base = Path("base")
work = Path("work")
work.mkdir()
for path in ("zk/circuits/prover", "zk/groth16"):
    shutil.copytree(base / path, work / path)

# Keep the serde helpers consumed by Groth16, without unrelated node services.
utils = work / "utils"
(utils / "src").mkdir(parents=True)
source = (base / "utils/src/lib.rs").read_text().splitlines(True)
if not source[18].startswith("pub mod serde {") or "#[cfg(test)]" not in source[194]:
    raise ValueError("Unexpected Logos utils revision")
(utils / "src/lib.rs").write_text("".join(source[18:194]) + "\n}\n")
(utils / "Cargo.toml").write_text('''[package]
name="logos-blockchain-utils"
version="0.0.0"
edition="2024"
[dependencies]
const-hex={workspace=true, features=["alloc"]}
serde={workspace=true,features=["alloc","derive"]}
''')
manifest = (base / "Cargo.toml").read_text()
manifest = manifest[:manifest.index("[workspace]")] + '''[workspace]
resolver="3"
members=["zk/circuits/prover","zk/groth16","utils"]
[package]
name="polbench"
version="0.1.0"
edition="2024"
[dependencies]
lb-groth16.workspace=true
lb-circuits-prover.workspace=true
serde_json={workspace=true,features=["std"]}
''' + manifest[manifest.index("[workspace.dependencies]"):]
manifest = re.sub(r"^rust-rapidsnark .*$",
                  'rust-rapidsnark = { path="../rs/crates",default-features=false }',
                  manifest, flags=re.M)
(work / "Cargo.toml").write_text(manifest)
(work / "src/bin").mkdir(parents=True)
shutil.copy(here / "Cargo.lock", work)
shutil.copy(here / "main.rs", work / "src")
shutil.copy(here / "precomputed.rs", work / "src/bin")
