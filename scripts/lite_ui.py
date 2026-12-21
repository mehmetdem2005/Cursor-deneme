"""Guard the pinned Alpha 3 header, both Z menus and material slot icons."""
VIEW = 'scripts/startup/bl_ui/space_view3d.py'
MAT = 'scripts/startup/bl_ui/properties_material.py'


def patch(name, data):
    if name not in (VIEW, MAT):
        return data
    s = data.decode()
    if name == VIEW:
        changes = [
            ('row.prop(shading, "type", text="", expand=True)', '''row.prop_enum(shading, "type", value='WIREFRAME', text="")
        row.prop_enum(shading, "type", value='SOLID', text="")
        row.operator("view3d.lite_texture", text="", icon='SHADING_TEXTURE')
        row.menu("VIEW3D_MT_lite_heavy", text="", icon='DOWNARROW_HLT')'''),
            ('pie.prop(view.shading, "type", expand=True)', '''pie.prop_enum(view.shading, "type", value='WIREFRAME')
        pie.prop_enum(view.shading, "type", value='SOLID')
        pie.operator("view3d.lite_texture", icon='SHADING_TEXTURE')
        pie.menu("VIEW3D_MT_lite_heavy")'''),
            ("""pie.prop_enum(view.shading, "type", value='MATERIAL')
        pie.prop_enum(view.shading, "type", value='RENDERED')""", '''pie.operator("view3d.lite_texture", icon='SHADING_TEXTURE')
        pie.menu("VIEW3D_MT_lite_heavy")'''),
        ]
    else:
        changes = [('class EEVEE_MATERIAL_PT_surface(MaterialButtonsPanel, Panel):',
                    """class EEVEE_MATERIAL_PT_surface(MaterialButtonsPanel, Panel):
    bl_options = {'DEFAULT_CLOSED'}"""),
                   ('emboss=False, icon_value=icon', 'emboss=False, icon="MATERIAL"'),
                   ('layout.label(text="", icon_value=icon)', 'layout.label(text="", icon="MATERIAL")')]
    for old, new in changes:
        if s.count(old) != 1:
            raise ValueError('Unexpected Alpha 3 UI: ' + old)
        s = s.replace(old, new)
    compile(s, name, 'exec')
    return s.encode()
