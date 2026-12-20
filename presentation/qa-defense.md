# Q&A Defense — Part 1

Short, plain answers for the likely SA-panel questions. Point to evidence where useful; flag honest gaps.

## Product & strategy

**Q: What does the app do, and why this repo?**
A: It is a multi-user item/task tracker: log in, create/edit/delete items with title, description and tags, filter by tag. React UI + FastAPI API + PostgreSQL in Docker. I used the official FastAPI full-stack template so auth, migrations, generated API client and tests were already solved. The demo is a realistic vertical slice used to show the agentic delivery lifecycle and architecture reasoning in a 2-day exercise. The same approach maps to enterprise workloads.

**Q: Why tags stored the way they are (single column vs join table)?**
A: The ADR chose the simplest shape that fits the only query (exact single-tag filter) and keeps one migration with no new dependency. Trade-off: no dedicated index yet → slower at volume; the ADR records adding an index when filter volume grows. A join table is the migration path if multi-tag or tag analytics become requirements.

**Q: Why a fork + feature branch + PR instead of working on master?**
A: The PR is the reviewable unit the judge gate runs on, and it keeps the deliberately seeded bug off master. Master only receives the fixed, accepted, human-approved merge.

**Q: Why three parallel worktrees instead of one agent doing everything?**
A: Clear ownership: backend, frontend and ops cards touch disjoint areas. Worktrees prevent cross-edit collisions; one card per task and board columns make progress auditable; the orchestrator owns integration, tests and the board.

## Agent workflow & context

**Q: How did you provide context to the agents?**
A: Layered and in-repo: a project guide (scope, commands, approvals, security), feature spec + ADR (contract and chosen data shape), Backlog cards with descriptions/comments/acceptance criteria and status history, the project-local feature workflow extension and skill (clarify → spec → plan → implement → verify → PR → judge → merge) plus backlog-board-sync (mirrors plan tasks to branch-labeled Backlog cards), supporting project skills, MCP servers (GitHub, Context7 docs, chrome-devtools browser checks), and facts read directly from the repo.

**Q: Why a custom workflow instead of plain prompts or an off-the-shelf framework?**
A: The workflow is a small project-local pi extension plus one skill: it creates the branch before asking questions, pauses for spec/plan/local-test approval, delegates work to subagents, uses git worktrees for parallel tasks, updates Backlog cards with the branch label, and waits for the automatic judge before merging. It is explicit and auditable, with no extra framework overhead; the Cloudflare security-audit skill remains vendored for the judge gate's packet and gate scripts, and framework package skills keep library guidance current.

**Q: What are MCP servers and why use them?**
A: Standard tool connections for the agent: GitHub for issues/PRs/reviews, Context7 for current library docs, chrome-devtools for real browser checks. They keep the agent grounded in live systems and current docs instead of memory.

**Q: How did you validate and review agent work?**
A: Automated gates first: backend tests (73 passing, 93% coverage), frontend build/lint, Playwright e2e (4 shards), Docker Compose test, workflow-security scan, pre-commit, and the read-only judge (security diff review + edge-case review, blocking on Critical/High). Then a human approves merge to master.

**Q: What is automated vs where must a human approve?**
A: Agents may edit code/tests/docs and run local Docker in the sandbox; the board is updated via the Backlog CLI; CI posts verdicts. Humans must approve merging to master after an ACCEPT verdict, deleting data, or touching non-sandbox environments. The judge itself is read-only.

## Security & judge

**Q: What is the security model?**
A: JWT auth with hashed passwords; owner/superuser scoping; parameterized queries only; secrets never committed. Judge pipeline runs on the PR event (not privileged fork execution), pins judge scripts from the base branch, gives reviewers read-only access with only a model key, and keeps PR-comment and revert jobs separated with least privilege. CI actions are pinned and scanned.

**Q: How was the seeded bug controlled?**
A: It exists only on the feature branch as a demo fixture: a raw query string built from user input. The judge caught it pre-merge: REJECT with a critical security finding and a PR comment; the card moved to Changes Requested. The fix parameterized the query and added regression tests; re-review returned ACCEPT; a human merged; the card went Done. Master never had the bug; if something similar ever landed, the post-merge audit opens a revert PR, never a force-push.

