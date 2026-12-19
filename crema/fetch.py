"""Usage: python fetch.py CACHE_DIR OUT_DIR
Unpacks Conscrypt (Apache 2.0), which gives old Android the secure connections of today, for 32-bit ARM."""
import hashlib, os, sys, urllib.request, zipfile

URL = "https://repo1.maven.org/maven2/org/conscrypt/conscrypt-android/2.5.3/conscrypt-android-2.5.3.aar"
SHA256 = "551ae4e301c571760d1791e647db6ed1dcb10d34dcae7aa12b67f220f2ce98d1"

cache, out = sys.argv[1:]
os.makedirs(cache, exist_ok=True)
os.makedirs(out, exist_ok=True)
path = os.path.join(cache, os.path.basename(URL))
if not os.path.exists(path):
    print("downloading", URL)
    urllib.request.urlretrieve(URL, path + ".part")
    os.replace(path + ".part", path)
with open(path, "rb") as f:
    if hashlib.sha256(f.read()).hexdigest() != SHA256:
        sys.exit(f"{path}: wrong checksum, delete it and try again")
with zipfile.ZipFile(path) as z:
    for name, to in (("classes.jar", "conscrypt.jar"), ("jni/armeabi-v7a/libconscrypt_jni.so", "libconscrypt_jni.so")):
        with open(os.path.join(out, to), "wb") as f:
            f.write(z.read(name))
