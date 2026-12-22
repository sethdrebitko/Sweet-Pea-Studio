# Sweet Pea Studio parallel work

All three tracks can proceed from this checkout. Each agent owns its directory, test instructions and one independently reviewable change at a time. The integration owner coordinates shared files, the launcher and edits to Blender itself. The checks run separately and none are startup dependencies.

| Owner | First check | Next independent deliverable | Acceptance |
| --- | --- | --- | --- |
| [Blender UI](blender/README.md) | Stock workspace and edit checks | Test the 2D Animation template and a Grease Pencil save/reopen cycle | Original strokes survive. Record the Blender revision and any input failures with both assistants absent. |
| [ChatGPT](chatgpt/README.md) | Offline Codex protocol check | Isolated opt-in browser sign-in prototype on Mac | Connect, cancel and disconnect without touching the user's existing Codex session. Track independent iPad and Vision Pro sign-in separately. |
| [Apple Intelligence](apple/README.md) | Foundation Models availability | Interpret a natural-language request for a shared Blender operation on device | Preview the requested operation. Keep manual controls available without network fallback. |
| Creative Operations | Shared request fixture | Preview, approve, cancel and undo a bounded Blender operation | Both providers use the same validation and approval rules. |
| Studio Vault | Synthetic Markdown note | Round-trip feedback between the standalone add-on and Obsidian | Text and linked images survive without AI or a personal vault. |
| Integration owner | [Stock launcher](open-stock-macos) | Test manual editing and optional suggestions side by side | Turning off custom controls preserves the current scene, frame, selection and unsaved edits. |

## Direction for each track

Follow the [Apple platform scope](../docs/adr/0001-apple-platform-scope.md) and [optional assistance](../docs/adr/0002-optional-assistance.md) decisions. The Mac is the initial test environment. Track actual device results separately from simulator or SDK checks.

- Blender Platform owns baseline creative workflows on all three Apple platforms. Record reproducible gaps and keep upstream read-only.
- ChatGPT starts with sign-in, then read-only scene awareness. Evaluate Blender's Python API for controlled operations toward multi-step creative tasks. Distinguish local inspection from permission to send data to a provider.
- Apple Intelligence starts with Foundation Models and App Intents. Evaluate other native features against concrete workflow gaps. Keep the manual path available when a capability is missing.

## Start stock Blender on a Mac

Run `./sweet_pea/open-stock-macos` from the checkout. Set `BLENDER_APP` to the full path of another Blender.app to override the sibling release build. This opens a separate factory session with automatic script execution disabled. Save work in the old window before reopening a project. The launcher cannot carry unsaved edits between processes. A future in-session toggle must meet the stronger acceptance test above.

## First integrated demonstration

1. Select an object in the Outliner and attach a remark and a framed viewport capture marked up with Grease Pencil. Keep feedback usable without AI.
2. Preview the context and choose an assistant. Show which inputs it can use. Require an explicit choice before sending anything externally.
3. Show a proposed change and its target. Cancellation leaves the scene untouched. Approval applies one reversible edit through [shared operations](../docs/adr/0003-shared-creative-operations.md). Verify undo.
4. Preserve the feedback and decision in a dedicated test vault. Reopen in Obsidian and Blender and verify the links and annotation.

Use “Select all lights” as an earlier shared test for both providers. Test a visible edit separately for the integrated demo. Start with one review cycle. Future automated visual review must expose artist-set iteration and resource limits, stop on cancellation or exhaustion and respect the same approvals.

## Parallel execution

The coordinator owns shared examples and integration. Start with synthetic fixtures, one common committed revision, separate task branches and isolated workspaces. Keep personal vaults, login sessions and private creative assets out of cloud tests.

| Track | Cloud work | Mac or physical device verification |
| --- | --- | --- |
| Platform | Review tablet changes, design regression cases | Stock UI, Grease Pencil persistence, Metal and device input |
| ChatGPT | Test sign-in state transitions with fake responses and context previews | Browser sign-in, cancellation and session isolation |
| Apple Intelligence | Test expected requests and unavailable-provider behavior against fixtures | Compile in Xcode, run Foundation Models and App Intents |
| Creative Operations | Own validation, permission and cancellation tests independent of Blender | Exercise Blender edits, undo and recovery |
| Studio Vault | Own Markdown and attachment round trips using temporary files | Verify plugin behavior in Obsidian and stock Blender |

Start with two cloud tasks (Creative Operations and Studio Vault) alongside one local Platform check. Queue native builds and simulator runs one at a time on the M1. Compare setup time, test results, usage and local rework before increasing concurrency. Defer full Blender builds for provider-only work. Record revision, environment and unverified behaviors on each handoff.

### Reusable cloud environment

Start with one shared configuration for the two portable tasks. It should include the Sweet Pea repository, Git, Python 3 and Node.js with npm. Use the project's pinned versions when present. Add dependencies only when the relevant tests require them. No full Blender build, Apple SDKs, personal accounts or production assets are needed for this pilot. Avoid downloading LFS objects for these text-only tasks when checkout settings allow.

Before work, verify the assigned base commit and the presence of AGENTS.md and sweet_pea/README.md. A task on main may lack the foundation files. Verify Python and Node versions and run the ticket's focused tests. Use separate workspaces, branches and build output. Never reuse an active working directory across tasks.

- Creative Operations owns sweet_pea/operations/. Test the proposed targets of a light selection against a synthetic scene, including no lights, cancellation and a stale target. No Blender import should be required for these tests.
- Studio Vault owns sweet_pea/vault/. Round-trip an object remark and linked synthetic image through a temporary vault without losing unrelated Markdown. Require neither provider nor a running Obsidian instance.
- Blender Platform owns sweet_pea/blender/. Use the existing Mac build to test Grease Pencil drawing data through save and reopen in a temporary project. Report interactive input separately.

Compare time to the first test, reported usage where available and local rework for initial and repeated runs. Split environments only for incompatible dependencies, access needs or measured setup costs.

## Studio Vault

Follow the [vault boundary](../docs/adr/0004-studio-vault.md). Use synthetic notes before designing multi-user coordination. Defer distribution and funding decisions. Provider work can proceed without either plugin.

## Upstream and public work

Reproduce general UI defects on unmodified Blender first. Keep the smallest fix and regression test together in a separate branch based on the matching upstream revision. Exclude Sweet Pea branding, assistant code and planning files. Attach reproduction steps and input/device details for maintainers. Keep product-specific changes here.

Keep public engineering work low-profile. Defer announcements, demo posts and fundraising promotion until after initial Apple outreach. Keep unpublished creative work and personal knowledge in separate private repositories.

For a later public project update, show the same shot in stock Blender and the optional workflow. Credit Blender and link to the [Blender Development Fund](https://fund.blender.org/). Keep any Sweet Pea funding separate. For an Apple lab request, bring the same small scene, a recording and a specific test question, such as whether a second viewpoint stays readable while moving around the set. Measure the M1 baseline before asking for comparison hardware.
