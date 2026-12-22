# SPDX-License-Identifier: GPL-2.0-or-later
"""Launch a disposable Blender window and exercise the Grease Pencil paint tool."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import traceback


def launch():
    default = (Path(__file__).resolve().parents[3] /
               "build_sweet_pea/release/bin/Blender.app/Contents/MacOS/Blender")
    with TemporaryDirectory(prefix="sweet-pea-poses-") as directory:
        root = Path(directory).resolve()
        env = {k: v for k, v in os.environ.items() if not k.startswith("BLENDER_USER_")}
        env.update(HOME=str(root), TMPDIR=str(root), BLENDER_USER_RESOURCES=str(root))
        subprocess.run([
            os.environ.get("BLENDER", str(default)), "--factory-startup",
            "--app-template", "2D_Animation", "--offline-mode", "--no-window-focus",
            "--enable-event-simulate", "--python-exit-code", "1",
            "--python", str(Path(__file__).resolve()), "--", str(root),
        ], env=env, cwd=root, check=True, timeout=90)
        if not (root / "passed").is_file():
            raise RuntimeError("Blender exited before completing the live check")


def draw(direction):
    region = bpy.context.region
    window = bpy.context.window
    for i in range(31):
        x = int(region.x + region.width * (0.35 + 0.3 * i / 30))
        y = int(region.y + region.height * (0.5 + 0.14 * direction * (1 - abs(i - 15) / 7.5)))
        window.event_simulate(type='MOUSEMOVE', value='NOTHING', x=x, y=y)
        yield 0.02
        if i in (0, 30):
            window.event_simulate(type='LEFTMOUSE', value='PRESS' if i == 0 else 'RELEASE', x=x, y=y)
            yield 0.02 if i == 0 else 0.5


def layer():
    return bpy.context.active_object.data.layers["Poses"]


def inspect_poses():
    assert [frame.frame_number for frame in layer().frames] == [1, 12]
    poses = []
    for number, direction in ((1, 1), (12, -1)):
        bpy.context.scene.frame_set(number)
        frame = layer().current_frame()
        assert frame.frame_number == number
        assert len(frame.drawing.strokes) == 1, f"Expected one stroke at frame {number}"
        points = [tuple(round(c, 4) for c in p.position) for p in frame.drawing.strokes[0].points]
        assert len(points) > 2, f"Too few points at frame {number}"
        assert direction * points[len(points) // 2][2] > 0 and direction * points[0][2] < 0, number
        poses.append(points)
    return poses


def exercise(project):
    ctx = bpy.context
    print("Testing", bpy.app.version_string, bpy.app.build_hash.decode(), flush=True)
    assert ctx.workspace.name == "2D Animation"
    for value in ('PRESS', 'RELEASE'):
        ctx.window.event_simulate(type='ESC', value=value)
    ctx.active_object.data.layers.new("Poses", set_active=True)
    for number, direction in ((1, 1), (12, -1)):
        layer().frames.new(number)
        ctx.scene.frame_set(number)
        yield 0.55
        yield from draw(direction)

    poses = inspect_poses()
    assert not project.exists()
    bpy.ops.wm.save_as_mainfile(filepath=str(project))
    yield 0.55
    bpy.ops.wm.read_factory_settings(use_empty=True)
    yield 0.55
    assert not bpy.data.objects
    bpy.ops.wm.open_mainfile(filepath=str(project))
    yield 0.55
    assert inspect_poses() == poses, "Reopened poses changed"

    bpy.ops.ed.undo_push(message="Reopened poses")
    yield from draw(1)
    assert len(layer().current_frame().drawing.strokes) == 2
    result = bpy.ops.ed.undo()
    assert result == {'FINISHED'}
    yield 0.55
    assert inspect_poses() == poses, "Undo did not restore both poses"
    for name in ("2D Full Canvas", "2D Animation"):
        ctx.window.workspace = bpy.data.workspaces[name]
        yield 0.55
        assert ctx.workspace.name == name
    assert inspect_poses() == poses, "Workspace change affected poses"


def schedule():
    root = Path(sys.argv[-1])
    project = root / "poses.blend"
    if (not __debug__ or bpy.app.background or bpy.data.filepath or
            "--factory-startup" not in sys.argv or not bpy.app.use_event_simulate or
            sys.argv[-2] != "--" or not root.name.startswith("sweet-pea-poses-") or
            not all(os.environ.get(key) == str(root) for key in ("TMPDIR", "HOME", "BLENDER_USER_RESOURCES"))):
        raise RuntimeError("Run with the external Python launcher in a fresh test session")

    steps = exercise(project)

    def tick():
        try:
            window = bpy.context.window_manager.windows[0]
            area = next(a for a in window.screen.areas if a.type == 'VIEW_3D')
            region = next(r for r in area.regions if r.type == 'WINDOW')
            with bpy.context.temp_override(window=window, area=area, region=region):
                delay = next(steps, None)
            if delay is None:
                print("PASS simulated painting, frame changes, reopening, native undo and workspace switching",
                      flush=True)
                (root / "passed").touch(exist_ok=False)
                bpy.ops.wm.quit_blender()
            return delay
        except Exception:
            traceback.print_exc()
            sys.stderr.flush()
            os._exit(1)

    bpy.app.timers.register(tick, first_interval=2, persistent=True)


if __name__ == "__main__":
    if "bpy" in sys.modules:
        import bpy
        schedule()
    else:
        launch()
