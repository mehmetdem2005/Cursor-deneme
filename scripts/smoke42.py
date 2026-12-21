"""Run with bpy 5.3 in a disposable background process."""
from pathlib import Path
from types import SimpleNamespace
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from addon import safe_edit as profile

assert bpy.app.background
profile.register()
try:
    profile.bpy = SimpleNamespace(context=bpy.context, data=bpy.data,
                                  app=SimpleNamespace(background=False))
    screen = bpy.data.screens['Shading']
    view = next(a.spaces.active for a in screen.areas if a.type == 'VIEW_3D')
    node = next(a.spaces.active for a in screen.areas if a.type == 'NODE_EDITOR')
    assert screen != bpy.context.screen and view.shading.type == 'MATERIAL'
    before = node.overlay.show_previews
    profile.guard_shader_editors()
    assert profile.apply_low_gpu()
    assert view.shading.type == 'SOLID' and not node.overlay.show_previews
    area = next(a for a in bpy.context.screen.areas if a.type == 'VIEW_3D')
    with bpy.context.temp_override(area=area):
        assert bpy.ops.view3d.lite_texture() == {'FINISHED'}
        assert area.spaces.active.shading.type == 'SOLID'
        assert area.spaces.active.shading.color_type == 'TEXTURE'
        bpy.ops.object.mode_set(mode='EDIT')
        assert not bpy.ops.view3d.lite_texture.poll()
        bpy.ops.object.mode_set(mode='OBJECT')
    assert profile.restore_view()
    assert view.shading.type == 'MATERIAL' and node.overlay.show_previews == before
    print('Inactive Shading, texture preview, edit guard, restore passed')
finally:
    profile.bpy = bpy
    profile.unregister()
