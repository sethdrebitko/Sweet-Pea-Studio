# SPDX-License-Identifier: GPL-2.0-or-later
"""Bundle the portable contract and Blender UI as a legacy add-on."""
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    with ZipFile(sys.argv[1], "x", ZIP_DEFLATED) as archive:
        archive.write(here / "addon.py", "studio_vault/__init__.py")
        archive.write(here.parent / "feedback.py", "studio_vault/feedback.py")
