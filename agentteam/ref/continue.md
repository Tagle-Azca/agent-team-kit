# AgentTeam: continuing earlier work

Read this only when the run continues an earlier run (see AgentTeam.md section 2, "Continue").

## How to continue (main session, before dispatching any agent)

1. Archive the previous run as in the normal setup, then give the new run its own run ID.
1b. If `docs/history/` exists, read its `INDEX.md` and the record(s) for the earlier work first (`ref/history.md`): their Why and Decision sections are the primary source for locked decisions.
2. Read the previous run's archived `LEDGER.md`, `PLAN.md`, `UX.md`, `CONTRACT.md` (two-lane runs; its endpoints and shapes become locked decisions), `CHECKLIST.md`, `CONTINUITY.md` (when it was itself a continuation), and the latest code and test reports.
   - Runs made before the ledger existed use older names: read `UIUX.md` (the UI decisions), `PLAN.md`, `REVIEW.md`, and the highest-numbered `code-round-N.md` and `test-round-N.md`. Match the request against each archived `PLAN.md` goal and the folder dates to find the right run.
   - Then inspect the actual project files and `git log` / `git diff` since that run. The workspace is the source of truth; reports describe intent, the code shows what exists.
3. If no earlier AgentTeam files exist (the work was done outside AgentTeam), build the same picture from the code, git history, and any project design docs.
4. Write `.agentteam/CONTINUITY.md` (at most ~80 lines), starting with `Run ID: <new id>` and `Continues: <previous id>`:
   - **Locked decisions:** everything that must stay the same, written concretely. For UI work: design direction, tokens (colors, type, spacing, radii, motion), components and layout patterns, and copy tone, each with the file that defines it. For other work: stack, architecture, API and data shapes, naming conventions.
   - **Done:** criteria completed earlier, marked "previously passed". Earlier evidence does not verify the current revision, so recheck any that this run's changes touch.
   - **Open:** unfinished items and known issues, with file paths.
   - **Files:** the files the earlier work created or changed.
5. Show the user a 3-line summary: what was done, what stays locked, and what is next. Proceed unless they object.

## Rules for a continuation run

- Every agent assignment says: "Read `.agentteam/CONTINUITY.md` first. Its locked decisions are binding."
- Agents read only `CONTINUITY.md`, never `.agentteam/archive/`.
- A locked decision changes only when the user's new request explicitly asks for it. If the work seems to require changing one, the agent stops and reports BLOCKED, and the main session asks the user.
- Acceptance criteria include "consistent with the locked decisions in CONTINUITY.md", checked by the Tester when one runs, otherwise by the main session during the final gate.
