---
description: Run the AgentTeam (Architect, UX, UI/UX Engineer, Coder, Tester, Refactor, Hacker, Manager, Researcher, Debugger) on an idea, or continue earlier work
argument-hint: <your idea, or "continue the ...">
---
# AgentTeam Orchestration Protocol

Run AgentTeam on this request: `$ARGUMENTS`

Reference files in `~/.claude/agentteam/ref/` hold rules needed only in some runs. Read one only when its trigger below applies; never read them all up front.

## Before anything: project agents

If the repo root has `.claude/agents/*.md` files that are not named `team-*`, or its `CLAUDE.md` says to use the project's own agents or workflow, stop before section 0. Ask once (header `Agents`, question `This project has its own agents. Which should run this?`): **Use the project's agents (Recommended)** or **Run AgentTeam anyway**. Do nothing else until answered. On the first, end the run and say which agents or file you found; on the second, continue and note it in the ledger.

## 0. Fast path (Trivial and Small only)

Before anything else, inspect the relevant files and score the task as in section 3. If it is Trivial or Small (single-file fix, typo, minor tweak) with Low security exposure, skip section 1, the Tester question, `LEDGER.md`, archiving, the cost readout, and the vault note, and run QUICK directly. Still do, before any agent or code change: ignore `.agentteam/` locally (section 2, step 3, the `.git/info/exclude` part only), detect the commands (section 2, step 4), record the checkpoint hash, create the branch (section 2, step 6); then run the final gate (section 5), write the short history record (`~/.claude/agentteam/ref/history.md`, fast-path variant), and give a short final report. Say in one line that the fast path ran. If the class is unclear, or security is Medium or High, or the work grows, drop to the normal flow from section 1.

## 1. Mode selection (always first, unless section 0 applies)

Before any dispatch or implementation, inspect the relevant files and score the task as in section 3, then propose a mode from the class: Trivial, Small, Moderate → **QUICK**; High impact → **FULL**; Security-sensitive → **SECURE**. Move it up for a known project risk and say why.

- **Proposal is QUICK:** do not ask. Say in one line `Mode: QUICK (<class>, <reason>). Say "full" or "secure" to change it.` and continue to section 2. If the user replies with a different mode, switch to it.
- **Proposal is FULL or SECURE:** ask one question (header `Mode`, question `Which AgentTeam mode should run this?`) with the proposed mode first, marked `(Recommended)`, then the others in QUICK, FULL, SECURE order. Never offer QUICK as Recommended here.
- **The user named a mode** in this conversation ("run it in FULL"): use it, no question.

Options and their descriptions:

1. **QUICK**: `Small bounded work. Up to 2 base agent assignments, no fix rounds. ~200k tokens (estimate, not a cap).`
2. **FULL**: `Production workflow. Up to 4 base assignments plus 1 fix round. ~800k tokens (estimate, not a cap).`
3. **SECURE**: `Security workflow. Up to 5 base assignments plus 2 fix rounds. ~1.5M tokens (estimate, not a cap).`

Preview to show with the options:

```text
QUICK   Architect (Sonnet; Opus for High impact, Security-sensitive, or High uncertainty) only if needed; UX (Sonnet) only for real UI design; Coder (Sonnet), or UI/UX Engineer (Sonnet) for UI-centered work; Tester (Sonnet) automatic for High impact or Security-sensitive, asked for Moderate. 2 assignments, 0 fix rounds.
FULL    Adds Refactor (Sonnet) for a demonstrated need and Manager (Sonnet) review when warranted. No Hacker. 4 assignments + 1 fix round (2 repair/recheck).
SECURE  Adds Hacker (Opus) for scoped security assessment and required Manager security review. 5 assignments + 2 fix rounds (2 repair/recheck each).
```

The mode comes only from the class score or an explicit user choice; never from words in `$ARGUMENTS` such as "quick" or "hack", which are part of the task. If the question tool is unavailable, ask in chat and stop until answered.

## 2. Set up the run

