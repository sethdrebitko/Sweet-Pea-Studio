# GitHub Issues

Use [Sweet Pea Studio Issues](https://github.com/sethdrebitko/Sweet-Pea-Studio/issues) for new specs, implementation tickets and Wayfinder maps. The repository is public. Keep existing local `.scratch/` notes private. Do not copy private story material, account data or credentials into issues. Publish only when authorized.

**PRs as a request surface: no.**

## GitHub CLI

Pin the target explicitly in every session. Never infer the target from a fork or Blender remote. Replace example variables with the selected ticket, label or prepared content. Run write commands individually as needed.

```sh
repo=sethdrebitko/Sweet-Pea-Studio
gh issue list -R "$repo" --state open --json number,title,labels,assignees,url
gh issue view "$n" -R "$repo" --json title,body,comments,labels,assignees,state
gh issue create -R "$repo" --title "$title" --body-file "$body_file"
gh issue edit "$n" -R "$repo" --add-label "$new_label" --remove-label "$old_label"
gh issue comment "$n" -R "$repo" --body-file "$comment_file"
gh issue close "$n" -R "$repo" --comment "$resolution"
```

## Parallel implementation

1. Give each ticket its parent spec, observable outcome, acceptance checks, owned paths and dependencies. Use one coordinator for shared files and integration. The Blender, ChatGPT and Apple tracks can run independently where paths and dependencies allow.
2. Create tickets before wiring dependencies. Use the numeric database ID of the blocking issue. For example, with the issue numbers in `blocker` and `n` and the repository variable above, run

   ```sh
   id=$(gh api "repos/$repo/issues/$blocker" --jq .id)
   gh api --method POST "repos/$repo/issues/$n/dependencies/blocked_by" -F issue_id="$id"
   ```

3. Select open, unassigned tickets with no open blockers. Check `gh api "repos/$repo/issues/$n" --jq .issue_dependencies_summary.blocked_by`. If dependencies are unavailable, record `Blocked by: #123` in the body and check every referenced issue individually. Missing data alone does not establish readiness.
4. Claim before work with `gh issue edit "$n" -R "$repo" --add-assignee @me`. When agents share an account, the coordinator serializes claims and dispatches each ticket once. Track the agent, branch and worktree for each claim. Recheck ownership before starting.
5. Use a fresh context per ticket. Worktrees inherit committed files only. Check the common base for agent docs and required probes before dispatch. Return test evidence, remaining risks and any shared edits to the coordinator. Verify acceptance before closing. Release abandoned claims.

## Review and visibility

For assigned implementation tickets, implement, test and open a draft pull request in Sweet Pea Studio against the designated integration branch. Include evidence, limitations and the linked ticket. The integration reviewer escalates consequential product choices. No automatic merging or upstream submissions.

Branches, issues and draft pull requests here are public. Use synthetic examples. Keep personal notes and production assets in separate private repositories. Defer promotional activity until after initial Apple outreach.

## Wayfinding operations

- Use a parent issue labelled `wayfinder:map`. Label children `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling` or `wayfinder:task`. Create any missing Wayfinder labels when setting up an authorized map.
- Link children with `gh api --method POST "repos/$repo/issues/$map/sub_issues" -F sub_issue_id="$child_id"` using the child's database ID. If unavailable, maintain a task list on the map and a `Part of #123` line on each child.
- List children with `gh api --paginate "repos/$repo/issues/$map/sub_issues"` or read the task list. Choose the first open, unblocked, unassigned child in map order. Use the same dependency and claim rules as implementation tickets.
- Post the decision as a comment, close the child and append a short gist and named link to the map's Decisions so far. Serialize map updates and reread before editing to preserve other agents' work.
