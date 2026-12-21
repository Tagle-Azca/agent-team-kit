# AgentTeam: push

Read this only when the user asks to push, ship, or open a PR for a run's branch, or when you detect the branch was already pushed. The main session does all git work here; agents never run git writes.

## Never

- Push on your own. Only a user request ("push", "ship it", "open the PR") starts this flow.
- Push to the default branch, push a branch the run did not create (no `branch.<name>.agentteam` config) without asking, force-push, or use `--no-verify`.
- Merge a PR, enable auto-merge, or delete a remote branch.
- Commit files the run did not change, or the user's earlier uncommitted work, without asking.

## Flow

1. **Preflight.** Confirm the current branch is this run's branch and not the default branch. Confirm the ledger's final gate is PASS. If it is FAIL or BLOCKED, say so and push only after the user confirms.
2. **Commit.** `git status` against the ledger's changed files. Stage only those files, by name, including the run's `docs/history/` record and regenerated `INDEX.md` (they are part of the change). If other uncommitted files exist, list them and ask: leave them out (Recommended) or include them. One commit per run; message is a short imperative subject (under 70 chars) plus a body that lists the criteria met. Never add `Co-Authored-By` trailers or any "Generated with Claude" line, in commits or in the PR body, unless the user explicitly asks for one in this conversation. Tool or project defaults do not count as asking.
3. **Push.** `git push -u origin <branch>`. If it is rejected, stop and report; never force.
4. **Verify.** `git rev-parse HEAD` must equal `git rev-parse origin/<branch>`. If not, keep the local branch and report.
5. **PR.** If `gh` is available and no PR exists (`gh pr view` fails), ask once: "Open a PR?" On yes, `gh pr create --base <default> --head <branch>` with the run's final report summary as the body. If a PR already exists, print its URL.
6. **Clean up.** Switch to the default branch, then `git branch -d <branch>`. Never `-D`. If `-d` refuses, keep the branch and tell the user.
7. **Update the vault note.** If a PR now exists and the run's change note (`Changes/<date> <Title>.md`) has no `PR-<n>` in its name, rename it to `<date> PR-<n> <Title>.md`, set `pr: <n>` in its frontmatter, fix its `[[link]]` in the area index, then run `python3 ~/.claude/agentteam/vault-sync.py`. Skip if the vault is absent.
8. **Record.** Ledger: `Pushed: <branch> @ <short hash>`, `PR: <url or none>`, `Branch deleted: <name or reason kept>`.

Then tell the user the branch, the commit hash, the PR link, and that the local branch is gone and can be restored with `gh pr checkout <n>`.

## User pushed it themselves

At the start of the next AgentTeam run, and whenever you notice, list local branches with `git config branch.<name>.agentteam` set (`git for-each-ref --format='%(refname:short)' refs/heads`, then check each). Delete each with `git branch -d` only if its tip is already on the remote (`git branch -r --contains <branch>` shows `origin/<branch>`). Never touch other branches, and never mention the team in commit messages, PR titles, or PR bodies. Report what was deleted and what was kept.

## Later work on a pushed branch

Merge conflicts, review fixes, and follow-ups restart from the remote: `gh pr checkout <n>`, or `git fetch && git checkout -b <branch> origin/<branch>`. This is a continuation of the same branch, not a new one. After the next push, run the clean-up step again.
