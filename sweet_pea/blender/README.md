# Standard Blender fallback

Keep the stock interface usable when custom controls are disabled, the network is unavailable or either assistant is signed out. Test this independently of provider work. Keep product controls optional and isolate fixes reproducible in upstream Blender in separate patches.

## Repeatable baseline on macOS

From the repository root, run the following after each Blender update or interface change. Adjust the executable path for another build.

```sh
../build_sweet_pea/release/bin/Blender.app/Contents/MacOS/Blender \
  --background --factory-startup --python-exit-code 1 \
  --python sweet_pea/blender/check_stock_ui.py
```

Expect a line beginning with `PASS` and exit code zero. The check inspects the Layout, Modeling and Animation workspace definitions, switches modes and evaluates two keyframes. Edits live only in the background process. The script saves no project or preferences. If upstream changes its default workspaces, review the new layout before updating the expected editors.

## Interactive acceptance

Launch a separate factory session with the same executable and only `--factory-startup`. Dismiss any splash screen. Leave your normal preferences and projects untouched.

1. Switch between Layout, Modeling and Animation. Orbit, select, edit a mesh and undo. Check that the Outliner and Properties reflect the selection.
2. Start a new 2D Animation project. Draw a Grease Pencil stroke, scrub the timeline, save to a fresh temporary file and reopen it. Confirm the stroke remains.
3. Once Sweet Pea controls exist, repeat offline in the customized build with both assistants disconnected. Switch back to stock controls mid-edit. Confirm the scene, current frame and unsaved changes survive. Factory startup alone cannot establish this.

For iPadOS, repeat with touch and Pencil, then with keyboard and pointer. Verify that menus remain reachable after rotation. For visionOS, check selection, scrolling and menus with gaze and pinch, then resize the window. Run each without a Mac. Record device, build, input method and any blocked steps. These are future device checks. Background tests cannot exercise drawing, gestures or visible window behavior.
