# AgentTeam: parallel Coders (2 or 3 lanes)

Read this only when the work splits into pieces that can be built at the same time (see AgentTeam.md section 3).

## When

- **2 or 3 lanes, never more.** A lane is a Coder (or `team-ui-engineer` when the lane is mainly screens) that owns a disjoint set of files.
- Split only when ALL hold: (1) each lane's files can be named up front, (2) no file is written by two lanes, (3) no lane needs another lane's output to start, or their meeting point is fixed in `CONTRACT.md` first. Typical splits: backend + frontend ("create the login"); two independent features in one request; one mechanical change cut into disjoint folder groups.
- If any condition fails, use one Coder. Never split one feature's chain of steps, and never put a shared file (lockfile, shared types, env example, root config) in two lanes: exactly one lane owns it.
- Decide from the request plus the workspace, not keywords alone.

## Steps

1. **Manifest.** Write `.agentteam/LANES.md` (main session; Architect when dispatched): one line per lane, `<lane>: <path> <path> ...`, where a path ending in `/` owns that whole folder. Every file any lane may write is listed; everything else is off limits. For a lane pair that exchanges data (API + screen), also write `.agentteam/CONTRACT.md`: endpoints, request/response shapes, status and error codes, auth/session mechanism.
2. **Validate.** Run `~/.claude/agentteam/lane-check.sh validate .agentteam/LANES.md`. Any `OVERLAP` line means fix the manifest or drop to one Coder. Do not dispatch until it prints OK.
3. **Isolate.** Needs a git repo with a recorded checkpoint commit. For each lane: `git worktree add .agentteam/lanes/<run-id>/<lane> -b <branch>-<lane> <checkpoint>`. The run ID in the path keeps a stopped run's worktrees from colliding; if `-b` fails because the branch exists, stop and ask. No git: use one Coder. Uncommitted user changes are not in the worktrees: tell the user, and if the lanes need those changes, use one Coder.
4. **Dispatch** all lanes in the same message so they run in parallel. Each assignment names its lane and its worktree's absolute path, and says: "Work only inside `<worktree path>` and only on your lane's files (`LANES.md`). Do not read or write the other lanes' worktrees. Write your report to `<absolute main repo>/.agentteam/code-round-N-<lane>.md`. Follow `CONTRACT.md` exactly. Run formatters, linters, and tests only on your lane's files."
5. **Verify each lane before merging.** For every lane run `lane-check.sh files .agentteam/LANES.md <lane> <worktree> <checkpoint>`. Any `OUTSIDE LANE` line fails that lane: send it back (one repair, inside the mode's allowance) or revert the stray file yourself.
6. **Merge.** The main session commits each lane's work in its worktree: `git -C <worktree> add -A`, then `git -C <worktree> -c user.name=<name> -c user.email=<email> commit -m "<msg>"` written out in full (never through a shell variable that holds several words, which silently fails in zsh). Confirm every lane's commit exists with `git rev-parse <branch>-<lane>` differing from the checkpoint. Then merge the lane branches into the run's feature branch one at a time. Disjoint files merge clean; if any merge conflicts, run `git merge --abort`, stop, and report which files collided and why `lane-check` missed it. Stop on the first failure of any command in this step; never continue to step 7 after one.
7. **Clean up, only after every lane is merged.** Verify with `git log --oneline` that each lane's commit is in the feature branch, and `git status` is clean for the lane files. Only then run `git worktree remove .agentteam/lanes/<run-id>/<lane>` (no `--force`; if it refuses, the lane has unsaved work: stop and investigate) and `git branch -d <branch>-<lane>` (no `-D`; git refuses if unmerged). A lane that failed or was not merged keeps its worktree and branch until the user decides. Then run the final gate once on the merged branch, including an end-to-end check of the flow when the project can run locally.

## Budget and fixes

- Each lane is one base assignment. If the mode cannot fit all lanes plus the required roles, apply the mode/cap conflict rule (for example, ask to upgrade QUICK to FULL for a third lane).
- In a fix round, the repair goes only to the lane that owns the failing file, in its worktree (recreate it from the lane branch if already cleaned up). A cross-lane mismatch is fixed on the side that broke the contract.
- Reports are `code-round-N-<lane>.md`; readers read the latest round of every lane.
- `LANES.md` and `CONTRACT.md` are binding for all lanes; only the main session changes them.