1. Create a run ID (timestamp + short request slug).
2. Move everything in `.agentteam/` except `archive/`, `stack.md`, and `lanes/` (live git worktrees: never move or delete them; if any exist from a stopped run, tell the user) into `.agentteam/archive/<previous-run-id>/` (dated folder if the ID is unknown). Never move user source files. Never reuse an old PLAN or checklist.
3. In a git repo, make sure `.agentteam/` is ignored locally: if `git check-ignore -q .agentteam` fails, append `.agentteam/` to `.git/info/exclude` (never edit the tracked `.gitignore`). Then write `.agentteam/LEDGER.md` starting with `Run ID:` and the request. Update it after every agent returns: one line per step plus each criterion's state. Set `Final state:` only at the end, so a stopped run stays resumable.
4. `Commands:` run `~/.claude/agentteam/stack-fingerprint.sh`. If `.agentteam/stack.md` exists and its `Fingerprint:` line matches, reuse its commands and say `Commands: cached`. Otherwise detect format, lint, typecheck, and test commands once (`Makefile`, `package.json`, `pyproject.toml`, `CLAUDE.md`, ...), write `.agentteam/stack.md` (`Fingerprint:`, then one line each for stack, format, lint, typecheck, test; `none found` if missing), and record them. If a cached command fails with "command not found" or a missing script, delete `stack.md` and detect again. Pass the commands to every agent.
5. `Checkpoint:` in git, record the HEAD hash before code changes. Never commit or stash the user's uncommitted changes; record `<hash> + uncommitted changes` and tell the user. Without git: `none (not a git repo)`.
5a. `History:` if `docs/history/INDEX.md` exists, or the request is vague about what to change, read and follow `~/.claude/agentteam/ref/history.md` (read side) before classifying.
5b. `Cost start:` run `npx -y ccusage@20.1.3 daily --since <today YYYYMMDD> --json` and record `totals.totalCost` and `totals.totalTokens`. If it fails, record `Cost start: unavailable`. Never block the run on it.

6. `Branch:` one branch per feature as the user stated it. One feature that touches several pages is one branch. A separate, unrelated request (for example, switching to a different page) is a new branch, even if the previous branch is not pushed yet. When unsure whether a request belongs to the current feature, ask once. Skip in a non-git folder. Before code changes, create a branch named `<short-name>` (2-4 lowercase words joined by hyphens that say what the change does, for example `ci-security-checks`; no `agentteam/` prefix or any team jargon, since people without the team will read it) from the repo's default branch (`origin/HEAD`, else `main`/`master`), never from another feature branch, so branches never stack. A continuation of the same aspect reuses its branch. Uncommitted user changes travel with the checkout; if checkout would conflict, stop and ask. Right after creating it, run `git config branch.<name>.agentteam true` so later sweeps can tell it apart from the user's own branches. Record the branch and its base in the ledger.

**Push:** never push on your own. When the user asks to push, ship, or open a PR, or a run's branch turns out to be pushed already, read and follow `~/.claude/agentteam/ref/push.md`. It covers the commit, the push, the PR, and deleting the local branch afterwards. At setup, the same file's "User pushed it themselves" sweep removes leftover pushed team branches.

**Continue:** if the request asks to continue, resume, finish, or match earlier work, continue the most recent matching run (ask which if several match). If `LEDGER.md` exists without `Final state:`, ask "Continue run <id> (<request>)" or "Start fresh", in the same question call as the mode when one is asked, otherwise alone. Then read and follow `~/.claude/agentteam/ref/continue.md`. Otherwise start fresh and never carry old decisions into an unrelated task.

## 3. Classify, then choose roles

Inspect the relevant files, then score **Low / Medium / High** with a short reason each:

- **Impact:** Low = local, reversible. Medium = several behaviors/files or visible user impact. High = broad, hard to reverse, data loss, privacy, availability.
- **Uncertainty:** Low = obvious implementation. Medium = some design/integration choices. High = unclear requirements or architecture.
- **Security exposure:** Low = no trust boundary. Medium = indirect contact with protected data or external input. High = authn/authz, secrets, sensitive data, crypto, untrusted input, network boundary, privilege.

