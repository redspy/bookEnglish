"""Downloads the voice of the Android app and packs it into one library: fetch.py CACHE_DIR OUT.aar

The library holds sherpa-onnx (Apache 2.0) for 64-bit ARM and the Supertonic 3 model (OpenRAIL-M).
Both are too large for the repository; their checksums are fixed here."""
import hashlib, os, sys, tarfile, urllib.request, zipfile

BASE = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
LIB = ("v2.0.4/sherpa-onnx-static-link-onnxruntime-2.0.4.aar", "0a8a733aeec4da28f0a22375606ee1c7d8b9c7125babd707a9a0d4e3a3975087")
MODEL = ("tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2", "82fa96f91c4ef8abaae3a14a3f4153facf88bed821d1f7331cec2700f432c427")


def fetch(cache, name, want):
    path = os.path.join(cache, os.path.basename(name))
    if not os.path.exists(path):
        print("downloading", name)
        urllib.request.urlretrieve(BASE + name, path + ".part")
        os.replace(path + ".part", path)
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != want:
            sys.exit(f"{path}: wrong checksum, delete it and try again")
    return path


cache, out = sys.argv[1:]
if not os.path.exists(out):
    os.makedirs(cache, exist_ok=True)
    lib, model = fetch(cache, *LIB), fetch(cache, *MODEL)
    with zipfile.ZipFile(lib) as z, tarfile.open(model) as t, zipfile.ZipFile(out + ".part", "w", zipfile.ZIP_DEFLATED, compresslevel=1) as o:
        for n in z.namelist():
            if not n.endswith("/") and (not n.startswith("jni/") or n.startswith("jni/arm64-v8a/")):
                o.writestr(n, z.read(n))
        for m in t:
            name = os.path.basename(m.name)
            if m.isfile() and (name.endswith((".onnx", ".bin")) or name == "tts.json"):
                o.writestr("assets/voice/" + name, t.extractfile(m).read())
        o.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), "LICENSE-model.txt"), "assets/voice/LICENSE-model.txt")
    os.replace(out + ".part", out)
