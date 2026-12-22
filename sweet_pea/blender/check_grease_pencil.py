"""Check two Grease Pencil poses in a disposable 2D Animation session."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def verify():
    layers = bpy.context.active_object.data.layers
    require("Poses" in layers, f"Missing Poses layer in {layers.keys()}")
    frames = layers["Poses"].frames
    numbers = [frame.frame_number for frame in frames]
    require(numbers == [1, 12], f"Expected keys [1, 12], found {numbers}")
    for frame, height in zip(frames, (1.0, -1.0)):
        strokes = frame.drawing.strokes
        label = f"Poses frame {frame.frame_number}"
        require(len(strokes) == 1, f"{label}: expected one stroke, found {len(strokes)}")
        points = strokes[0].points
        require(len(points) == 3, f"{label}: expected three points, found {len(points)}")
        for point, expected in zip(points, ((-1, 0, 0), (0, 0, height), (1, 0, 0))):
            actual = tuple(point.position)
            require(all(abs(a - b) <= 1e-5 for a, b in zip(actual, expected)),
                    f"{label}: expected {expected}, found {actual}")


def main():
    require(bpy.app.background and "--factory-startup" in sys.argv and not bpy.data.filepath,
            "Start a fresh factory background session without a project")
    require(bpy.context.workspace.name == "2D Animation", "Use --app-template 2D_Animation")
    print("Testing Blender", bpy.app.version_string, bpy.app.build_hash.decode())
    layer = bpy.context.active_object.data.layers.new("Poses", set_active=True)
    for number, direction in ((1, 1), (12, -1)):
        drawing = layer.frames.new(number).drawing
        drawing.add_strokes([3])
        for x, point in enumerate(drawing.strokes[0].points, start=-1):
            point.position = (x, 0, direction * (1 - abs(x)))
            point.radius = 0.03
            point.opacity = 1.0
        drawing.tag_positions_changed()

    with TemporaryDirectory(prefix="grease-pencil-") as directory:
        path = str(Path(directory) / "poses.blend")
        bpy.ops.wm.save_as_mainfile(filepath=path)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        require(not bpy.data.objects, "Expected an empty session before reopening")
        bpy.ops.wm.open_mainfile(filepath=path)
        verify()
    print("PASS Grease Pencil layer, timing and stroke geometry")


if __name__ == "__main__":
    main()