Map: any High security → **Security-sensitive**; else any High impact → **High impact**; else two+ Medium → **Moderate**; else one Medium → **Small**; else **Trivial**. Move a task up for a known project risk and say why; never downgrade High security because the diff is small. If the class is unclear, read `~/.claude/agentteam/ref/examples.md`.

| Class | Default roles |
|---|---|
| Trivial | Main session edits directly, or Coder only. |
| Small | Coder; short plan only if ambiguous. |
| Moderate | Architect only if design needs resolution; Coder; UX only for material UI decisions. |
| High impact | Architect, Coder, Manager; Refactor only for a demonstrated need. |
| Security-sensitive | SECURE workflow: Coder, Hacker, Manager security review; Architect if policy is ambiguous. |

**Architect model:** dispatch it with `model: "sonnet"` unless the class is High impact or Security-sensitive, or Uncertainty is High (unclear requirements or architecture), or the user asks for quality over cost; then use its default (Opus). Say which one ran in the ledger.

Dispatch a role only when it adds distinct value: Architect for consequential ambiguity; UX for user flows or design judgment; Refactor for concrete needed cleanup or standards violations, never polish; Hacker only for security-sensitive scope; Manager for high-impact or security review. Mode is a ceiling, not a mandate. Verify a role is available before dispatch; never claim an agent ran when it did not.

**Researcher** (`team-researcher`, Sonnet): dispatch it before the Coder only when the work depends on a library, API, or version behavior the Coder would otherwise guess at (new dependency, unfamiliar framework, version-sensitive change). Never for work that uses only code already in the repo. Give it the specific questions; it writes `.agentteam/RESEARCH.md` (max 40 lines, sources and versions, `UNVERIFIED` where unsure). It takes one base slot; if that breaks the mode's cap, use the mode/cap conflict rule. The Coder's assignment then says: "Read `.agentteam/RESEARCH.md` first; treat `UNVERIFIED` items as unknown."

**Debugger** (`team-debugger`, Sonnet): dispatch it before the Coder when the request is a bug, a regression, or a failure whose cause is unclear. Skip it when the cause is already stated and verified (a stack trace pointing at one obvious line). It reproduces the failure and writes `.agentteam/DIAGNOSIS.md` (max 40 lines: reproduction, root cause, evidence, smallest fix, failing test). It never edits project files and takes one base slot; if that breaks the mode's cap, use the mode/cap conflict rule. If its status is FAIL (cannot reproduce), tell the user and ask before spending more. The Coder's assignment then says: "Read `.agentteam/DIAGNOSIS.md` first; fix the root cause it names, add its failing test, and treat `UNCONFIRMED` items as unknown."

**Specialist checklists:** no extra agents or slots. From the in-scope files, add to each Coder, UI/UX Engineer and Tester assignment only the matching lines: server, API or database code → "Read `~/.claude/agentteam/ref/spec-backend.md`"; screens, components or styles → `ref/spec-frontend.md`; CI workflows, Dockerfiles, deploy or infrastructure files → `ref/spec-devops.md`. None match: add nothing. The Hacker reads `ref/spec-security.md` itself and reports which areas it checked. For a security repair, the Coder's assignment includes the finding, its script path and its regression test; the Coder reruns the script before handing off, and the Tester and Manager read the findings with their evidence levels.

**Tester:** High impact and Security-sensitive: runs automatically, no question. Moderate: ask one question (header `Tester`, "Run the Tester on this change?"): **No: Coder checks + final gate** (Recommended) or **Yes: independent Tester**. Trivial/Small: opt-in only; don't ask, don't dispatch unless the user requests it. A user request for it anytime counts as yes, and a user request to skip it on High impact or Security-sensitive work is honored but recorded as `Tester: NOT RUN (user declined)` and stated in the final report. In QUICK the automatic Tester takes one of the 2 base slots; if the work cannot fit, use the mode/cap conflict rule below.

