import json
import unittest
from copy import deepcopy
from dataclasses import replace
from pathlib import Path

from sweet_pea.operations.preview import ObjectRef, Preview, SceneObject, Snapshot, preview


REQUESTS = json.loads(Path(__file__).with_name("requests.json").read_text())
KEY = ObjectRef("light-1", "Key")
FILL = ObjectRef("light-2", "Fill")
CUBE = ObjectRef("mesh-1", "Cube")
CAMERA = ObjectRef("camera", "Camera")
MIXED = Snapshot(
    "stage", "beauty", "OBJECT", CUBE.identity,
    (
        SceneObject(CUBE, "MESH", "stage", "beauty", selected=True),
        SceneObject(KEY, "LIGHT", "stage", "beauty", selected=True),
        SceneObject(FILL, "LIGHT", "stage", "beauty"),
        SceneObject(CAMERA, "CAMERA", "stage", "beauty"),
        SceneObject(ObjectRef("other", "Key"), "LIGHT", "other", "beauty"),
        SceneObject(ObjectRef("matte", "Rim"), "LIGHT", "stage", "matte"),
        SceneObject(ObjectRef("hidden", "Bounce"), "LIGHT", "stage", "beauty", visible=False),
        SceneObject(ObjectRef("locked", "Sun"), "LIGHT", "stage", "beauty", selectable=False),
        SceneObject(ObjectRef("excluded", "Spot"), "LIGHT", "stage", "beauty", excluded=True),
    ),
)


class PreviewTests(unittest.TestCase):
    def check_preview(self, request, scene=MIXED):
        before = deepcopy((request, scene))
        result = preview(request, scene)
        self.assertEqual((request, scene), before)
        return result

    def test_operation_parity(self):
        sources = [r["source"] for r in REQUESTS]
        self.assertEqual(sources, ["chatgpt", "apple_intelligence", "manual"])
        for request in REQUESTS:
            with self.subTest(request=request):
                result = self.check_preview(request)
                self.assertEqual(result, Preview("preview", None, (KEY, FILL), (CUBE,), MIXED))
                self.assertEqual(result.count, 2)

    def test_inaccessible_selections_are_preserved(self):
        objects = tuple(
            replace(obj, selected=True, kind="LIGHT" if obj.ref in (KEY, FILL) else "MESH")
            for obj in MIXED.objects
        )
        scene = replace(MIXED, objects=objects)
        result = self.check_preview(REQUESTS[0], scene)
        self.assertEqual(result.displaced, (CUBE, CAMERA))

    def test_no_targets_never_clears_selection(self):
        remaining = tuple(obj for obj in MIXED.objects if obj.ref not in (KEY, FILL))
        for scene in (
            replace(MIXED, active_id=None, objects=()),
            replace(MIXED, objects=remaining),
        ):
            for request in REQUESTS:
                result = self.check_preview(request, scene)
                self.assertEqual(result, Preview("no_op", "no_eligible_lights"))

    def test_unsupported_mode(self):
        scene = replace(MIXED, mode="EDIT_MESH")
        for request in REQUESTS:
            result = self.check_preview(request, scene)
            self.assertEqual(result, Preview("rejected", "unsupported_mode"))

    def test_rejects_untrusted_intent(self):
        for request in REQUESTS:
            for fields, reason in (
                ({"operation": "delete"}, "unknown_operation"),
                ({"operation": "raise AssertionError()"}, "unknown_operation"),
                ({"source": []}, "unknown_source"),
                ({"approval": "artist"}, "self_approval"),
                ({"approved": True}, "self_approval"),
                ({"code": "raise AssertionError()"}, "invalid_request"),
                ({"targets": ["hidden"]}, "invalid_request"),
            ):
                with self.subTest(request=request, fields=fields):
                    result = self.check_preview(request | fields)
                    self.assertEqual(result, Preview("rejected", reason))
        for malformed in (None, [], {}, "select_all_lights"):
            self.assertEqual(self.check_preview(malformed), Preview("rejected", "invalid_request"))

    def test_context_distinguishes_same_name_replacement_and_selection_changes(self):
        result = self.check_preview(REQUESTS[0])
        cube, key, *rest = MIXED.objects
        for changed in (
            replace(MIXED, objects=(cube, replace(key, ref=ObjectRef("new", "Key")), *rest)),
            replace(MIXED, objects=(cube, replace(key, selected=False), *rest)),
            replace(MIXED, active_id=KEY.identity),
        ):
            fresh = self.check_preview(REQUESTS[0], changed)
            self.assertNotEqual(result.context, fresh.context)
