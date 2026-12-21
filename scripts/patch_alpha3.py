"""Apply only to the SHA-pinned Alpha 3 activity and manifest."""
from pathlib import Path
import sys
from patch_audio_launch import SUPER, CALL, METHOD

root = Path(sys.argv[1])
activity = root / 'smali/org/blender/blender/BlenderActivity.smali'
source = activity.read_text()
marker = '    invoke-direct {p0}, Lorg/blender/blender/BlenderActivity;->chooseLogPath()V'
if (source.count(SUPER) != 1 or marker not in source.split(SUPER)[0]
        or 'initSafeAudioArgs' in source or '->SOC_' in source):
    raise ValueError('Unexpected Alpha 3 startup')
activity.write_text(source.replace(SUPER, CALL + '\n' + SUPER) + '\n' + METHOD)
manifest = root / 'AndroidManifest.xml'
xml = manifest.read_text()
if xml.count('package="org.blender.blender"') != 1 or 'org.blender.blender.BlenderActivity' not in xml:
    raise ValueError('Unexpected Alpha 3 manifest')
manifest.write_text(xml.replace('package="org.blender.blender"', 'package="org.blender.lite041"')
                    .replace('android:label="Blender"', 'android:label="Lite 41"'))
