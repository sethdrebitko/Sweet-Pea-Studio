"""Check stock workspaces and basic editing in a disposable Blender process."""

import sys

import bpy


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    require(
        bpy.app.background and "--factory-startup" in sys.argv and not bpy.data.filepath,
        "Use a fresh background Blender process with --factory-startup and no project.",
    )
    print("Testing Blender", bpy.app.version_string, bpy.app.build_hash.decode())
    require(bpy.context.workspace.name == "Layout", "Expected Layout at startup")
    for name, expected in {
        "Layout": {"VIEW_3D", "OUTLINER", "PROPERTIES", "TIMELINE"},
        "Modeling": {"VIEW_3D"},
        "Animation": {"VIEW_3D", "DOPESHEET"},
    }.items():
        workspace = bpy.data.workspaces.get(name)
        require(workspace is not None, f"Missing workspace {name}")
        editors = {area.ui_type for screen in workspace.screens for area in screen.areas}
        require(expected <= editors, f"{name} missing editors {sorted(expected - editors)}")

    cube = bpy.context.active_object
    require(cube and cube.type == "MESH", "Expected an active mesh at startup")
    for mode in ("EDIT", "OBJECT"):
        result = bpy.ops.object.mode_set(mode=mode)
        require("FINISHED" in result and cube.mode == mode, f"Cannot switch to {mode}")

    for frame, x in ((1, 0.0), (12, 1.0)):
        cube.location.x = x
        require(cube.keyframe_insert(data_path="location", index=0, frame=frame), "Keying failed")
    for frame, expected in ((1, 0.0), (12, 1.0)):
        bpy.context.scene.frame_set(frame)
        require(abs(cube.location.x - expected) < 1e-5, f"Unexpected position at frame {frame}")
    print("PASS stock workspace definitions, mode switching and animation")


if __name__ == "__main__":
    main()
