# Studio Vault for stock Blender

Build a standalone legacy add-on from this directory with
`python3 package_addon.py /tmp/studio_vault.zip`. Choose an unused path.
In Blender Preferences → Add-ons → Install from Disk, select the ZIP and
enable Studio Vault. No provider, external Python library or Obsidian plugin
is needed. Use a saved test project and a dedicated disposable vault.

1. In the 3D View sidebar open Studio Vault. Choose a vault directory, enter
   a single-line remark and optionally choose a pre-annotated PNG or JPEG.
2. Select one editable object in the Outliner and use its context menu →
   Studio Vault: Attach Feedback. The sidebar also supports the active object.
   This creates a new Markdown note with an independent copy of the attachment.
3. **Save the Blender project** to retain the scene and object UUID properties.
   The project key is local to the scene. Keep the displayed note filename.
   Duplicating a tagged object can produce ambiguous identities. These show
   as unlinked, and names are never used for automatic rebinding.
4. After reopening, choose the vault and enter the root-level note filename
   including the extension. Choose Open Note. Refresh reads changes while
   retaining a dirty draft. Compare it to the disk text before Save Edits.
   Cancel leaves the draft and disk alone. Open Note discards the draft.
   Missing images are identified by filename. Restore them and refresh.
5. Disable and remove Studio Vault in Preferences. UUID properties, the
   Markdown and copied images stay with the project and vault.

## Live acceptance

Run `python3 live.py` here for two offline, non-focused Blender sessions
with separate temporary profiles. Set BLENDER to your Blender executable
to override the default sibling release build. The harness installs the
ZIP, selects Cube using the real Outliner walk operator, exports feedback,
saves the project and disables the add-on. After a simulated external edit
it reopens the project and tests the controls, attachment, draft conflict,
missing image and ambiguous object, then disables the add-on again.

For cross-app acceptance use `python3 live.py create NEW_DIRECTORY`. Open
the generated Vault in Obsidian and save the remark **Shift left.** and
decision **Approved.** including final periods. Once saved, run
`python3 live.py verify NEW_DIRECTORY`. This intentionally exercises writes
and temporarily moves the test image. Only use the generated synthetic
workspace and avoid concurrent edits during verification. Remove the test
vault from Obsidian before disposing of the workspace.
