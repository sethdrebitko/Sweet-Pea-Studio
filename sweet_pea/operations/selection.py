"""One local review and its single reversible selection change."""

from dataclasses import replace

from .preview import preview


def _scope(state):
    objects = [obj for obj in state.objects
               if obj.scene_id == state.scene_id and obj.layer_id == state.layer_id]
    return replace(state, objects=tuple(sorted(objects, key=lambda obj: obj.ref.identity)))


class Selection:
    def __init__(self, request, scene):
        self._scene = scene
        self._preview = preview(request, scene.snapshot())
        self._pending = self.preview.outcome == "preview"
        self._after = None

    @property
    def preview(self):
        return self._preview

    def cancel(self):
        if not self._pending:
            return "rejected"
        self._pending = False
        return "cancelled"

    def approve(self):
        if not self._pending:
            return "rejected"
        self._pending = False
        before = _scope(self.preview.context)
        targets = {ref.identity for ref in self.preview.targets}
        affected = targets.union(ref.identity for ref in self.preview.displaced)
        objects = tuple(
            replace(obj, selected=obj.ref.identity in targets) if obj.ref.identity in affected else obj
            for obj in before.objects
        )
        active = before.active_id if before.active_id in targets else self.preview.targets[0].identity
        after = replace(before, objects=objects, active_id=active)
        outcome = self._apply(before, after)
        if outcome == "applied":
            self._after = after
        return outcome

    def undo(self):
        if self._after is None:
            return "rejected"
        after, self._after = self._after, None
        outcome = self._apply(after, _scope(self.preview.context))
        return "undone" if outcome == "applied" else outcome

    def _apply(self, before, after):
        try:
            if _scope(self._scene.snapshot()) != before:
                return "stale"
        except Exception:
            return "failure"
        if before == after:
            return "no_op"
        changes = {new.ref.identity: new.selected for old, new in zip(before.objects, after.objects)
                   if old.selected != new.selected}
        try:
            self._scene.write(changes, after.active_id)
            if _scope(self._scene.snapshot()) == after:
                return "applied"
        except Exception:
            # An adapter can raise even after changing the active object.
            pass
        try:
            if _scope(self._scene.snapshot()) != before:
                self._scene.write({key: not selected for key, selected in changes.items()}, before.active_id)
            if _scope(self._scene.snapshot()) == before:
                return "failure"
        except Exception:
            # Without a verified rollback, the caller must inspect the scene.
            pass
        return "partial_failure"
