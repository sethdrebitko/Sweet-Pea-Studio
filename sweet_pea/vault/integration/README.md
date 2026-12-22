# Blender and Obsidian round trip

Run this Mac acceptance check with both assistants disconnected. Use a fresh, synthetic vault only. The Blender verifier temporarily edits the note, moves its image and restores both. Avoid concurrent editing.

## Prerequisites

Use the same Studio Vault format revision for both integrations. This runbook depends on [Blender PR #19](https://github.com/sethdrebitko/Sweet-Pea-Studio/pull/19) and [Obsidian PR #20](https://github.com/sethdrebitko/Sweet-Pea-Studio/pull/20). Until both land, point the first two variables below at the respective plugin directories in their separate checkouts. Run the commands from the root containing this runbook. Set `BLENDER` to the executable if the usual sibling release build is unavailable.

## 1. Create the feedback in Blender

```sh
blender_dir=sweet_pea/vault/blender
obsidian_dir=sweet_pea/vault/obsidian
check=sweet_pea/vault/integration/check_exchange.py
run=$(mktemp -d /private/tmp/studio-review.XXXXXX)
vault="$run/work/Vault"
python3 "$blender_dir/live.py" create "$run/work"
mkdir "$run/before"
cp "$vault"/*.md "$vault"/*.png "$run/before/"
echo "$vault"
```

Expect a windowed factory session to install the add-on, attach a remark and marked PNG to Cube via the Outliner, save the project and disable the add-on. Confirm the output reports a successful export and disable. The optional negative control `python3 "$check" "$run"` should fail now because the original remark is still present.

## 2. Review the actual exported note

Install the plugin into the newly printed vault only. Do not copy any example notes.

```sh
plugin="$vault/.obsidian/plugins/studio-vault"
mkdir -p "$vault/.obsidian/plugins"
mkdir "$plugin" && cp "$obsidian_dir/manifest.json" "$plugin/" &&
  cat "$obsidian_dir/review.js" "$obsidian_dir/plugin.js" > "$plugin/main.js"
```

Open that folder as a vault in Obsidian desktop and enable Studio Vault there. Open its only Markdown file and run **Studio Vault → Review active feedback**. Check the annotated 128 × 128 image. Change Remark to **Shift left.** and Decision to **Approved.** including both periods. Save, disable the plugin and switch to Reading view. Check the revised text and embedded PNG remain readable. Close the test vault before continuing.

## 3. Reopen and verify

```sh
python3 "$check" "$run" &&
  python3 "$blender_dir/live.py" verify "$run/work" &&
  python3 "$check" "$run"
```

Both comparisons must pass with the same image digest. The verifier accepts only the agreed two edits, preserving every other byte including project, scene, object and record identities. Blender reopens the project in a fresh window, verifies the active object and linked image, exercises conflict handling, temporarily removes the image, checks the missing filename and retained remark, then restores the image and refreshes. Expect successful disk checks and add-on disable.

For a manual inspection, open the generated demo.blend with the Blender add-on, choose the same vault and note, and use Open Note. Move the PNG outside the vault and refresh. Confirm the missing filename is shown and the remark remains. Restore it and refresh. Disable and remove the add-on in that test session. Reopen the Markdown in Obsidian with the plugin disabled and inspect the restored image.

Remove the test vault from Obsidian’s vault switcher. The generated Blender profiles, plugin files, project, vault and baselines are disposable. Discard only this run’s temporary folder after reviewing the evidence.

## Observed evidence

macOS 27.2.1 arm64, Blender 5.4.0 Alpha `b3f6b00740bd`, Obsidian 1.14.4. Both drafts share base `80057e8c219`. Two fresh runs passed, first from sibling checkouts and again from a single temporary snapshot containing the base feedback module, Blender `fcc44a19ec6` and Obsidian `12074c01ea5`. No upstream merge was involved.

The live run used Blender operators and a temporary Obsidian test driver invoking the registered review command and dialog methods. No physical pointer input was tested. The second run rejected the original unedited note, rendered the 128 × 128 PNG in the plugin and in ordinary Reading view after disable, and preserved the saved text through Blender’s missing-image and restoration checks. Stock Blender workspace checks passed.

- Record `a495d057-3ef4-4802-84f6-22eb50fd450a`
- Cube reference `ec198a77-5302-42ce-a399-6759c38cdbc7`
- PNG SHA-256 before and after both apps `ff9745bc86d87273932bd2ce8f331c5220741e981da9d7eeb7c596a8f83c1efe`

Generated IDs vary. Compare against the current run’s captured files.
