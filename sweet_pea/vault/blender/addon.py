# SPDX-License-Identifier: GPL-2.0-or-later
"""Session-only controls for portable Studio Vault feedback."""
from pathlib import Path
from uuid import uuid4

import bpy
import bpy.utils.previews
from bpy.props import StringProperty

from . import feedback

bl_info = {
    "name": "Studio Vault",
    "author": "Sweet Pea Studio",
    "version": (0, 1, 0),
    "blender": (4, 3, 0),
    "location": "3D View > Sidebar > Studio Vault",
    "category": "Object",
}


class StudioVaultFields(bpy.types.PropertyGroup):
    vault: StringProperty(name="Vault", subtype="DIR_PATH")
    note: StringProperty(name="Note filename")
    image: StringProperty(name="Annotated image", subtype="FILE_PATH")
    remark: StringProperty(name="Remark")
    decision: StringProperty(name="Decision")


_record = None
_icons = None
_readonly = None


def _show(record, fields, preserve=False):
    global _record, _readonly
    _record = record
    _readonly = None
    fields.note = record.path.name
    if not preserve:
        fields.remark = record.remark
        fields.decision = record.decision or ""
    _icons.clear()
    for link in dict.fromkeys(record.images):
        if link not in record.missing and Path(link).suffix.lower() in (".png", ".jpg", ".jpeg"):
            _icons.load(link, str(record.path.parent / link), 'IMAGE', force_reload=True)


def linked_object(scene):
    if _record is None:
        return None
    candidates = list(scene.objects)
    index = _record.resolve_index(
        (scene.get("studio_project"), scene.get("studio_scene"), obj.get("studio_object"))
        for obj in candidates
    )
    return None if index is None else candidates[index]


def _export(context, fields, root):
    scene = context.scene
    obj = context.active_object
    if context.area.type == 'OUTLINER':
        selected = [item for item in context.selected_ids if isinstance(item, bpy.types.Object)]
        obj = selected[0] if len(selected) == 1 else None
    if not bpy.data.filepath or not obj or not obj.select_get() or obj.name not in scene.objects:
        raise ValueError("Save the project and select one active scene object.")
    if not scene.is_editable or not obj.is_editable:
        raise ValueError("Select an editable scene and object.")
    project = scene.get("studio_project") or str(uuid4())
    scene_id = scene.get("studio_scene") or str(uuid4())
    object_id = obj.get("studio_object") or str(uuid4())
    if sum(item.get("studio_object") == object_id for item in scene.objects) > 1:
        raise ValueError("Duplicate object identity. Resolve before attaching feedback.")
    images = [Path(bpy.path.abspath(fields.image))] if fields.image else []
    if images and images[0].suffix.lower() not in (".png", ".jpg", ".jpeg"):
        raise ValueError("Select a PNG or JPEG image.")
    record = feedback.export(root, project=project, scene=scene_id,
                             object_ref=object_id, label=obj.name, remark=fields.remark,
                             decision=fields.decision or None, images=images)
    scene["studio_project"] = project
    scene["studio_scene"] = scene_id
    obj["studio_object"] = object_id
    _show(record, fields)


class STUDIOVAULT_OT_feedback(bpy.types.Operator):
    bl_idname = "studio_vault.feedback"
    bl_label = "Studio Vault Feedback"
    action: bpy.props.EnumProperty(items=[(key, key.title(), "") for key in
                                         ("EXPORT", "OPEN", "REFRESH", "SAVE", "CANCEL")])

    def execute(self, context):
        global _record, _readonly
        fields = context.window_manager.studio_vault
        try:
            if not fields.vault:
                raise ValueError("Choose a dedicated vault.")
            root = Path(bpy.path.abspath(fields.vault))
            if self.action == "EXPORT":
                _export(context, fields, root)
                self.report({'INFO'}, "Feedback exported. Save the project to retain object identity.")
            elif self.action == "OPEN":
                _show(feedback.load(root, fields.note), fields)
            elif self.action == "CANCEL":
                return {'CANCELLED'}
            elif not _record or _record.path.parent != root.resolve() or fields.note != _record.path.name:
                raise ValueError("Open this record first.")
            elif self.action == "REFRESH":
                dirty = (fields.remark, fields.decision) != (_record.remark, _record.decision or "")
                _show(_record.refresh(), fields, preserve=dirty)
            else:
                _show(_record.save(remark=fields.remark, decision=fields.decision or None), fields)
        except feedback.UnsupportedVersion as error:
            _record = None
            _readonly = error.text
            _icons.clear()
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        except (OSError, RuntimeError, ValueError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        return {'FINISHED'}


def _button(layout, action, label):
    layout.operator("studio_vault.feedback", text=label).action = action


class VIEW3D_PT_studio_vault(bpy.types.Panel):
    bl_label = "Object Feedback"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Studio Vault"

    def draw(self, context):
        layout = self.layout
        fields = context.window_manager.studio_vault
        layout.prop(fields, "vault")
        layout.prop(fields, "note")
        _button(layout, "OPEN", "Open Note")
        if _readonly is not None:
            layout.label(text="Unsupported format (read only)")
            for line in _readonly.splitlines():
                layout.label(text=line, translate=False)
            return
        if _record:
            obj = linked_object(context.scene)
            layout.label(text=obj.name if obj else "Unlinked object", translate=False)
            layout.label(text="On disk: " + _record.remark, translate=False)
            layout.label(text="Decision: " + (_record.decision or "—"), translate=False)
            for link in _record.images:
                if link in _record.missing:
                    layout.label(text="Missing: " + link, icon='ERROR')
                elif link in _icons:
                    layout.template_icon(icon_value=_icons[link].icon_id, scale=6)
                else:
                    layout.label(text=link, translate=False)
            row = layout.row()
            _button(row, "REFRESH", "Refresh")
            _button(row, "CANCEL", "Cancel")
        layout.prop(fields, "remark")
        layout.prop(fields, "decision")
        if _record:
            _button(layout, "SAVE", "Save Edits")
        layout.separator()
        layout.prop(fields, "image")
        _button(layout, "EXPORT", "New Note for Active Object")


def _menu(self, context):
    _button(self.layout, "EXPORT", "Studio Vault: Attach Feedback")


@bpy.app.handlers.persistent
def _clear(*args):
    global _record, _readonly
    _record = _readonly = None
    _icons.clear()


_classes = (StudioVaultFields, STUDIOVAULT_OT_feedback, VIEW3D_PT_studio_vault)


def register():
    global _icons
    for cls in _classes:
        bpy.utils.register_class(cls)
    _icons = bpy.utils.previews.new()
    bpy.types.WindowManager.studio_vault = bpy.props.PointerProperty(type=StudioVaultFields)
    bpy.types.OUTLINER_MT_object.append(_menu)
    bpy.app.handlers.load_pre.append(_clear)


def unregister():
    bpy.app.handlers.load_pre.remove(_clear)
    bpy.types.OUTLINER_MT_object.remove(_menu)
    del bpy.types.WindowManager.studio_vault
    _clear()
    bpy.utils.previews.remove(_icons)
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)
