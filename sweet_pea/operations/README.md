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
