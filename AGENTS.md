## Agent skills

### Issue tracker

Use GitHub Issues in `sethdrebitko/Sweet-Pea-Studio` only. See [issue tracking and claims](docs/agents/issue-tracker.md).

### Triage labels

Use the five standard roles in [triage labels](docs/agents/triage-labels.md).

### Domain docs

Use the single glossary and decision records described in [domain docs](docs/agents/domain.md).

## Parallel work and Blender compatibility

- Start from a common revision containing the files needed by the ticket. Give each active ticket a separate `codex/` branch, worktree and build directory. Coordinate shared edits through one owner.
- Keep stock Blender usable without AI, network access or custom controls. Follow the [parallel development plan](sweet_pea/README.md) and run the [stock checks](sweet_pea/blender/README.md) for Blender changes. Report the revision, tests and any hardware gaps.
- Keep product-specific code in `sweet_pea/` where practical. Reproduce general defects on stock Blender and isolate minimal fixes and tests from branding, integrations and unrelated formatting.
- Treat Blender and other upstream projects as read-only. Do not push, file issues, comment, send patches or open pull requests upstream without future explicit authorization. Preserve the disabled push URL on `lfs-fallback`.
