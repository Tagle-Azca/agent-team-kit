# AgentTeam Code Standards

Coder writes to these. Refactor fixes violations in files this run changed. The final gate (and Tester, when run) verifies them with `~/.claude/agentteam/check-standards.sh`.

1. **FILE LENGTH:** warn at 120 lines, hard fail at 200 (source files only).
   Exempt: tests, generated code, lockfiles, migrations, fixtures/data, docs, config.
   Split by responsibility, never mid-function just to hit the number.
2. **RATCHET:** new files obey the limit. Existing files already over the hard limit must not grow; splitting them is optional and only inside this run's scope.
3. **ONE PURPOSE** per file; the filename names that job.
4. **EXPLICIT TYPES** on every exported/public function (TS: no `any`; Python: type hints). Follow the project's type checker.
5. **LAYERS:** flow/orchestration code lives in separate files from execution code (I/O, parsing, math, DB access).
6. **CLEAN:** the project's formatter and linter pass; no unused imports, dead code, or commented-out code.
7. **PROJECT WINS:** if the repo's `CLAUDE.md` or lint config sets other rules, follow them. Override the line limits with a `.agentteam-limits` file at the repo root:
   ```
   soft=150
   hard=250
   ```
