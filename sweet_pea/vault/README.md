# Studio Vault feedback v1

Copy the entire [example](example/) directory to a temporary location. Both
plugin owners can use [review.md](example/review.md) and the two synthetic SVG
views as a shared fixture. The red marks show the proposed lamp position.
Edit the remark in a text editor, reload, change the decision and move the
directory together. The ID and links should still match the original.

## Markdown contract

A UTF-8 Markdown note at the vault root contains one block bounded by
`<!-- studio-vault:1 -->` and `<!-- /studio-vault -->` on separate lines.
The number is the format version. Read fields by exact case-sensitive key
followed by a colon and one space. Each value occupies one nonblank line.
Each required field occurs once.

| Field | Meaning |
| --- | --- |
| ID | Opaque stable record identifier. Generate a UUID once on export. Keep it when moving or renaming the note. |
| Project | Project reference |
| Scene | Scene reference within that project |
| Object | Object reference within that scene |
| Label | Human-readable object name. Leave ambiguous references unlinked even if the label matches. |
| Remark | Artist's feedback |
| Decision | Optional outcome. Omit the line when undecided. |

Inside the block, each line starting with `![` is a standalone inline image
such as `![Front view](views/front.svg)`. Read these lines in file order.
Omit all image lines for text-only feedback. Alt text cannot contain a closing
bracket. Use literal note-relative paths with forward slashes. Each component
starts with an ASCII letter, digit, underscore or hyphen and can also contain
internal dots. Use the same naming rules for the note with an `.md` suffix.
No symlinks, absolute paths, parent traversal, URLs or encoded paths.
Missing files appear in `missing` and their links survive saving.

Keep prose, front matter, unknown fields and unrelated links intact. Only
the two editable field lines (Remark and Decision) change on save. Reject
unsupported versions, incomplete records and duplicate recognized fields.
The markers and field syntax are reserved inside this format. The reader
uses literal lines and does not interpret Markdown nesting or code fences.

## Python reference workflow

Run from the repository root with Python 3.10+ and its standard library.

```sh
python3 -B -m unittest -v sweet_pea.vault.test_feedback
```

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from sweet_pea.vault import feedback

sample = Path("sweet_pea/vault/example")
with TemporaryDirectory() as folder:
    vault = Path(folder)
    note = feedback.export(
        vault, project="Paper Harbor", scene="Pier", object_ref="prop-07",
        label="Beacon", remark="Raise the lamp.",
        images=[sample / "front.svg", sample / "side.svg"],
    )
    # After an external edit, refresh before saving.
    latest = feedback.load(vault, note.path.name)
    saved = latest.save(remark=latest.remark, decision="Try a taller post.")
```

Supply an existing dedicated vault and explicitly selected, pre-annotated
image files. Export copies bytes under unique names without overwriting
files. Omit `images` for text only. Use the returned snapshot after saving.
A stale save raises `RuntimeError`. Cancel or reload and review the edits.
The check before replacement assumes sequential editing and provides no
lock against simultaneous writers. This fixture exercises file interchange
only. Desktop rendering and object resolution require separate live checks.
