# SPDX-License-Identifier: GPL-2.0-or-later
"""Verify the two allowed edits against a captured Blender fixture."""
import hashlib
from pathlib import Path
import sys


def check(directory):
    root = Path(directory)
    original, = (root / "before").glob("*.md")
    attachment, = (root / "before").glob("*.png")
    vault = root / "work" / "Vault"
    edited, = vault.glob("*.md")
    image, = vault.glob("*.png")
    source = original.read_bytes()
    marker = b"Remark: Review the marked area.\n"
    if source.count(marker) != 1 or b"Decision:" in source:
        raise ValueError("Expected an unedited Blender create fixture")
    if f"![View 1]({attachment.name})".encode() not in source:
        raise ValueError("Original note does not link to the captured image")
    expected = source.replace(marker, b"Remark: Shift left.\nDecision: Approved.\n")
    if edited.name != original.name or edited.read_bytes() != expected:
        raise ValueError("Expected only the agreed remark and decision edits")
    if image.name != attachment.name or image.read_bytes() != attachment.read_bytes():
        raise ValueError("The attachment was renamed or changed")
    print("PASS", edited.name, "PNG SHA-256", hashlib.sha256(image.read_bytes()).hexdigest())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 check_exchange.py RUN_DIRECTORY")
    check(sys.argv[1])
