import io
import sys
from zipfile import ZipFile
from lite_ui import MAT, VIEW

with ZipFile(sys.argv[1]) as apk:
    assert b'ExitReport;' in apk.read('classes.dex')
    assert b'getHistoricalProcessExitReasons' in apk.read('classes2.dex')
    with ZipFile(io.BytesIO(apk.read('assets/blender_runtime.zip'))) as runtime:
        view = runtime.read(VIEW)
        assert view.count(b'view3d.lite_texture') == 3
        assert view.count(b'VIEW3D_MT_lite_heavy') == 3
        assert b'icon_value=icon' not in runtime.read(MAT)
        for name in (VIEW, MAT):
            compile(runtime.read(name), name, 'exec')
