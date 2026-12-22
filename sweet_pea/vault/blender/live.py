# SPDX-License-Identifier: GPL-2.0-or-later
"""Launch isolated live Blender processes for the Studio Vault acceptance test."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

folder = Path(__file__).resolve().parent
default = folder.parents[3] / "build_sweet_pea/release/bin/Blender.app/Contents/MacOS/Blender"


def run(root, phase):
    marker = Path(root) / ".studio-vault-synthetic"
    if phase == "create":
        marker.touch(exist_ok=False)
    elif not marker.is_file() or marker.is_symlink():
        raise ValueError("Use only a synthetic workspace created by this harness.")
    work = Path(tempfile.mkdtemp(dir=root))
    env = dict(os.environ, HOME=str(work), TMPDIR=str(work), BLENDER_USER_RESOURCES=str(work))
    package = work / "studio_vault.zip"
    subprocess.run([sys.executable, folder / "package_addon.py", package], check=True)
    subprocess.run([os.environ.get("BLENDER", str(default)), "--factory-startup",
                    "--offline-mode", "--no-window-focus", "--python-exit-code", "1",
                    "--python", folder / "check_live.py", "--", phase, package],
                   check=True, env=env, timeout=60)
    assert (work / "passed").read_text() == phase


if __name__ == "__main__":
    if len(sys.argv) == 1:
        with tempfile.TemporaryDirectory() as root:
            run(root, "create")
            note, = (Path(root) / "Vault").glob("*.md")
            note.write_text(note.read_text().replace("Review the marked area.", "Shift left.\nDecision: Approved."))
            run(root, "verify")
    elif len(sys.argv) == 3 and sys.argv[1] in ("create", "verify"):
        target = Path(sys.argv[2]).resolve()
        if sys.argv[1] == "create":
            target.mkdir()
        run(target, sys.argv[1])
    else:
        sys.exit("Use live.py [create|verify dedicated-test-directory]")
