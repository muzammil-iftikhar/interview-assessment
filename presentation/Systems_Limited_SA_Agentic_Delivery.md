---
title: "Agentic Application Delivery"
subtitle: "Solutions Architect Interview · Systems Limited"
author: "Muzammil Iftikhar"
date: "Monday, 21 December 2026"
---

# What the app is — and why

- A deliberately simple **multi-user item/task tracker**: login, create/edit/delete items (title, description, **tags**), filter by tag.
- **React SPA → FastAPI API → PostgreSQL**, running locally as a single Docker Compose stack.
- **Purpose:** give the end-to-end **agentic delivery lifecycle and architecture reasoning** a real codebase to work on in a two-day exercise; product complexity is not the point.
- The same workflow and architecture patterns map directly to enterprise workloads.

::: notes
(20 sec) "For the prepared exercise I forked a small open-source full-stack starter: a multi-user task/item tracker with login, CRUD items, tags and tag filtering, built with React, FastAPI and PostgreSQL and running in Docker. The app is intentionally simple. Its purpose is to give a real codebase for an end-to-end agentic engineering and architecture workflow, and the same delivery approach maps to enterprise-scale workloads."
:::

# Strategy — how the work was structured

- Forked the public repo into my own repository (single remote; no upstream), then **spec + ADR first**.
- Ran a coding agent with **subagents** (`scout`, `researcher`, `worker`) across **three parallel git worktrees**.
- Provided context through **AGENTS.md, the feature spec/ADR, skills and board cards**, not one-off prompts.
- Kept work visible on a **Backlog.md live kanban**: Backlog → In Progress → Review → Judge Running → Changes Requested → Done.
- **Automation inside the sandbox; human approval at merge and outside the sandbox.**

::: notes
(30 sec) Emphasise: the agent is part of the workflow. Context is deliberate: repo instructions, spec/ADR, installed skills (agent-skills + security-audit), and tasks on a shared board. Three parallel worktrees (backend, frontend, ops/CI) ran concurrently; the orchestrator integrated and validated. Human approval is mandatory for merge/deployment; routine edits/tests in sandbox were automated. This maps to the assessment's plan → design → build → test → deploy → maintain lifecycle.
:::

# Architecture — local Docker sandbox

![Local Docker sandbox and agentic engineering plane](img/architecture.png)

::: notes
(30 sec) Walk top-to-bottom: (1) agent workbench with skills/MCP/board and parallel worktrees; (2) quality gate: PR → CI → read-only judge using Cloudflare security-audit skill → ACCEPT/REJECT → human merge, with post-merge revert path; (3) runtime: browser → Traefik → FastAPI container serving API + built React SPA → PostgreSQL 18. One deployable backend image; Alembic migrations on prestart. Simple, and deliberately local Docker so the demo has no cloud dependency.
:::

# Agentic workflow in motion

- **Context → plan → build → validate → judge → deploy → maintain.**
- Three parallel tasks: **backend** (tags/migration/filter), **frontend** (form/column/filter), **ops/CI** (Playwright Docker fix + judge workflow).
- **MCP in use:** GitHub (PR/comments), Context7 (docs grounding), chrome-devtools (live browser smoke).
- **Validation:** 73 backend tests / 93% coverage; Playwright e2e across 4 shards; CI (backend, Compose build, security lint, pre-commit) green.
- **Live board:** every task/stage visible and updated by the agents from the main checkout; the orchestrator owns integration and merges.

::: notes
(60 sec) Show the board and describe three concurrent worktree tasks: backend, frontend, ops. Mention MCP concretely: Context7 for current library docs, GitHub MCP for PR/comments, chrome-devtools MCP for a live browser login/items/filter smoke test on localhost. Validation is automated and visible in CI. Point out the unified board shows stages and assignees; rejection moves a card to Changes Requested, only ACCEPT moves it to Done.
:::

# Judge gate — review at agent speed

- Read-only judge on every PR: **Cloudflare security-audit** diff review + edge-case/correctness review.
- **Only Critical/High issues block merge** (`--fail-on high`); Medium/Low findings are recorded as advisory follow-ups.
- Demo on PR #1: deliberately seeded critical issue → **REJECT** → fixed → re-reviewed → **ACCEPT** → human merge.
- Verdict is posted on the PR and the card; a rejected card stays in **Changes Requested** until fixed and re-reviewed.
- Post-merge incremental audit: **REJECT opens an auto-revert PR** and blocks deployment.

