"""Check the unpacked RapidSnark NAR hash against the pinned wrapper."""
import base64
import hashlib
import json
import os
from pathlib import Path
import struct

digest = hashlib.sha256()


def write(data):
    if isinstance(data, str):
        data = data.encode()
    digest.update(struct.pack("<Q", len(data)) + data + bytes(-len(data) % 8))


def add(path):
    write("(")
    write("type")
    if path.is_symlink():
        write("symlink")
        write("target")
        write(os.readlink(path))
    elif path.is_dir():
        write("directory")
        for child in sorted(path.iterdir()):
            for item in ("entry", "(", "name", child.name, "node"):
                write(item)
            add(child)
            write(")")
    else:
        write("regular")
        if path.stat().st_mode & 0o100:
            write("executable")
            write("")
        write("contents")
        write(path.read_bytes())
    write(")")


write("nix-archive-1")
add(Path("rapidsnark-macOS-arm64-v0.0.8"))
actual = "sha256-" + base64.b64encode(digest.digest()).decode()
pins = json.loads(Path("rs/nix-hashes.json").read_text())
if actual != pins["rapidsnark"]["0.0.8"]["aarch64-darwin"]:
    raise SystemExit("Incorrect RapidSnark archive contents")
print("RapidSnark verified", actual)
