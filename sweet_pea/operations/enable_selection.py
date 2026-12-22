"""Enable the optional Sweet Pea panel until Blender exits."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sweet_pea.operations import blender

blender.register()