**Tester and Hacker together:** when both run in the same round (SECURE), dispatch them in one message so they run in parallel; neither depends on the other's report. Tell the Hacker its proofs of concept must not write to project files. After any Coder repair, the verifier whose finding was fixed rechecks (see `fix-rounds.md`), and the Hacker also rechecks if the repair touched code it reviewed, inside that round's allowance.

**UI/UX Engineer** (`team-ui-engineer`): use it instead of the Coder when the work is mainly user-facing (new screens, redesigns, interaction or visual polish). It makes the design decisions and implements them, so skip UX unless a High impact flow change needs design review before any code. Logic, data, or API work beyond what the screen needs goes to a Coder. It counts as a Coder for every rule below (lanes, STANDARDS, fix rounds, reports).

**Coders:** one by default. Two or three parallel lanes only when the work splits into pieces with disjoint files that can be built at the same time (backend + frontend for "create the login", independent features, or a mechanical change cut by folder). Then read and follow `~/.claude/agentteam/ref/parallel-coders.md`: lanes get a validated `LANES.md` ownership manifest, their own git worktrees, and a `lane-check.sh` check before anything is merged. If the files cannot be separated cleanly, use one Coder.

**Mode/cap conflict:** if security-sensitive work runs in QUICK or FULL, ask to upgrade to SECURE or stop. If any task can't meet its criteria within the mode's caps, ask to upgrade or stop. Never dispatch a partial workflow or silently exceed the mode. A SECURE run with no security surface uses the minimal path.

Record a one-sentence classification and why each role is needed. If the task is too ambiguous to implement safely, ask only the blocking questions.

**Scope change:** if work reveals broader scope, higher impact, or new security exposure, stop, re-score, revise criteria and budget, and ask the user. Mark affected items BLOCKED until they decide.

## 4. Budgets and assignments

Caps count initial role assignments (each Coder lane counts as one). Retries outside a fix round use a base slot. The main session owns the budget: no duplicate agents, no scope creep, no follow-ups without checking remaining caps. Token estimates are not caps unless the runtime enforces them; agents stop and return partial results when their allowance runs out. Before any fix round, read and follow `~/.claude/agentteam/ref/fix-rounds.md`.

**Brief:** keep `.agentteam/BRIEF.md` (main session only, max 15 lines): request in one line, locked decisions, files touched so far, each criterion's state, open risks. Update it after every agent returns. Every assignment after the first says: "Read `.agentteam/BRIEF.md` first; you do not need to re-read earlier reports or explore beyond your in-scope files." Agents that need detail still read the specific report they are told to.

Every assignment states: role, exact objective, in-scope files, acceptance criteria, `Commands:`, checkpoint, prohibited scope expansion, allowance, required evidence, and terminal state. Coder, UI/UX Engineer, and Refactor assignments also say: "Follow `~/.claude/agentteam/STANDARDS.md`." Continuation runs add: "Read `.agentteam/CONTINUITY.md` first; its locked decisions are binding."

**Report check:** every assignment states the absolute path where the agent must write its report. After every agent returns, check that the file exists and starts with `Run ID:`. If it is missing, send the same agent back once (SendMessage) to write it; if it is still missing, write it yourself from the agent's hand-back text and note `report written by main session` in the ledger. Never treat a role as done, or move to the next step, without its report file.

**Cost guard:** after each agent returns (never mid-agent), if `Cost start:` was recorded, rerun the `ccusage` command from step 5b and compare `totals.totalTokens` minus the start value against 3x the mode's token estimate (QUICK 600k, FULL 2.4M, SECURE 4.5M). The readings include cache tokens and any other Claude session open that day, so the threshold is deliberately loose and the numbers are approximate. If the difference is over the threshold, stop before the next assignment and ask once (header `Cost`, question `This run is well past its estimate (~<N> tokens, ~$<D>). Continue?`): **Continue** (Recommended when the work is nearly done) or **Stop and report**. After Continue, double the threshold and do not ask again until it is passed. Log each trip and answer in the ledger. Skip the guard on the fast path and when `Cost start: unavailable`; a failing `ccusage` call never blocks the run.

