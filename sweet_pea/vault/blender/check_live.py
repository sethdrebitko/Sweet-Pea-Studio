# SPDX-License-Identifier: GPL-2.0-or-later
"""Drive the actual add-on in a disposable, windowed Blender session."""
from pathlib import Path
import os
import sys
import traceback
import bpy

phase, archive = sys.argv[-2:]
work = Path(archive).parent
root = work.parent
vault = root / "Vault"
project = root / "demo.blend"
assert not bpy.app.background and not bpy.data.filepath
assert Path(os.environ["BLENDER_USER_RESOURCES"]) == work


def action(name, expected="FINISHED"):
    assert bpy.ops.studio_vault.feedback(action=name) == {expected}, name


def annotated_png():
    image = bpy.data.images.new("Annotation", width=128, height=128)
    image.pixels = [c for y in range(128) for x in range(128)
                    for c in ((1, 0, 0, 1) if 32**2 < (x-64)**2 + (y-64)**2 < 38**2
                              else (0.7, 0.8, 1, 1))]
    image.file_format = "PNG"
    image.filepath_raw = str(work / "annotation.png")
    image.save()
    return image.filepath_raw


def fixture(addon, fields):
    vault.mkdir()
    bpy.ops.wm.save_as_mainfile(filepath=str(project))
    fields.image = annotated_png()
    fields.remark = "Review the marked area."
    area = next(a for a in bpy.context.screen.areas if a.type == "OUTLINER")
    region = next(r for r in area.regions if r.type == "WINDOW")
    with bpy.context.temp_override(area=area, region=region):
        for step in range(12):
            if [obj.name for obj in bpy.context.selected_ids] == ["Cube"]:
                break
            bpy.ops.outliner.select_walk("INVOKE_DEFAULT", direction="DOWN")
            print("Walk", list(bpy.context.selected_ids), flush=True)
        assert [obj.name for obj in bpy.context.selected_ids] == ["Cube"]
        action("EXPORT")
    assert addon.linked_object(bpy.context.scene) == bpy.context.active_object
    assert len(addon._icons) == 1
    bpy.ops.wm.save_as_mainfile(filepath=str(project))
    note = vault / fields.note
    assert note.exists()
    print("PASS Outliner export", note, flush=True)


def verify(addon, fields):
    note, = vault.glob("*.md")
    fields.note = note.name
    action("OPEN")
    assert (fields.remark, fields.decision) == ("Shift left.", "Approved.")
    assert addon.linked_object(bpy.context.scene) == bpy.context.active_object
    assert len(addon._icons) == 1
    image, = vault.glob("*.png")
    assert bpy.data.images.load(str(image)).size[:] == (128, 128)
    fields.remark = "Edited in Blender"
    action("SAVE")
    assert b"Remark: Edited in Blender" in note.read_bytes()
    fields.remark = "Shift left."
    action("SAVE")
    before = note.read_bytes()
    fields.remark = "Draft"
    try:
        note.write_bytes(before + b"\nTest external change\n")
        action("SAVE", "CANCELLED")
        action("CANCEL", "CANCELLED")
        action("REFRESH")
        assert fields.remark == "Draft" and addon._record.remark == "Shift left."
        assert note.read_bytes() == before + b"\nTest external change\n"
    finally:
        note.write_bytes(before)
    action("OPEN")
    moved = image.rename(work / "aside.png")
    try:
        action("REFRESH")
        assert addon._record.missing == (image.name,) and fields.remark == "Shift left."
    finally:
        moved.rename(image)
    action("REFRESH")
    assert not addon._record.missing and len(addon._icons) == 1
    scene = bpy.context.scene
    scene.collection.objects.link(bpy.context.active_object.copy())
    assert addon.linked_object(scene) is None
    print("PASS disk edits, image, conflict, missing image, ambiguous identity", flush=True)


def run():
    try:
        window = bpy.context.window_manager.windows[0]
        with bpy.context.temp_override(window=window):
            assert bpy.ops.preferences.addon_install(filepath=archive) == {"FINISHED"}
            assert bpy.ops.preferences.addon_enable(module="studio_vault") == {"FINISHED"}
            import studio_vault
            fields = bpy.context.window_manager.studio_vault
            fields.vault = str(vault)
            (fixture if phase == "create" else verify)(studio_vault, fields)
            assert bpy.ops.preferences.addon_disable(module="studio_vault") == {"FINISHED"}
            assert not hasattr(bpy.context.window_manager, "studio_vault")
            print("PASS disable", phase, bpy.app.version_string, bpy.app.build_hash.decode(), flush=True)
            (work / "passed").write_text(phase)
    except Exception:
        traceback.print_exc()
        sys.stderr.flush()
        os._exit(1)
    bpy.ops.wm.quit_blender()


if phase == "verify":
    bpy.ops.wm.open_mainfile(filepath=str(project))
bpy.app.timers.register(run, first_interval=1)
