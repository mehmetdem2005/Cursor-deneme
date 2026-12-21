"""Run from repository root with Blender 5.3 bpy in background mode."""
import sys
from pathlib import Path
from types import SimpleNamespace

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from addon import safe_edit as profile

assert bpy.app.background
profile.register()
try:
    area = next(a for a in bpy.context.screen.areas if a.type == 'VIEW_3D')
    with bpy.context.temp_override(area=area):
        sh = area.spaces.active.shading
        sh.show_backface_culling = sh.show_xray = True
        edit = bpy.context.preferences.edit
        edit.undo_steps = 32
        edit.undo_memory_limit = 0
        # Only override the background guard. All properties and operators use real RNA.
        profile.bpy = SimpleNamespace(context=bpy.context, data=bpy.data,
                                      app=SimpleNamespace(background=False))
        assert profile.apply_low_gpu()
        assert edit.undo_steps == 16 and edit.undo_memory_limit == 128
        assert not sh.show_xray and not sh.show_backface_culling
        assert bpy.ops.wm.surface_check() == {'FINISHED'}
        assert sh.color_type == 'SINGLE' and sh.light == 'STUDIO'
        assert profile.apply_paint_profile(bpy.context, True)
        assert sh.color_type == 'TEXTURE'
        assert profile.apply_low_gpu() and sh.color_type == 'MATERIAL'
        assert profile.restore_view()
        assert sh.show_backface_culling and sh.show_xray
        assert edit.undo_steps == 32 and edit.undo_memory_limit == 0
        edit.undo_steps, edit.undo_memory_limit = 8, 64
        profile.apply_low_gpu()
        assert edit.undo_steps == 8 and edit.undo_memory_limit == 64
        bpy.ops.object.mode_set(mode='EDIT')
        assert not bpy.ops.wm.surface_check.poll()
        assert not profile.apply_low_gpu()
        bpy.ops.object.mode_set(mode='OBJECT')
        class Unloaded:
            has_data = False
            @property
            def size(self):
                raise AssertionError('Unexpected buffer read')
        profile.bpy.data = SimpleNamespace(images=[Unloaded()])
        assert profile.paint_image_summary() == (1, 0)
finally:
    profile.bpy = bpy
    profile.unregister()
print('Blender', bpy.app.version, 'smoke test passed')