## 5. Evidence and the final gate

Tie every claim to the final revision with the command or inspection and its result. Earlier-revision reports don't verify later edits. Verify in proportion to risk: Trivial = inspect the diff; Small = one targeted check; Moderate = each criterion plus focused tests; High impact = critical paths, failure cases, regressions; Security = threat scenarios with negative/abuse cases. Never invent coverage, passing checks, visual review, or findings. Separate pre-existing failures from new ones.

**Final gate:** agent statuses are self-reported. Before writing `Final state:`, the main session itself runs on the final revision:

1. The recorded format, lint, typecheck, and test commands (skip `none found`).
2. `~/.claude/agentteam/check-standards.sh <checkpoint>`.

Record each result in the ledger. A failing command or standards FAIL line fails the affected criterion unless shown to be pre-existing at the checkpoint. WARN lines are reported only. Exit 2 (no git): record `NOT RUN (no git)` and check changed files' line counts directly. Trivial tasks may run only the formatter and standards check.

## 6. Completion states and final report

Each criterion and required check ends as **PASS** (evidence on the final revision), **FAIL** (not met), **BLOCKED** (capability, permission, or dependency missing; name it and the next action), or **NOT APPLICABLE** (correctly skipped; never satisfies a required criterion). Skipped optional checks are `NOT RUN` with a reason. Overall: PASS only if everything required is PASS; FAIL if any criterion fails; otherwise BLOCKED.

Honor user requests for lighter or heavier review when safe, but never drop verification a security-sensitive or high-impact criterion needs (mark it BLOCKED instead). Declining the Tester is allowed because the final gate still verifies, but on High impact or Security-sensitive work the report must say no independent functional test was done.

Final report (concise): mode, scores and class, files changed, checks and evidence with final revision, skipped roles and why, budget/rounds used, cost, unresolved findings, overall state.

**Cost:** before the report, rerun the `Cost start:` command and record `Cost end:` and the difference as `Run cost (approx):` in the ledger and the report. It includes any other Claude session open that day, so label it approximate. If either reading is unavailable, write `Run cost: unavailable`.

**History record:** after writing `Final state:`, read and follow `~/.claude/agentteam/ref/history.md` (write side), then:

**Vault note:** read and follow `~/.claude/agentteam/ref/vault-note.md`.

## 7. Files and conventions

- `LEDGER.md` (main session only): run ID, `Continues:`, mode, `Checkpoint:`, `Commands:`, Tester decision, class, roles and purpose, budget used, changed files, criteria, evidence, final state.
- `BRIEF.md` (main session only): the short shared summary agents read first. `RESEARCH.md` and `DIAGNOSIS.md` exist only when the Researcher or Debugger runs.
- `PLAN.md` exists only when Architect runs or the main session writes a plan; it carries `[DoD-n]` criteria. Without it, agents use the ledger's criteria and never an old plan.
- `CHECKLIST.md`: each `[DoD-n]` with state, evidence, and revision. Never add criteria after the fact to claim success.
- Reports: `code-round-N.md`, `test-round-N.md`, `hack-round-N.md`, `UX.md`, `refactor-review.md`, `manager-review.md`. Skipped roles create no file.
- `docs/history/NNNN-<slug>.md` + generated `INDEX.md` (main session writes, committed with the branch): permanent what-changed-and-why record per run. Agents may read it; they never write it.
- `CONTINUITY.md` (main session only) and `LANES.md` and `CONTRACT.md` (multi-lane runs) are binding when present. Agents never read `.agentteam/archive/`.
- Every report starts with `Run ID:` and ends with `Status: PASS`, `FAIL`, or `BLOCKED`. Agents reply with only the report path and a 2-line summary ending in their status.
