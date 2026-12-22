# SPDX-License-Identifier: GPL-2.0-or-later

"""Portable Studio Vault feedback, one root-level Markdown note per record."""

import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

START = "<!-- studio-vault:1 -->"
END = "<!-- /studio-vault -->"
FIELDS = ("ID", "Project", "Scene", "Object", "Label", "Remark")
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")


def _line(value):
    if not value.strip() or value.splitlines() != [value]:
        raise ValueError("Expected one nonblank line")
    return value


def _local(root, name):
    # Use a literal, portable subset of Markdown destinations. No URL decoding.
    path = root
    for part in name.split("/"):
        if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", part) or part.endswith("."):
            raise ValueError(f"Invalid vault path: {name}")
        path = path / part
        if path.is_symlink():
            raise ValueError(f"Symlink in vault path: {name}")
    return path


@dataclass(frozen=True)
class Feedback:
    id: str
    project: str
    scene: str
    object_ref: str
    label: str
    remark: str
    decision: str | None
    images: tuple[str, ...]
    missing: tuple[str, ...]
    path: Path
    _source: bytes

    def save(self, *, remark: str, decision: str | None):
        """Update only the editable fields. Reload before retrying a stale save."""
        lines, positions, _ = _parse(self._source)

        def ending(index):
            line = lines[index]
            return line[len(line.rstrip("\r\n")):]

        index = positions["Remark"]
        lines[index] = f"Remark: {_line(remark)}{ending(index)}"
        if decision is None:
            if "Decision" in positions:
                del lines[positions["Decision"]]
        elif "Decision" in positions:
            index = positions["Decision"]
            lines[index] = f"Decision: {_line(decision)}{ending(index)}"
        else:
            lines.insert(index + 1, f"Decision: {_line(decision)}{ending(index)}")

        path = _local(self.path.parent, self.path.name)
        with TemporaryDirectory(dir=path.parent) as directory:
            staged = Path(directory) / path.name
            staged.write_bytes("".join(lines).encode())
            shutil.copymode(path, staged)
            if path.read_bytes() != self._source:
                raise RuntimeError("Note changed externally. Reload or cancel.")
            staged.replace(path)
        return load(path.parent, path.name)


def _parse(source):
    lines = source.decode().splitlines(keepends=True)
    plain = [line.rstrip("\r\n") for line in lines]
    if plain.count(START) != 1 or plain.count(END) != 1:
        raise ValueError("Expected one Studio Vault v1 record")
    positions = {}
    images = []
    for i in range(plain.index(START) + 1, plain.index(END)):
        line = plain[i]
        key, separator, value = line.partition(": ")
        if separator and key in (*FIELDS, "Decision"):
            if key in positions:
                raise ValueError(f"Duplicate {key}")
            _line(value)
            positions[key] = i
        elif line.startswith("!["):
            match = IMAGE.fullmatch(line)
            if not match:
                raise ValueError("Invalid image link")
            images.append(match[1])
    if set(FIELDS) - positions.keys():
        raise ValueError("Incomplete feedback record")
    return lines, positions, tuple(images)


def load(vault: Path, name: str) -> Feedback:
    if "/" in name or not name.endswith(".md"):
        raise ValueError("Expected a root-level Markdown filename")
    path = _local(vault.resolve(strict=True), name)
    source = path.read_bytes()
    lines, positions, images = _parse(source)
    values = {key: lines[i].rstrip("\r\n").partition(": ")[2] for key, i in positions.items()}
    missing = tuple(link for link in images if not _local(path.parent, link).is_file())
    return Feedback(*(values[key] for key in FIELDS), values.get("Decision"),
                    images, missing, path, source)


def export(vault: Path, *, project: str, scene: str, object_ref: str, label: str,
           remark: str, decision: str | None = None, images=()) -> Feedback:
    """Copy explicitly selected images in input order, never replacing files."""
    root = vault.resolve(strict=True)
    identifier = str(uuid4())
    values = (identifier, project, scene, object_ref, label, remark)
    lines = [START, *(f"{key}: {_line(value)}" for key, value in zip(FIELDS, values))]
    if decision is not None:
        lines.append(f"Decision: {_line(decision)}")

    created = []
    try:
        for number, image in enumerate(images, 1):
            name = f"{identifier}-{number}{image.suffix}"
            target = _local(root, name)
            with image.open("rb") as src, target.open("xb") as dst:
                created.append(target)
                shutil.copyfileobj(src, dst)
            lines.extend(("", f"![View {number}]({name})"))
        note = root / f"{identifier}.md"
        with note.open("xb") as dst:
            created.append(note)
            dst.write(("\n".join([*lines, END, ""])).encode())
        return load(root, note.name)
    except Exception:
        for path in created:
            path.unlink(missing_ok=True)
        raise
