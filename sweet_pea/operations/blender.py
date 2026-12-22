"""Optional stock Blender controls. Enable with the session launcher."""
import bpy

from .preview import ObjectRef, SceneObject, Snapshot
from .selection import Selection


class ViewLayer:
    def snapshot(self):
        context = bpy.context
        layer = context.view_layer
        scene_id = str(context.scene.session_uid)
        layer_id = f"{layer.as_pointer()}:{layer.name}"
        active = layer.objects.active
        selectable = set(context.selectable_objects)
        objects = tuple(
            SceneObject(ObjectRef(str(obj.session_uid), obj.name), obj.type,
                        scene_id, layer_id, selected=obj.select_get(),
                        visible=obj.visible_get(), selectable=obj in selectable)
            for obj in layer.objects
        )
        return Snapshot(scene_id, layer_id, context.mode,
                        str(active.session_uid) if active else None, objects)

    def write(self, changes, active_id):
        layer = bpy.context.view_layer
        objects = {str(obj.session_uid): obj for obj in layer.objects}
        for identity, selected in changes.items():
            objects[identity].select_set(selected)
        layer.objects.active = objects[active_id] if active_id else None


_pending = {}


def _key(context):
    return context.window.as_pointer() if context.window else 0


class SWEET_PEA_OT_preview_lights(bpy.types.Operator):
    bl_idname = "sweet_pea.preview_lights"
    bl_label = "Preview Select All Lights"

    def execute(self, context):
        _pending.pop(_key(context), None)
        review = Selection({"source": "manual", "operation": "select_all_lights"}, ViewLayer())
        if review.preview.reason:
            self.report({"INFO"}, review.preview.reason.replace("_", " "))
            return {"CANCELLED"}
        _pending[_key(context)] = review
        return {"FINISHED"}


class SWEET_PEA_OT_cancel_lights(bpy.types.Operator):
    bl_idname = "sweet_pea.cancel_lights"
    bl_label = "Cancel"

    def execute(self, context):
        review = _pending.pop(_key(context), None)
        if review is None:
            return {"CANCELLED"}
        review.cancel()
        return {"FINISHED"}


class SWEET_PEA_OT_approve_lights(bpy.types.Operator):
    bl_idname = "sweet_pea.approve_lights"
    bl_label = "Approve"
    bl_options = {"UNDO"}

    def execute(self, context):
        review = _pending.pop(_key(context), None)
        if review is None:
            return {"CANCELLED"}
        result = review.approve()
        if result == "applied":
            return {"FINISHED"}
        if result == "partial_failure":
            self.report({"WARNING"}, "Selection may be incomplete. Inspect the scene or undo.")
            return {"FINISHED"}  # Keep the native undo entry for a partial write.
        self.report({"WARNING"}, "Selection unchanged: " + result.replace("_", " "))
        return {"CANCELLED"}


class VIEW3D_PT_sweet_pea_selection(bpy.types.Panel):
    bl_label = "Light Selection"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Sweet Pea"

    def draw(self, context):
        layout = self.layout
        review = _pending.get(_key(context))
        if not review:
            layout.operator("sweet_pea.preview_lights")
            return
        preview = review.preview
        for title, refs in (("Select", preview.targets), ("Clear", preview.displaced)):
            layout.label(text=f"{title} ({len(refs)})")
            for ref in refs:
                layout.label(text=ref.name, translate=False)
        row = layout.row()
        row.operator("sweet_pea.cancel_lights")
        row.operator("sweet_pea.approve_lights")


@bpy.app.handlers.persistent
def _clear_reviews(*args):
    _pending.clear()


_CLASSES = (
    SWEET_PEA_OT_preview_lights,
    SWEET_PEA_OT_cancel_lights,
    SWEET_PEA_OT_approve_lights,
    VIEW3D_PT_sweet_pea_selection,
)


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    bpy.app.handlers.load_pre.append(_clear_reviews)


def unregister():
    bpy.app.handlers.load_pre.remove(_clear_reviews)
    _pending.clear()
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
