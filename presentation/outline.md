# Part 1 — 10-Minute Talk: Agentic Delivery Lifecycle + Architecture (Item Tags Demo)

Run of show: 0–2 min problem framing/strategy · 2–7 min working flow described at agentic-engineering + architecture level · 7–10 min scaling, operations and judge evolution. Speaker cues in **[brackets]**.

## What the app is / 30-second answer

**The pitch (say this first):**
> "This is a multi-user item/task tracker: you log in, create, edit, and delete items with a title, description and tags, and filter by tag. The UI is React, the API is FastAPI, the database is PostgreSQL, all in Docker. I used it as the codebase to demonstrate the agentic delivery lifecycle and architecture reasoning in a 2-day exercise. The same approach maps directly to enterprise workloads."

- What it does: login; create/edit/delete items with title, description, tags; filter by tag.
- Stack: React SPA + FastAPI API + PostgreSQL, running in Docker Compose.
- Why this app: shipping tags + filter end to end exercises schema, migration, API contract, UI, tests, CI and review without product clutter hiding the workflow.

---

## 0–2 min — Problem framing + strategy

**0:00–0:30 — What we're demonstrating.** [Slow]
- Frame it as how I deliver and defend a change with agents, not a feature demo.
- The slice: add tags to items and filter by tag across data, API, UI, tests, CI and review.

**0:30–1:15 — Strategy: spec first, board visible, parallel work.**
- Spec + ADR written before code: contract, chosen data shape, trade-offs and deliberately deferred work.
- Backlog.md board: Backlog → In Progress → Review → Judge Running → Changes Requested → Done; one card per task.
- Three parallel worker agents in isolated git worktrees (backend, frontend, ops) with disjoint ownership and no shared edits; the orchestrator owns integration, client regeneration, tests and the board.

**1:15–2:00 — Agent tooling and context.**
- Project-local feature workflow: `.pi/extensions/feature-workflow.ts` provides `/feature --name <branch-name> <requirement>` and a project skill drives clarify → spec → plan → implement → verify → PR → judge → Ready to Merge → human merge + image publish; the orchestrator delegates work to subagents, uses worktrees for parallel tasks, mirrors each plan task to a Backlog.md card labeled with the feature branch, and pauses for spec, plan and local-test approval; Cloudflare security-audit and framework package skills live in `.agents/skills/`.
- Context layering: project guide (scope, commands, approvals, security), spec/ADR, board cards with acceptance criteria, skills, and facts read from the repo.
- MCP servers: GitHub (issues/PRs/reviews), Context7 (current library docs), chrome-devtools (browser checks). Read-only scouts for recon; read-only judge for review.

---

## 2–7 min — Working flow + evidence

**2:00–2:45 — Architecture of the demo.** [Show architecture.md (a)]
- Browser → Traefik → FastAPI container (serves React SPA + API) → PostgreSQL; plus a Playwright test container for e2e checks, all local Docker Compose.
- Deliberate simplicity: one deployable app + one database, so attention stays on the delivery flow, not infra plumbing.
- Built on the official FastAPI full-stack template: auth, migrations, generated API client and tests already solved, giving a realistic vertical slice instead of boilerplate.

**2:45–4:00 — Building the slice (agentic-engineering level).** [Point at board + PR]
- Backend card: data model + migration + API contract + tests; frontend card: add/edit tags, tags column, filter UI, e2e; ops card: test-environment fix + judge workflow and policy.
- API contract preserved, owner/superuser scoping untouched, frontend API client regenerated rather than hand-edited.
- Agents worked in parallel worktrees, one card each, never editing the board from worktrees; orchestrator integrated and opened PR #1.

