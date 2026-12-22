"""Run only in a fresh Blender process. See README for the live test."""
import os
from pathlib import Path
import sys
import traceback

import bpy

if "--factory-startup" not in sys.argv or bpy.data.filepath or "--selection-test" not in sys.argv:
    raise RuntimeError("Expected disposable factory session")

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sweet_pea.operations import blender


def state():
    layer = bpy.context.view_layer
    return sorted(obj.name for obj in layer.objects if obj.select_get()), layer.objects.active.name


def verify():
    layer = bpy.context.view_layer
    for name in ("Fill", "Hidden", "Locked"):
        obj = bpy.data.objects.new(name, bpy.data.objects["Light"].data)
        bpy.context.scene.collection.objects.link(obj)
    layer.update()
    bpy.data.objects["Hidden"].hide_set(True)
    bpy.data.objects["Locked"].hide_select = True
    blender.register()
    assert state() == (["Cube"], "Cube")
    assert bpy.ops.sweet_pea.preview_lights() == {"FINISHED"}
    assert bpy.ops.sweet_pea.cancel_lights() == {"FINISHED"}
    assert state() == (["Cube"], "Cube")
    print("PASS preview and cancel", state())
    if not bpy.app.background:
        bpy.ops.ed.undo_push(message="Original selection")
    assert bpy.ops.sweet_pea.preview_lights() == {"FINISHED"}
    assert bpy.ops.sweet_pea.approve_lights("EXEC_DEFAULT", True) == {"FINISHED"}
    assert state()[0] == ["Fill", "Light"], state()
    assert bpy.ops.sweet_pea.approve_lights("EXEC_DEFAULT", True) == {"CANCELLED"}
    print("PASS approval", state())
    if not bpy.app.background:
        assert bpy.ops.ed.undo() == {"FINISHED"}
        assert state() == (["Cube"], "Cube"), state()
        print("PASS native undo", state())
        assert {"Fill", "Hidden", "Locked"} <= set(bpy.data.objects.keys())
    assert bpy.ops.sweet_pea.preview_lights() == {"FINISHED"}
    old = bpy.data.objects["Fill"]
    replacement = old.copy()
    bpy.data.objects.remove(old, do_unlink=True)
    replacement.name = "Fill"
    bpy.context.scene.collection.objects.link(replacement)
    bpy.context.view_layer.update()
    before = state()
    assert bpy.ops.sweet_pea.approve_lights("EXEC_DEFAULT", True) == {"CANCELLED"}
    assert state() == before
    print("PASS stale target", state())
    blender.unregister()
    bpy.ops.object.select_all(action="DESELECT")
    bpy.data.objects["Camera"].select_set(True)
    assert state()[0] == ["Camera"]
    print("PASS stock selection", state())


if bpy.app.background:
    verify()
else:
    def run_live():
        try:
            window = bpy.context.window_manager.windows[0]
            area = next(area for area in window.screen.areas if area.type == "VIEW_3D")
            region = next(region for region in area.regions if region.type == "WINDOW")
            with bpy.context.temp_override(window=window, area=area, region=region):
                verify()
            print("PASS live Blender", bpy.app.version_string, bpy.app.build_hash.decode(), flush=True)
        except Exception:
            traceback.print_exc()
            sys.stderr.flush()
            os._exit(1)
        bpy.ops.wm.quit_blender()

    bpy.app.timers.register(run_live, first_interval=2)
