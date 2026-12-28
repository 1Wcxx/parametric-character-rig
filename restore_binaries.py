#!/usr/bin/env python3
"""Reconstruct binary deliverables from base64 parts in archive/.
GitHub snapshot push via this connector only accepts UTF-8 text, so the
.blend / .mp4 / .png files are stored as a zip, base64-split into parts.
Run: python3 restore_binaries.py   (from repo root)
Then open parametric_character_rig.blend in Blender 4.0.2.
"""
import base64, glob, hashlib, io, zipfile, pathlib
root = pathlib.Path(__file__).resolve().parent
parts = sorted(glob.glob(str(root / "archive" / "*.b64.part*")))
assert parts, "no archive parts found"
blob = b"".join(open(p, "rb").read() for p in parts)
raw = base64.b64decode(blob)
print("zip sha256:", hashlib.sha256(raw).hexdigest(), "bytes:", len(raw))
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    for name in z.namelist():
        out = root / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(z.read(name))
        print("restored", name, out.stat().st_size)
print("done - verify against MANIFEST.sha256")