::: notes
(60 sec) I added the judge gate myself: an agent that reviews each change for security, correctness, edge cases and tests using Cloudflare's security-audit skill. It caught the deliberately seeded critical issue on the feature branch (never on master); the card moved to Changes Requested with findings; after the fix it was accepted and merged. The policy is thresholded on purpose: only Critical/High block, and minor issues are follow-ups so review doesn't stall. Explain fail-closed behaviour and the post-merge safety net.
:::

# Live evidence

![Backlog.md live kanban after PR #1 merged](img/kanban-board.png)

::: notes
(30 sec) Show the board briefly: 13 cards Done, including judge review, SQLi fix, integration, local deploy; only rehearsal/recording remains. Show PR #1 if asked: REJECT comment then ACCEPT comment; CI checks green. Keep this to evidence, not code detail.
:::

# Scaling model (presentation only)

- **Stateless tier:** React SPA + FastAPI replicas behind a load balancer / ingress; scale horizontally with health checks and rolling releases.
- **Stateful tier:** PostgreSQL on a managed instance with backups, read replicas and connection pooling; vertical scale for the primary.
- **Performance:** Redis cache, session strategy (stateless JWT today; shared Redis sessions/cookies for revocation), asynchronous work via a queue and workers.
- **Resilience:** multiple availability zones, regional DR topology; define RTO/RPO, failure domains, backup/restore tests.
- **Contracts:** stateless APIs, idempotent workers, migrations backward compatible during rollout.

::: notes
(40 sec) This part is deliberately presentation-only; I did not build Redis/queue/HA in two days. Walk the model: API is stateless so horizontal scaling is natural; Postgres is the stateful tier; move email/async tasks to a queue; caching for hot reads; session handling evolves from local JWT to shared store when revocation is required; multi-AZ and DR with explicit RTO/RPO. Mention trade-offs: managed services reduce ops, self-hosting reduces lock-in.
:::

# Portability and heterogeneous estate

- **Portable core:** containers + PostgreSQL + externalised config/secrets; maps to Azure (Container Apps/AKS + Flexible Server), AWS (ECS/EKS + RDS), GCP (Cloud Run/GKE + Cloud SQL).
- **Heterogeneous infrastructure:** public cloud, private cloud, VMs/hypervisors and Kubernetes, with consistent packaging, deployment and policy.
- **Data and integration:** consistency, replication, network latency and connectivity; service dependencies documented.
- **Identity and secrets:** Entra ID / managed identities, Key Vault / equivalent secret managers; least privilege.
- **Trade-off:** managed platform speed vs portability and control; decide per workload, keep the core portable.

::: notes
(35 sec) Explain how the same artifacts deploy across hyperscalers and mixed estates. Emphasise that the application stays simple: containers and Postgres are the portability anchor; cloud-specific services sit around them behind clear interfaces. Call out identity/secrets and network connectivity as the usual integration pain points.
:::

# Operations and the road to agentic CI/CD

- **Observability:** unified logs, metrics and traces (OpenTelemetry, Prometheus/Grafana, EFK); health checks, SLOs and alerts.
- **Governance and security:** policy-as-code, least privilege, audit logs, cost guardrails and deployment controls.
- **Day-2:** patching, capacity, backup/DR drills, incident response and runbooks.
- **Evolution:** judge gate in CI → automated remediation/auto-revert → broader agentic CI/CD with policy enforcement.
- **Takeaway:** a simple app and a real agentic workflow, repeatable and ready to scale.

::: notes
(30 sec) Close by linking today’s sandbox to the operating model: observability and policy first, then progressively automate what is safe. Summarise the three layers: architecture (simple portable core), agentic workflow (context + skills + subagents + board), and judgement (security-audit judge gate with human approval at boundaries). Be explicit that local Docker deployment and scaling/Redis/OTel content are intentionally demonstration-level/narrative.
:::

# Appendix — if asked for detail

- **Repo/PR:** github.com/muzammil-iftikhar/interview-assessment · PR #1 merged (REJECT → fix → ACCEPT visible in comments).
- **Local sandbox:** localhost:8000 (API + SPA) and localhost (Traefik); docs at /docs; seeded item “Interview demo item” with tags demo, fastapi.
- **CI:** backend tests, Playwright 4 shards, Docker Compose build, Zizmor and pre-commit, all green on final PR.
- **Judge:** Cloudflare security-audit skill + edge-case review; local run used for demo; workflow ready in repo gated by repository variables/secrets.
- **Honest limits:** local Docker only; Redis/queue/HA/OTel are scaling narrative; minor code-level advisories are tracked as follow-up items.