**Q: Why an LLM judge instead of just a linter or scanner?**
A: Complementary: deterministic tests/CI and static scanners remain in place. The judge adds contextual diff review and edge-case reasoning (authz/IDOR, migration compatibility, API contract, concurrency, performance) plus a fail-closed gate. It does not replace tests or human review.

**Q: Why not let the judge auto-merge on ACCEPT?**
A: Keeping merge human preserves accountability for changes reaching master. The judge is read-only and fail-closed; the post-merge audit plus revert PR covers mistakes that slip through.

## Scaling, portability, operations

**Q: How would this scale?**
A: Stateless API tier scales horizontally behind a load balancer across AZs (no sticky sessions); stateful tier is Postgres with primary + read replicas and connection pooling, Redis for caching/rate limiting/sessions, a queue + workers for email and exports, and object storage for files. Add the deferred tag index when filter volume warrants it. Deploy across ≥2 AZs, standby replication, and a DR region; agree RTO/RPO with the business, use PITR backups and restore drills.

**Q: How portable is it across cloud and heterogeneous infrastructure?**
A: The app is containerized with standard open-source components, so it maps cleanly: AWS (ALB/WAF, EKS/ECS, RDS/Aurora, ElastiCache, SQS/SNS, S3), Azure (Front Door/App Gateway, AKS/App Service, Azure Database for PostgreSQL, Azure Cache for Redis, Service Bus, Blob), GCP (Cloud Load Balancing/Cloud Armor, GKE/Cloud Run, Cloud SQL/AlloyDB, Memorystore, Pub/Sub, GCS). For heterogeneous estates (cloud K8s, on-prem K8s, VMs, private data centers, VMware/KVM), standardize on OCI images, Helm/Kustomize, Terraform and GitOps. Identity via OIDC/SSO and workload identity; secrets in Vault/KMS/Key Vault/Secret Manager.

**Q: How do you operate it on day-2?**
A: OpenTelemetry traces/metrics/logs into Prometheus/Grafana and log search, RED/USE dashboards, SLOs and error budgets, symptom-based alerts, audit logs and synthetic checks. Policy via OPA/Kyverno, signed images + SBOM, least-privilege IAM, dependency scanning. Cost via right-sizing, autoscaling, spot for workers, storage lifecycle and budget alerts. Day-2: runbooks, on-call, backup/restore and DR game-days, patching, expand/contract migration playbook, postmortems.

**Q: How does failure handling work?**
A: Judge gate: blocking finding → REJECT and card moves to Changes Requested; fix re-runs the judge on the same branch. Missing/malformed review or an over-budget diff fails closed as REJECT rather than passing silently. Post-merge, a blocking finding opens a revert PR; fail-closed errors surface loudly without auto-revert. Fork PRs are reviewed manually. Workflow stays off until enabled.

**Q: What is the judge/CI roadmap?**
A: Org-wide reusable workflow, findings surfaced in code scanning, risk-tiered gates (critical services stricter than docs), automated board/audit trail, and an eval set built from real REJECT/ACCEPT cases. Humans stay in the loop for merges.

## Limitations & honest gaps

**Q: What is not production-ready here?**
A: Local Docker Compose sandbox only: no cloud deployment executed. Redis, queues/workers, read replicas, HA/DR and hyperscaler/heterogeneous infra are design narrative, not implemented in code. The CI judge needs a model key and is enabled by policy; in this exercise it ran locally with the same pipeline. Exact single-tag, case-sensitive filtering only; no tag management. Some follow-up cards remain in Backlog.

**Q: Are you hiding weaknesses?**
A: No. The vulnerable commit stays in feature-branch history as the demo fixture, but master contains the fix. Minor advisories (Medium/Low) are reported but non-blocking by policy and tracked in the PR/repo as normal follow-up items; tightening the policy would make them blocking. Base-branch script pinning limits but does not eliminate prompt-injection/supply-chain risk; human merge approval remains the backstop.

**Q: If asked for code-level detail?**
A: Keep it brief and factual: the details are tracked in the PR and repo as ordinary follow-up items; only expand if specifically asked. The talk intentionally stays at workflow and architecture level.
