# AgentTeam: fix rounds

Read this only before starting a fix round (FULL or SECURE, after a verifier reported findings).

- Before any fix round, confirm the finding is valid, in scope, reproducible, and acceptance-relevant. Give the fixing agent only that finding and the minimal context.
- Each authorized fix round allows at most two assignments: one Coder repair and one recheck by the original verifier (Tester for functional findings; Hacker for security findings). The recheck is required after a repair and consumes that round's allowance.
- If the Tester was not run, the main session's final gate is the functional recheck and uses no assignment.
- Two-lane runs: the repair goes only to the lane that owns the failing file.
- Do not use the repair allowance for unrelated work. Retries or reassignments outside a fix round consume a base slot; no retries are free.
- Stop when the round limit is reached, the finding is resolved, or further work would exceed the task scope/budget. Report unresolved in-scope issues instead of silently extending the run.
- If a Coder disputes a finding with evidence, send the dispute to the Manager (if dispatched) or rule on it yourself with evidence in one line.
- Report files increment per round: `code-round-1.md`, `test-round-1.md`, `hack-round-1.md`. Finding IDs (B1, S1, ...) stay stable across rounds.
