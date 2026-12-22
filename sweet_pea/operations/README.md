# Preview “Select all lights”

Run from the repository root with Python 3.10 or later. The tests use only
the standard library and synthetic data.

```sh
python3 -B -m unittest discover -s sweet_pea/operations -v
```

[requests.json](requests.json) contains the accepted ChatGPT, Apple Intelligence
and manual examples. Each decoded JSON object supplies only a source and an
operation. All three use the same local preview. No request grants permission,
chooses targets or supplies executable code.

Try the manual request against the mixed test scene from the repository root.

```sh
python3 -B - <<'PY'
from sweet_pea.operations.preview import preview
from sweet_pea.operations.test_preview import MIXED

result = preview({"source": "manual", "operation": "select_all_lights"}, MIXED)
print(result.outcome, result.count)
for light in result.targets:
    print("Light", light.name, light.identity)
for obj in result.displaced:
    print("Would clear", obj.name, obj.identity)
PY
```

```text
preview 2
Light Key light-1
Light Fill light-2
Would clear Cube mesh-1
```

The local caller supplies an immutable snapshot with one entry per object
per scene and view layer, stable identities independent of names, and effective
visibility, exclusion and selectability for each entry. In Object Mode the
count includes lights already selected. Inaccessible selections stay untouched.
A `no_op` (no eligible lights) or `rejected` result gives a reason and lists
no targets or displaced selections.

Keep the successful preview's `context` local. It retains the original scene,
view layer, mode, active identity and object tuple, including selection and
eligibility flags. A later check can compare a fresh snapshot and resolved
identities with this evidence, even if a replacement has the same name.
The snapshot also contains unrelated entries, so comparing the entire tuple
can flag unrelated changes or reordering. This module only previews. It
doesn't connect to providers, import Blender, approve or apply changes.

## Local approval and the Blender adapter

Create one local `Selection(request, scene)` from the selection module per
review. Display its read-only `preview`. If the outcome is `preview`, the artist
may call `cancel()` or `approve()` once. These local methods are never exposed
as provider input. Discard the review after cancellation or a failed attempt.
A fresh preview requires a fresh user decision.

The adapter provides two synchronous operations on the editor thread.

- `snapshot()` returns the immutable snapshot described above. Entries must
  have distinct stable identities within the active scene and view layer.
  Order and other layers are ignored for revalidation. A change to any entry
  within scope, the mode, the active object or the current context invalidates
  the review.
- `write(changes, active_id)` applies only the supplied identity-to-boolean
  selection changes within that scope and sets the active identity (possibly
  None). Preserve other objects. Keep an active eligible light or activate the
  first reviewed light. Resolve by identity and reject missing items.
  Do not interleave user edits between revalidation, write and read-back.

An unchanged result returns `no_op`. A verified change returns `applied`.
Use `undo()` once to restore the original state (`undone`), or let Blender
provide a single native undo step. Never perform both. Replays are `rejected`,
cancel returns `cancelled`, and stale approval or undo returns `stale`.
A write error or mismatch triggers a rollback check. `failure` means the edit
did not start or the original state was verified. For `partial_failure`, stop,
warn the artist and refresh the scene before further actions.

## Try the optional Blender panel

From the checkout root, set BLENDER to the path of the Blender executable.
For a single offline session run

```sh
"$BLENDER" --factory-startup --offline-mode --python sweet_pea/operations/enable_selection.py
```

In Object Mode open the 3D View sidebar (N), Sweet Pea, Light Selection.
Preview the eligible lights and objects to clear. Cancel leaves the scene
alone. Approve applies a fresh preview once. Use Blender Undo to restore
the prior selection and active object. If the scene changes, preview again.
Restart normally to disable. The panel uses the manual request in
[requests.json](requests.json). The other two examples use the same portable
contract and do not require provider credentials.

## Live regression

Use a disposable window. This test exits its Blender process. It calls the
registered sidebar operators from a live 3D View context, without mouse
input. It checks cancellation, approval, replay rejection, a single native
undo with the fixture intact, a same-name replacement before approval and
ordinary selection after unregistering. Look for PASS live Blender.

```sh
out=$(mktemp -d)
TMPDIR="$out" BLENDER_USER_RESOURCES="$out" "$BLENDER" --factory-startup --no-window-focus --offline-mode --python-exit-code 1 --python sweet_pea/operations/check_blender.py -- --selection-test
```
