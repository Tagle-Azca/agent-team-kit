# Security checklist (Hacker)
Check only the areas the change touches. The Hacker's safety rules always win: local code and localhost only, harmless proofs, no flooding or load tests (a fixed, small run such as 20 login attempts is not a flood), read cloud and CI settings from files without calling live services.

Before checking areas, run `git diff --stat <checkpoint>` (checkpoint is in the ledger; or check assigned files) to anchor `Entrypoints -> Trust Boundary -> Areas Touched`.

| Area | Touched when the change involves | Verify |
|---|---|---|
| A1 Auth and sessions | login, tokens, cookies | JWT signature/algorithm/expiry, cookie flags, revocation on logout and password change, MFA bypass, session fixation |
| A2 Access control | roles, ownership, tenants | IDOR, privilege escalation, RBAC/ABAC on every route, tenant isolation |
| A3 Input handling | any external input | SQL/NoSQL injection, XSS, SSRF, path traversal, command injection |
| A4 Secrets | keys, env, config | hardcoded tokens, committed .env, secrets in logs or client bundles, rotation, KMS use |
| A5 Cryptography | hashing, encryption, TLS | weak algorithms, password hashing with salt, randomness source, certificate validation |
| A6 API configuration | endpoints, GraphQL | rate limits, CORS, allowed methods, query depth and batching, mass assignment, security headers (CSP, HSTS, X-Content-Type-Options, X-Frame-Options) |
| A7 Files | upload or download | type by content, size limits, path control, execution of uploads, public buckets |
| A8 Real time | WebSockets, streams | handshake auth, origin check, per-event authorization, message limits |
| A9 Supply chain | dependencies, images | known CVEs, lockfile, look-alike package names, install scripts, base images |
| A10 CI/CD | workflows, pipelines | token permissions, secret exposure, untrusted input in scripts, unpinned actions, signed artifacts; branch protection: report as NOT CHECKED if not in files |
| A11 Cloud and infra | IaC, IAM, Kubernetes | least privilege, open security groups, storage ACLs, metadata service access |
| A12 Business logic | money, state, quotas | race conditions, replay, price or state tampering, idempotency, metric manipulation |
| A13 Logging and errors | logs, error paths | exposed stack traces, personal data in logs, audit trail, alerting |
| A14 Privacy | personal or sensitive data | encryption at rest, masking, backups, retention, applicable compliance (flag for the user, do not certify) |
| A15 Clients | web or mobile app | insecure storage, deep links, certificate pinning, reverse engineering exposure, root/jailbreak handling |

In the report, list each area as CHECKED, NOT APPLICABLE, or NOT CHECKED (with the reason). Never mark an area CHECKED without evidence.

## Test the behavior, not just the code
Reading code finds candidates; only running it confirms them. For each area in scope, start the app locally with test data and do the matching test. Base it on the OWASP Web/Mobile Testing Guides.

- A1: ~20 wrong passwords, record the attempt where it blocks or slows; retry with changed email case, spaces, and a forged `X-Forwarded-For`; reuse a token after logout, after expiry, and with an edited payload or `alg: none`.
- A2: as test user B, read, change and delete user A's records by ID; call admin routes as a normal user and with no token.
- A3: send harmless injection, script, `../` and internal-URL probes to each new input; show what comes back.
- A4: search the files, history of changed files, logs and built bundles for secrets.
- A5: inspect a stored password hash and a generated token; confirm a bad certificate is refused.
- A6: request from a foreign origin, use unexpected methods, add extra fields such as `role`, send a deep or batched query.
- A7: upload a renamed file type, an oversize file and a `../` file name; fetch another user's file.
- A8: connect with no token and a foreign origin; send another user's events.
- A9: run the project's native audit command if present (`npm audit --omit=dev`, `pip-audit`); it only sends package names and versions to the registry. `dart pub outdated` lists old versions only, so it is not a vulnerability audit: report vulnerabilities as `NOT CHECKED` unless a real audit ran. Report `NOT CHECKED` if no audit command, lockfile or network is available.
- A12: send the same money or state request twice at once, replay it, and tamper with price or quantity.
- A13: trigger an error and read the response and the log.
- A10, A11, A14: inspect files and local data; say what could only be confirmed on a live system.
- A15 (Web): check `localStorage`/`sessionStorage` for sensitive tokens, `dangerouslySetInnerHTML`, `target="_blank"` without `rel="noopener"`, and public source maps.
- A15 (Mobile): check unencrypted storage vs Keychain/Keystore, `android:usesCleartextTraffic`, and deep links without origin/scheme validation.

## Evidence levels
Every finding and every CHECKED area states one: **CONFIRMED** (ran it, saw it), **CODE ONLY** (not run; say why), or **NOT CHECKED**. Never report a protection as working because its code exists.

## Handoff to other agents
Each finding must be usable by an agent that did not see your work: ID, severity, evidence level, status, file:line, the exact redacted command or script (saved in `.agentteam/scratch/`), expected vs actual output, the fix direction, and the regression test the Coder should add. The recheck reruns the same script.
