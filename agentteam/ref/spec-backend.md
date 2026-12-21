# Backend checklist
Use what applies; follow the repo's own conventions first.
- Contract: request/response shapes, status codes and error format match the existing API; breaking changes are called out.
- Input: validate at the boundary; reject unknown or out-of-range values.
- Auth: every new route states who may call it; check ownership, not just login.
- Data: schema changes come as a migration that is safe on existing rows; no destructive step without the user's approval.
- Queries: parameterized; no query inside a loop; paginate unbounded lists.
- Failures: timeouts on outbound calls; errors logged without secrets or personal data; no internal details returned to clients.
- Writes that can be retried are idempotent; multi-step writes use a transaction.
- Tests: the success path, one invalid input, one unauthorized call.
