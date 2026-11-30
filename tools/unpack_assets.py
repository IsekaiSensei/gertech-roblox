#!/usr/bin/env python3
"""Optional local-only decoder/encoder for an owner-held image bundle.

This repository intentionally does not store artwork, image binaries, or base64 payloads.
If an owner-held local copy of assets/encoded/MANIFEST.txt and its payloads is available,
run this script locally to restore or re-encode ignored files:

    python3 tools/unpack_assets.py          # local decode into assets/refs, assets/sheets, assets/sky
    python3 tools/unpack_assets.py --encode # local-only encode from those generated folders

The entire assets/encoded/ path is gitignored. Never commit the bundle or decoded images.
Each local file is checked against the manifest (sha256, bytes).
"""
import base64, hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENC = os.path.join(ROOT, "assets", "encoded")
SOURCES = ["assets/refs", "assets/sheets", "assets/sky", "docs/preview_iso.png"]

def files():
    for s in SOURCES:
        p = os.path.join(ROOT, s)
        if os.path.isdir(p):
            for f in sorted(os.listdir(p)):
                if f.lower().endswith((".png", ".jpg")):
                    yield os.path.join(s, f)
        elif os.path.isfile(p):
            yield s

def encode():
    lines = []
    for rel in files():
        data = open(os.path.join(ROOT, rel), "rb").read()
        out = os.path.join(ENC, rel + ".b64")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "wb").write(base64.encodebytes(data))
        lines.append(f"{hashlib.sha256(data).hexdigest()}  {len(data)}  {rel}")
    open(os.path.join(ENC, "MANIFEST.txt"), "w").write("\n".join(lines) + "\n")
    print(f"encoded {len(lines)} files")

def decode():
    ok = 0
    for line in open(os.path.join(ENC, "MANIFEST.txt")):
        if not line.strip():
            continue
        sha, size, rel = line.split(None, 2)
        rel = rel.strip()
        data = base64.decodebytes(open(os.path.join(ENC, rel + ".b64"), "rb").read())
        if hashlib.sha256(data).hexdigest() != sha or len(data) != int(size):
            sys.exit(f"checksum mismatch: {rel}")
        dst = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(data)
        ok += 1
    print(f"decoded {ok} files")

if __name__ == "__main__":
    encode() if "--encode" in sys.argv else decode()
