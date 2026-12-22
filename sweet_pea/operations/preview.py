"""Read-only Creative Operations preview over local scene data."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ObjectRef:
    identity: str
    name: str


@dataclass(frozen=True)
class SceneObject:
    ref: ObjectRef
    kind: str
    scene_id: str
    layer_id: str
    selected: bool = False
    visible: bool = True
    selectable: bool = True
    excluded: bool = False


@dataclass(frozen=True)
class Snapshot:
    scene_id: str
    layer_id: str
    mode: str
    active_id: str | None
    objects: tuple[SceneObject, ...]


@dataclass(frozen=True)
class Preview:
    outcome: str
    reason: str | None = None
    targets: tuple[ObjectRef, ...] = ()
    displaced: tuple[ObjectRef, ...] = ()
    context: Snapshot | None = None

    @property
    def count(self) -> int:
        return len(self.targets)


def preview(request: object, snapshot: Snapshot) -> Preview:
    """Accept decoded JSON intent only. The local caller supplies the snapshot."""
    if not isinstance(request, dict):
        return Preview("rejected", "invalid_request")
    if "approved" in request or "approval" in request:
        return Preview("rejected", "self_approval")
    if request.keys() != {"source", "operation"}:
        return Preview("rejected", "invalid_request")
    if request["source"] not in ("chatgpt", "apple_intelligence", "manual"):
        return Preview("rejected", "unknown_source")
    if request["operation"] != "select_all_lights":
        return Preview("rejected", "unknown_operation")
    if snapshot.mode != "OBJECT":
        return Preview("rejected", "unsupported_mode")

    targets = []
    displaced = []
    for obj in snapshot.objects:
        if obj.scene_id != snapshot.scene_id or obj.layer_id != snapshot.layer_id:
            continue
        if obj.excluded or not obj.visible or not obj.selectable:
            continue
        if obj.kind == "LIGHT":
            targets.append(obj.ref)
        elif obj.selected:
            displaced.append(obj.ref)

    if not targets:
        return Preview("no_op", "no_eligible_lights")
    return Preview(
        "preview", targets=tuple(targets), displaced=tuple(displaced), context=snapshot
    )
