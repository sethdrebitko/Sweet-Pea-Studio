# Studio Vault for Obsidian desktop

Use a dedicated test vault and stock Obsidian desktop. No account, Blender installation, remote service or build tool is needed. The plugin reads only the active root-level feedback note and its linked local views.

## Install

Run these commands from this directory, replacing the vault path. Use a new destination. If it already exists, back it up before installing.

```sh
vault="/path/to/test-vault"
plugin="$vault/.obsidian/plugins/studio-vault"
mkdir -p "$vault/.obsidian/plugins"
mkdir "$plugin" && cp manifest.json "$plugin/" && cat review.js plugin.js > "$plugin/main.js"
```

Copy the contents of the sibling example directory into the empty vault root. Open this test vault and enable Studio Vault in Settings → Community plugins. Review the plugin source before enabling it. Do not enable plugins in unrelated vaults.

## Verify

1. Open review.md. Run **Studio Vault → Review active feedback** from the command palette. Inspect both annotated views. Update Remark and Decision and save. Blank Decision removes that field.
2. Reopen the note in a text editor. Verify that only those lines changed. Check the identifier, links and surrounding prose.
3. With the dialog open, change the file externally and try saving the draft. Expect a conflict. Cancel leaves the draft intact. Refresh shows the latest values above your draft. Reconcile manually before saving. Close to discard the draft.
4. Move front.svg out of the vault and reopen the dialog. The missing view should be identified, with text and the other view still available. Restore the image.
5. Disable Studio Vault. Inspect the original Markdown and both attachments in Obsidian. Remove only the installed studio-vault plugin directory. Notes and images remain in place.

For portable tests run `node --test review.test.js`. See the [record format](../README.md). Field values occupy one line. Use the plugin in a trusted local test vault. Changes use Obsidian's file processing and compare the note to the opened text. No lock coordinates simultaneous writes from other apps.
