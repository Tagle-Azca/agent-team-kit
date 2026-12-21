# DevOps checklist
Use what applies; follow the repo's existing pipeline first.
- Secrets: only from the platform's secret store; never in files, images or logs.
- CI: pin action and base image versions; give jobs the least permissions they need.
- Untrusted input (PR titles, branch names) is never interpolated into shell commands.
- Builds: reproducible from the lockfile; cache does not hide failures.
- Deploys: state the rollback step; health check after release.
- Infrastructure changes: show the plan or diff; never apply, deploy or delete without the user's approval.
- Containers: non-root user; no unneeded tools or ports.
- Verify with the tool's own validator (for example `docker build`, a workflow linter) when available; otherwise report NOT RUN.
