import unittest
from dataclasses import replace

from sweet_pea.operations.preview import ObjectRef
from sweet_pea.operations.selection import Selection
from sweet_pea.operations.test_preview import CUBE, KEY, MIXED, REQUESTS


class Scene:
    def __init__(self, snapshot=MIXED):
        self.state = snapshot

    def snapshot(self):
        return self.state

    def write(self, changes, active_id):
        objects = tuple(
            replace(obj, selected=changes.get(obj.ref.identity, obj.selected))
            if (obj.scene_id, obj.layer_id) == (self.state.scene_id, self.state.layer_id)
            else obj
            for obj in self.state.objects
        )
        self.state = replace(self.state, objects=objects, active_id=active_id)


class SelectionTests(unittest.TestCase):
    def test_parity_and_undo(self):
        for request in REQUESTS:
            objects = list(MIXED.objects)
            objects[-1] = replace(objects[-1], selected=True)
            before = replace(MIXED, objects=tuple(objects))
            scene = Scene(before)
            review = Selection(request, scene)
            self.assertEqual(review.preview.count, 2)
            self.assertEqual(scene.state, before)
            self.assertEqual(review.approve(), "applied")
            selected = [obj.ref.identity for obj in scene.state.objects if obj.selected]
            self.assertEqual(selected, ["light-1", "light-2", "excluded"])
            self.assertEqual(scene.state.active_id, KEY.identity)
            self.assertEqual(review.undo(), "undone")
            self.assertEqual(scene.state, before)

    def test_one_shot(self):
        scene = Scene()
        review = Selection(REQUESTS[0], scene)
        self.assertEqual(review.cancel(), "cancelled")
        self.assertEqual(review.approve(), "rejected")
        self.assertEqual(scene.state, MIXED)
        review = Selection(REQUESTS[0], scene)
        self.assertEqual(review.approve(), "applied")
        self.assertEqual(review.approve(), "rejected")
        self.assertEqual(review.undo(), "undone")
        self.assertEqual(review.undo(), "rejected")
        self.assertEqual(review.approve(), "rejected")

    def test_revalidation(self):
        cube, key, *rest = MIXED.objects
        for changed in (
            replace(MIXED, layer_id="other"),
            replace(MIXED, scene_id="other"),
            replace(MIXED, active_id=None),
            replace(MIXED, mode="EDIT"),
            replace(MIXED, objects=(cube, *rest)),
            replace(MIXED, objects=(cube, replace(key, visible=False), *rest)),
            replace(MIXED, objects=(cube, replace(key, selectable=False), *rest)),
            replace(MIXED, objects=(cube, replace(key, selected=False), *rest)),
            replace(MIXED, objects=(cube, replace(key, ref=ObjectRef("new", "Key")), *rest)),
        ):
            scene = Scene()
            review = Selection(REQUESTS[1], scene)
            scene.state = changed
            self.assertEqual(review.approve(), "stale")
            self.assertEqual(scene.state, changed)
            scene.state = MIXED
            self.assertEqual(review.approve(), "rejected")

    def test_no_targets(self):
        scene = Scene(replace(MIXED, objects=MIXED.objects[:1]))
        review = Selection(REQUESTS[0], scene)
        self.assertEqual(review.preview.outcome, "no_op")
        self.assertEqual(review.approve(), "rejected")
        self.assertTrue(scene.state.objects[0].selected)

    def test_incomplete_writes(self):
        class BrokenScene(Scene):
            writes = 0

            def write(self, changes, active_id):
                self.writes += 1
                if self.writes > 1 and recover:
                    return super().write(changes, active_id)
                if fail_early:
                    raise RuntimeError("unavailable")
                super().write({CUBE.identity: False}, active_id)
                if raises:
                    raise RuntimeError("interrupted")

        for fail_early, raises, recover in (
            (True, True, True), (False, True, True), (False, False, True), (False, False, False)
        ):
            scene = BrokenScene()
            review = Selection(REQUESTS[2], scene)
            self.assertEqual(review.approve(), "failure" if recover else "partial_failure")
            self.assertEqual(scene.state == MIXED, recover)
            self.assertEqual(review.approve(), "rejected")
            self.assertEqual(review.undo(), "rejected")

    def test_stale_undo_and_unchanged_selection(self):
        scene = Scene()
        review = Selection(REQUESTS[0], scene)
        self.assertEqual(review.approve(), "applied")
        again = Selection(REQUESTS[1], scene)
        self.assertEqual(again.approve(), "no_op")
        self.assertEqual(again.undo(), "rejected")
        scene.state = changed = replace(scene.state, active_id=None)
        self.assertEqual(review.undo(), "stale")
        self.assertEqual(scene.state, changed)
