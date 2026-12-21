#!/usr/bin/env bash
# Run from repository root with Android build-tools 35 and Java on PATH.
set -euo pipefail
src=$(realpath "$1")
out=$(realpath -m "$2")
test "$src" != "$out"
echo "2fb147512ffed0a183b999dfba638b65f7dd0f61c452b49cc9dd25df3ac7c7b2  $src" | sha256sum -c -
apksigner verify "$src"
work=$(mktemp -d "$PWD/.v40.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
unzip -q "$src" AndroidManifest.xml assets/blender_runtime.zip -d "$work"
python3 - "$work" <<'PY'
import sys
from pathlib import Path
from zipfile import ZipFile
from scripts.patch_material_ui import TARGET, patch_text
from scripts.patch_runtime import ENTRY

root = Path(sys.argv[1])
manifest = root / 'AndroidManifest.xml'
raw = manifest.read_bytes()
# Replace only complete length-prefixed UTF-16 pool strings. Preserve the
# fully qualified Java activity class and offsets in the pinned manifest.
for original, replacement in [('org.blender.blender', 'org.blender.lite040'),
                              ('Blender', 'Lite 40')]:
    def packed(s):
        return len(s).to_bytes(2, 'little') + (s + '\0').encode('utf-16le')
    if len(original) != len(replacement) or raw.count(packed(original)) != 1:
        raise ValueError(original)
    raw = raw.replace(packed(original), packed(replacement))
manifest.write_bytes(raw)
runtime = root / 'assets/blender_runtime.zip'
with ZipFile(runtime) as src, ZipFile(root / 'new.zip', 'w') as dst:
    for info in src.infolist():
        data = src.read(info)
        if info.filename == ENTRY:
            data = Path('addon/safe_edit.py').read_bytes()
        elif info.filename == TARGET:
            data = patch_text(data)
        dst.writestr(info, data)
(root / 'new.zip').replace(runtime)
PY
cp "$src" "$work/base.zip"
(
  cd "$work"
  zip -qd base.zip 'META-INF/*' AndroidManifest.xml assets/blender_runtime.zip
  zip -q0 base.zip AndroidManifest.xml assets/blender_runtime.zip
  zipalign -p -f 4 base.zip aligned.apk
  export SIGN_PASS=$(openssl rand -hex 20)
  keytool -genkeypair -alias lite40 -keystore test.p12 -storepass:env SIGN_PASS \
    -keyalg RSA -keysize 3072 -validity 3650 -dname "CN=Lite 40 Experimental"
  apksigner sign --ks test.p12 --ks-pass env:SIGN_PASS --out "$out" aligned.apk
)
apksigner verify --min-sdk-version 30 --verbose "$out"
zipalign -c -p 4 "$out"
aapt dump badging "$out" > "$work/badging"
grep -F "package: name='org.blender.lite040'" "$work/badging"
grep -F "launchable-activity: name='org.blender.blender.BlenderActivity'" "$work/badging"
grep -F "sdkVersion:'30'" "$work/badging"
ANDROID_BLENDER_MATERIAL_GUARD=1 python3 scripts/verify_runtime.py "$out" addon/safe_edit.py addon/touch_modeling.py
sha256sum "$out"
