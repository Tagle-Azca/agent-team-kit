# AgentTeam: classification examples

Read this only when a task's class is unclear. Mode selection still happens first on every run.

| Request | Score / class | Dispatch and evidence |
|---|---|---|
| Change a button from blue to green | Impact Low, uncertainty Low, security Low → **Trivial** | Direct edit or Coder only. Inspect the diff or resulting UI. Tester and Hacker are NOT APPLICABLE. |
| Fix a reproducible form validation bug in one component | Impact Medium, uncertainty Low, security Low → **Small** | Coder only. Verify the reported case and one relevant regression check if available. No Tester unless the user asks. |
| Help me create the login (project has frontend + backend) | Security exposure High → **Security-sensitive** | SECURE. Two Coder lanes with a CONTRACT.md, Hacker, Manager security review; ask about Tester (recommended yes). |
| Migrate a production table with existing customer data | Impact High → **High impact** | Architect for migration/rollback decisions, Coder, Tester (asked, recommended yes), and Manager review. Verify migration and rollback on the final revision. |
| Change authorization checks for an API endpoint | Security exposure High → **Security-sensitive** | SECURE. Architect if policy is ambiguous, Coder, targeted security tests, Hacker, remediation, final independent security review. |
