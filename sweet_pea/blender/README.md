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

## Grease Pencil persistence on macOS

From the checkout, use the same executable as the stock workspace check.

```sh
../build_sweet_pea/release/bin/Blender.app/Contents/MacOS/Blender \
  --background --factory-startup --app-template 2D_Animation \
  --python-exit-code 1 --python sweet_pea/blender/check_grease_pencil.py
```

The check writes a unique temporary project, clears the session, reopens the file and removes the temporary directory. Expect a PASS line and exit zero. The Poses layer should have one three-point stroke at each of frames 1 and 12, with opposite peak heights. Each coordinate must match within 0.00001 Blender units. As a negative control, change the expected second height in a temporary copy from -1 to +1. Expect exit 1 and a Poses frame 12 diagnostic. Rerun the original.

### Required live check

1. Open a separate factory session offline without either assistant. Choose File → New → 2D Animation. Name a drawing layer Poses.
2. Draw a peak at frame 1. Insert a blank keyframe on that layer at 12 and draw a valley. Scrub both poses, save to a new temporary project, close the project and reopen it.
3. Verify both poses and their timing. Add a stroke and undo once. Only the added stroke should disappear. Switch workspaces and return, then check both poses again.
4. Record checkout revision, Blender version and build hash, macOS version, input device, expected and observed results and any blocked steps. Report missing template or build separately from data mismatches. A background pass alone leaves acceptance open. iPadOS and visionOS require independent testing.

### Optional automated live check

On a Mac with an active desktop, run this from the checkout using ordinary Python. Set `BLENDER` to an absolute executable path for a different build.

```sh
python3 sweet_pea/blender/check_live_grease_pencil.py
```

The launcher opens an offline factory window with isolated preferences, home and temporary storage. Leave that window alone until it exits. Blender simulates mouse presses, movement and release in the viewport to paint the two poses, changes frames through the scene API, saves, clears and reopens the project. It checks the stroke coordinates to four decimal places after reopening, after undoing a third stroke and after switching to 2D Full Canvas and back. Expect a PASS line and exit zero. The temporary project and recovery file are removed when the launcher exits. This exercises Blender's own input handling. Physical mouse, Pencil, touch and timeline dragging need separate verification.