**4:00–4:45 — Validation + CI evidence.** [Show README badges + Actions]
- Automated gates: backend tests (73 passing, 93% coverage), frontend build/lint, Playwright e2e (4 shards), Docker Compose test, workflow-security scan, pre-commit and the judge.
- All required checks green on the accepted change; merge to master is human-approved.
- Test-environment issue found upstream was fixed as part of the ops card (issue #2491).

**4:45–6:15 — The judge gate: REJECT → fix → ACCEPT.** [Show PR #1 + board cards]
- Policy: every PR to master triggers a read-only judge that runs a security diff review with the Cloudflare security-audit skill and an edge-case review (correctness, API/DB migration compatibility, authz/IDOR, tests, concurrency, performance).
- Critical/High findings block; Medium/Low are reported as advisory and do not block. The gate fails closed if the review is missing or malformed, or the diff is too large to review completely.
- Live story: the feature branch contained a deliberately seeded critical SQL injection bug. Judge returned **REJECT** pre-merge with a PR comment and the card moved to Changes Requested.
- Fix: parameterized query + regression tests; re-review returned **ACCEPT** with advisories only; human merged; card Done. The bug never touched master.
- Post-merge safety net: incremental audit on push to master; a blocking finding opens a revert PR, never a force-push.

**6:15–7:00 — Reproducible + auditable.**
- Every stage leaves a trail: spec/ADR, board cards/comments, commits, PR review comment with both gate reports, CI checks.
- The same gate runs locally with the same packet → judge → gate pipeline, so developers get feedback before pushing.
- Policy, judge workflow and skills live in the repo, so the workflow itself is reviewable and improvable.

---

## 7–10 min — Scaling, operating, and judge evolution

**7:00–7:45 — Scaling model.** [Diagram (b)]
- Split stateless (FastAPI/React API tier) from stateful (Postgres, Redis, object storage, queue).
- API: horizontal scaling on CPU/RPS/latency, vertical only as short-term relief, no sticky sessions.
- Traffic: DNS → WAF/CDN → L7 load balancer/Ingress across AZs; readiness/liveness probes; graceful shutdown and connection draining.
- Caching: Redis cache-aside with TTL and explicit invalidation for hot reads and rate limiting; protect against stampede.
- Sessions: today a browser token; hardening path is httpOnly Secure cookie + server-side session store with rotation/revocation.
- Async: queue + workers for email, exports, reindexing; idempotency keys, retries, dead-letter queues.
- Data: primary + read replicas, connection pooling, add the deferred tag index when filter volume warrants it (ADR documents the trigger).

**7:45–8:30 — Resilience, portability, heterogeneous infra.**
- AZ/region: ≥2 AZs, standby replication, DR region with async replication; agree RTO/RPO with the business (e.g. RPO minutes, RTO ~1h), PITR backups, restore drills.
- Portability mapping: AWS ALB/WAF + EKS/ECS + RDS/Aurora + ElastiCache + SQS/SNS + S3; Azure Front Door/App Gateway + AKS/App Service + Azure Database for PostgreSQL + Azure Cache for Redis + Service Bus + Blob; GCP Cloud Load Balancing/Cloud Armor + GKE/Cloud Run + Cloud SQL/AlloyDB + Memorystore + Pub/Sub + GCS.
- Heterogeneous: Kubernetes (cloud or on-prem), VMs, private data centers, VMware/KVM; standardize on OCI images, Helm/Kustomize, Terraform IaC and GitOps, and keep ingress/service mesh abstracted.
- Data/integration: outbox + CDC, idempotent consumers, schema registry, reconciliation; replication-lag and consistency-vs-latency trade-offs.
- Identity/secrets: OIDC/SSO, workload identity/SPIFFE, secrets in Vault/KMS/Key Vault/Secret Manager, never in the repo.

**8:30–9:15 — Operational model + day-2.**
- Observability: OpenTelemetry traces/metrics/logs → Prometheus/Grafana + log search (or cloud equivalents); RED/USE dashboards, SLOs + error budgets, symptom-based alerts, audit logs, synthetic checks.
- Policy: OPA/Kyverno admission control, signed images + SBOM, pinned CI actions, least-privilege IAM, dependency scanning.
- Cost: right-sizing, autoscaling, spot for workers, storage lifecycle, budget alerts, per-environment tagging.
- Day-2: runbooks, on-call, backup/restore and DR game-days, patching, expand/contract migration playbook, incident postmortems.

**9:15–10:00 — Judge gate evolution to agentic CI/CD.** [Diagram (c)]
- Today: PR-triggered read-only reviewers, base-branch scripts pinned, no privileged execution for fork PRs, human merge approval retained.
- Roadmap: org-wide reusable workflow, findings surfaced in code scanning, risk-tiered gates (critical services stricter), automated board/audit trail, eval set built from real REJECT/ACCEPT cases.
- Principle: agents propose and gate; deterministic tests and humans remain the decision makers.

---

## What not to mention / if asked for detail

- Keep code-level minutiae out of the talk: file/line references, SQL/query syntax, linter/type-checker names, index names, schema/nullable details, UI input formatting, scanner output formats/exit-code internals, revert-branch naming.
- Minor code-level advisories are tracked in the PR/repo as normal follow-up items, not part of the talk. Mention them only if explicitly asked, and frame them plainly as ordinary follow-up work.

## Evidence quick reference

- App: multi-user item/task tracker; login, CRUD items with tags, filter by tag; React + FastAPI + PostgreSQL in Docker.
- Repo: https://github.com/muzammil-iftikhar/interview-assessment · PR #1: https://github.com/muzammil-iftikhar/interview-assessment/pull/1
- Docs in repo: feature spec, ADR-0001 (tags), judge policy, project agent guide.
- Evidence: 73 backend tests passing (93% coverage), Playwright e2e green, CI checks green, judge REJECT (seeded critical bug) → fix → ACCEPT, human merge, card Done.
- Upstream fix: issue #2491 (test environment).
