# Sweet Pea Studio parallel work

All three tracks can proceed from this checkout. Each agent owns its directory, test instructions and one independently reviewable change at a time. The integration owner coordinates shared files, the launcher and edits to Blender itself. The checks run separately and none are startup dependencies.

| Owner | First check | Next independent deliverable | Acceptance |
| --- | --- | --- | --- |
| [Blender UI](blender/README.md) | Stock workspace and edit checks | Test the 2D Animation template and a Grease Pencil save/reopen cycle | Original strokes survive. Record the Blender revision and any input failures with both assistants absent. |
| [ChatGPT](chatgpt/README.md) | Offline Codex protocol check | Isolated opt-in browser sign-in prototype on Mac | Connect, cancel and disconnect without touching the user's existing Codex session. Track independent iPad and Vision Pro sign-in separately. |
| [Apple Intelligence](apple/README.md) | Foundation Models availability | Suggest a shot title from one selected note on device | Show an editable suggestion or keep manual entry available. No account or network fallback. |
| Integration owner | [Stock launcher](open-stock-macos) | Test manual editing and optional suggestions side by side | Turning off custom controls preserves the current scene, frame, selection and unsaved edits. |

## Start stock Blender on a Mac

Run `./sweet_pea/open-stock-macos` from the checkout. Set `BLENDER_APP` to the full path of another Blender.app to override the sibling release build. This opens a separate factory session with automatic script execution disabled. Save work in the old window before reopening a project. The launcher cannot carry unsaved edits between processes. A future in-session toggle must meet the stronger acceptance test above.

## First shared demo

Use a synthetic note such as “The brass lamp flashes twice above the fork in the passage.” Start with a manually editable shot title. Each provider can independently offer a suggestion from that note. Show the chosen provider and what it receives. Only send the selected text after the artist chooses the provider. Apply a change only on confirmation and support undo. No provider receives a whole scene or executes generated code for this test.

Test with neither provider, each alone, then both. Simulate cancellation and unavailability. A failure must preserve the draft and leave the standard editors usable. Repeat on iPad and Vision Pro with the Mac off before claiming independent support. ChatGPT image generation is a separate capability to verify.

## Upstream and public work

Reproduce general UI defects on unmodified Blender first. Keep the smallest fix and regression test together in a separate branch based on the matching upstream revision. Exclude Sweet Pea branding, assistant code and planning files. Attach reproduction steps and input/device details for maintainers. Keep product-specific changes here.

For a public project update, show the same shot in stock Blender and the optional workflow. Credit Blender and link to the [Blender Development Fund](https://fund.blender.org/). Keep any Sweet Pea funding separate. For an Apple lab request, bring the same small scene, a recording and a specific test question, such as whether a second viewpoint stays readable while moving around the set. Measure the M1 baseline before asking for comparison hardware.
