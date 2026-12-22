# SPDX-License-Identifier: GPL-2.0-or-later

import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from sweet_pea.vault import feedback

EXAMPLE = Path(__file__).with_name("example")


class RoundTrip(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.vault = self.root / "Test Vault"
        self.vault.mkdir()
        self.fields = dict(project="Paper Harbor", scene="Pier", object_ref="prop-07",
                           label="Beacon", remark="Raise the lamp.")

    def test_external_edit_save_and_move(self):
        inputs = []
        for view in ("side", "front"):
            folder = self.root / view
            folder.mkdir()
            image = folder / "view.svg"
            shutil.copyfile(EXAMPLE / f"{view}.svg", image)
            inputs.append(image)
        expected = [image.read_bytes() for image in inputs]
        self.assertNotEqual(*expected)
        original = feedback.export(self.vault, **self.fields, images=inputs)
        for image in inputs:
            image.unlink()

        note = original.path
        external = note.read_text().replace("Raise the lamp.", "Raise it ½ m.\nDecision: Trial")
        external = external.replace("Label:", "Color: amber\nLabel:")
        external = external.replace("View 1", "Side elevation")
        external = ("---\ntags: [review]\n---\nRemark: unrelated\n" + external
                    + "\n[Other review](other.md)\n![Sketch](other.svg)")
        source = external.replace("\n", "\r\n").encode()
        note.write_bytes(source)
        with self.assertRaisesRegex(RuntimeError, "Reload"):
            original.save(remark="Stale", decision=None)
        self.assertEqual(note.read_bytes(), source)

        edited = feedback.load(self.vault, note.name)
        self.assertEqual((edited.remark, edited.decision), ("Raise it ½ m.", "Trial"))
        edited.save(remark=edited.remark, decision="Approved")
        self.assertEqual(note.read_bytes(), source.replace(b"Trial", b"Approved"))
        moved = self.vault.rename(self.root / "Archive")
        renamed = (moved / note.name).rename(moved / "review.md")
        result = feedback.load(moved, renamed.name)
        self.assertEqual(result.id, original.id)
        for key, value in self.fields.items():
            if key != "remark":
                self.assertEqual(getattr(result, key), value)
        self.assertEqual((result.remark, result.decision), ("Raise it ½ m.", "Approved"))
        self.assertEqual(result.images, original.images)
        self.assertEqual(result.missing, ())
        self.assertEqual([(moved / link).read_bytes() for link in result.images], expected)

    def test_text_only(self):
        record = feedback.export(self.vault, **self.fields)
        self.assertEqual(record.images, ())
        self.assertIsNone(record.decision)
        updated = record.save(remark="Leave it.", decision="Keep")
        self.assertEqual((updated.remark, updated.decision), ("Leave it.", "Keep"))
        self.assertIsNone(updated.save(remark=updated.remark, decision=None).decision)
        self.assertEqual(list(self.vault.resolve().iterdir()), [record.path])

    def test_sample_missing_view(self):
        shutil.copytree(EXAMPLE, self.vault, dirs_exist_ok=True)
        record = feedback.load(self.vault, "review.md")
        self.assertEqual(record.images, ("front.svg", "side.svg"))
        self.assertEqual(record.missing, ())
        (self.vault / "front.svg").unlink()
        refreshed = feedback.load(self.vault, "review.md")
        self.assertEqual(refreshed.missing, ("front.svg",))
        self.assertEqual(refreshed.remark, record.remark)
        self.assertEqual(refreshed.save(remark="Check", decision=None).images, record.images)

    def test_reject_invalid_records_and_paths(self):
        note = self.vault / "review.md"
        sample = (EXAMPLE / note.name).read_text()
        (self.vault / "escape").symlink_to(self.root, target_is_directory=True)
        for link in ("../front.svg", "/front.svg", "C:/front.svg", "escape/front.svg",
                     "https://example.org/front.svg", "%2e%2e/front.svg", r"..\front.svg"):
            with self.subTest(link=link), self.assertRaises(ValueError):
                note.write_text(sample.replace("front.svg", link))
                feedback.load(self.vault, note.name)
        for invalid in (sample.replace("vault:1", "vault:2"), sample + sample):
            note.write_text(invalid)
            with self.assertRaises(ValueError):
                feedback.load(self.vault, note.name)
        with self.assertRaises(ValueError):
            feedback.load(self.vault, "../review.md")

    def test_exclusive_copy_and_cleanup(self):
        existing = self.vault / "fixed-2.svg"
        existing.write_bytes(b"keep")
        with patch.object(feedback, "uuid4", return_value="fixed"), self.assertRaises(FileExistsError):
            feedback.export(self.vault, **self.fields, images=[EXAMPLE / "front.svg"] * 2)
        self.assertEqual(existing.read_bytes(), b"keep")
        self.assertEqual(list(self.vault.iterdir()), [existing])

    def test_invalid_update_leaves_note_intact(self):
        record = feedback.export(self.vault, **self.fields, decision="Review")
        original = record.path.read_bytes()
        for remark in (" ", "Raise\nID: new", "Raise\r"):
            with self.assertRaises(ValueError):
                record.save(remark=remark, decision=None)
        self.assertEqual(record.path.read_bytes(), original)

    def test_cancel_and_refresh_keep_the_other_edit(self):
        original = feedback.export(self.vault, **self.fields)
        other = feedback.load(self.vault, original.path.name)
        saved = other.save(remark="Other edit", decision="Keep it")
        content = saved.path.read_bytes()
        with self.assertRaises(feedback.Conflict):
            original.save(remark="My draft", decision=None)
        self.assertEqual(original.remark, "Raise the lamp.")
        self.assertEqual(original.path.read_bytes(), content)
        self.assertEqual(original.refresh(), saved)
        self.assertEqual(original.path.read_bytes(), content)
        saved.path.write_bytes(content.replace(saved.id.encode(), b"replacement"))
        with self.assertRaises(feedback.Conflict):
            original.refresh()
        saved.path.unlink()
        with self.assertRaises(feedback.Conflict):
            original.save(remark="Recover", decision=None)
        self.assertFalse(saved.path.exists())

    def test_exact_object_identity_only(self):
        record = feedback.export(self.vault, **self.fields)
        match = ("Paper Harbor", "Pier", "prop-07")
        others = [("Paper Harbor", "Deck", "prop-07"), ("Other", "Pier", "prop-07"),
                  ("Paper Harbor", "Pier", "Beacon")]
        self.assertIsNone(record.resolve_index(others))
        self.assertEqual(record.resolve_index([*others, match]), 3)
        self.assertIsNone(record.resolve_index([match, *others, match]))
        self.assertEqual(record.remark, "Raise the lamp.")

    def test_future_version_stays_readable_without_link_resolution(self):
        note = self.vault / "future.md"
        text = "<!-- studio-vault:2 -->\nRemark: Keep\n![View](../x.svg)\n<!-- /studio-vault -->"
        note.write_text(text)
        with self.assertRaises(feedback.UnsupportedVersion) as caught:
            feedback.load(self.vault, note.name)
        self.assertEqual(caught.exception.text, text)
        self.assertEqual(note.read_text(), text)

    def test_symlink_escapes_never_write(self):
        outside = self.root / "private.svg"
        outside.write_bytes(b"unselected")
        link = self.vault / "link.svg"
        link.symlink_to(outside)
        with self.assertRaises(ValueError):
            feedback.export(self.vault, **self.fields, images=[link])
        record = feedback.export(self.vault, **self.fields, images=[EXAMPLE / "side.svg"])
        original = record.path.read_bytes()
        image = self.vault / record.images[0]
        image.unlink()
        image.symlink_to(outside)
        with self.assertRaises(ValueError):
            record.save(remark="Do not write", decision=None)
        self.assertEqual(record.path.read_bytes(), original)
        image.unlink()
        moved = self.vault.rename(self.root / "Moved")
        self.vault.symlink_to(moved, target_is_directory=True)
        with self.assertRaises(ValueError):
            record.save(remark="Wrong root", decision=None)
        with self.assertRaises(ValueError):
            record.refresh()
        self.assertEqual((moved / record.path.name).read_bytes(), original)
        self.assertEqual(outside.read_bytes(), b"unselected")

    def test_duplicate_display_names_and_redirected_note(self):
        first = feedback.export(self.vault, **self.fields)
        second = feedback.export(self.vault, **{**self.fields, "object_ref": "prop-08"})
        self.assertEqual(first.label, second.label)
        candidates = [(r.project, r.scene, r.object_ref) for r in (second, first)]
        self.assertEqual(first.resolve_index(candidates), 1)
        outside = self.root / "outside.md"
        original = first.path.read_bytes()
        first.path.rename(outside)
        first.path.symlink_to(outside)
        with self.assertRaises(ValueError):
            first.save(remark="Redirect", decision=None)
        self.assertEqual(outside.read_bytes(), original)
