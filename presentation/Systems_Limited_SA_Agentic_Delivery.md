---
title: "Agentic Application Delivery"
subtitle: "Solutions Architect Interview · Systems Limited"
author: "Muzammil Iftikhar"
date: "Monday, 21 December 2026"
---

# The app

- A **multi-user item tracker**: log in, create/edit/delete items with a title, description and **tags**, and filter by tag.
- **React frontend** → **FastAPI backend (Python)** → **PostgreSQL database**, running locally in **Docker Compose**.
- **Purpose:** give the end-to-end **agentic delivery lifecycle and architecture reasoning** a real codebase to work on in a two-day exercise.
- The same workflow and architecture patterns map to enterprise workloads.

::: notes
(40 sec) Cover the app itself: it is a multi-user item tracker. Users log in, create and edit items with titles, descriptions and tags, delete items, and filter by tag. The frontend is React; the backend is FastAPI in Python; the database is PostgreSQL; everything runs locally in Docker Compose with Traefik. I started from the official FastAPI full-stack template, so auth, migrations, the generated API client and tests were already in place; the work is about the delivery workflow.
:::

# The agentic engineering process

The repo uses the Superpowers workflow, installed as a project-local pi package in `.pi/settings.json` (`git:github.com/obra/superpowers`):

- `brainstorming`: turn the request into an agreed design with trade-offs.
- `writing-plans`: split work into small tasks with exact paths and verification steps; mirror each task to a Backlog.md card.
- `executing-plans` / `subagent-driven-development`: implement task by task; dispatch parallel subagents for independent tasks.
- `test-driven-development`: RED → GREEN → REFACTOR for each task.
- `requesting-code-review`: review against the plan; the read-only judge gate checks PRs.
- `finishing-a-development-branch`: verify, merge or open a PR, deploy locally and smoke check.

::: notes
(60 sec) This is the Superpowers workflow used in the demo: brainstorming, writing-plans, executing-plans or subagent-driven-development, TDD, requesting-code-review, then finishing-a-development-branch. Point each step at its artifact: design and ADR; the plan and Backlog cards mirrored from it; worktrees and commits; the 73 backend tests, 93% coverage, Playwright shards and CI; PR #1 review plus the judge gate; local Docker deploy and smoke check. Superpowers is installed as a project-local pi package; skills auto-trigger, with no prompt templates in .pi/prompts/. The project backlog-board-sync skill keeps one Backlog card per plan task moving through In Progress, Review and Done.
:::

# Architecture

![Local Docker sandbox and agentic engineering plane](img/architecture.png)

::: notes
(50 sec) Walk top to bottom: (1) the agent workbench with the orchestrator, subagents and worktrees, live kanban and MCP servers; (2) the quality gate: PR, CI, read-only judge using the Cloudflare security-audit skill, ACCEPT/REJECT, human merge and the post-merge revert path; (3) runtime: browser → Traefik → FastAPI container serving the API and built React SPA → PostgreSQL 18. It runs in local Docker on purpose: no cloud dependency, fully reproducible.
:::

# Demo evidence

- **Validation:** 73 backend tests and 93% coverage; Playwright e2e across 4 shards; CI (backend, Compose build, security lint, pre-commit) green.
- **Board:** Backlog → In Progress → Review → Judge Running → Changes Requested → Done.
- **Three parallel worktree tasks:** backend (tags/migration/filter), frontend (form/column/filter), ops/CI (Playwright Docker fix and judge workflow).
- **MCP in use:** GitHub (PR/comments), Context7 (docs grounding), chrome-devtools (live browser smoke).
- **Local sandbox:** app at localhost:8000, kanban at localhost:6420.

::: notes
(70 sec) Show the evidence: 73 backend tests at 93% coverage, Playwright across four shards, Docker Compose build, workflow security lint and pre-commit all green on the final PR. PR #1 carries the visible REJECT then ACCEPT judge comments. The board has six stages; 13 cards done, 2 in flight. Three parallel tasks ran in separate worktrees (backend, frontend, ops/CI) with scout → researcher → worker subagents. MCP in use: GitHub for PRs/comments, Context7 for docs grounding, chrome-devtools for live browser verification. No cloud account was used.
:::

# Judge gate

- Read-only judge on every PR: **Cloudflare security-audit** diff review plus edge-case and correctness review.
- **Only Critical/High findings block merge** (`--fail-on high`); Medium/Low findings are recorded as advisory follow-ups.
- Demo on PR #1: a critical issue was seeded on a feature branch → **REJECT** → fixed → re-reviewed → **ACCEPT** → human merge.
- The verdict is posted on the PR and the card; a rejected card stays in **Changes Requested** until fixed and re-reviewed.
- Post-merge incremental audit: **REJECT opens an auto-revert PR** and blocks deployment.

::: notes
(100 sec) I added the judge gate on top of the demo. A read-only judge runs on every PR: Cloudflare's security-audit diff review plus edge-case review. Only Critical/High findings block; Medium and Low become advisory follow-ups. On PR #1 a critical issue was seeded on a feature branch, never on master. The judge rejected it, the card moved to Changes Requested, we fixed it and re-reviewed, and the final verdict was ACCEPT before human merge. After merge, a REJECT opens an auto-revert PR and blocks deployment. That fail-closed behaviour matters.
:::

# Scaling and resilience

- **Scale out:** stateless FastAPI replicas behind a load balancer; Redis cache for hot reads; queue and workers for slow jobs; PostgreSQL read replicas and connection pooling.
- **Resilience:** deploy across at least two availability zones; regional DR with explicit RTO and RPO; tested backups and restore drills; backward-compatible migrations during rollout.
- **Design plan for discussion:** these pieces are not built in the local Docker demo.

::: notes
(80 sec) For discussion only; the demo stays on local Docker. Scale out: stateless FastAPI replicas behind a load balancer; Redis for cache and a queue plus workers for slow work; PostgreSQL read replicas and connection pooling; health checks and rolling or canary releases. Resilience: at least two availability zones, regional DR with explicit RTO and RPO, tested backups and restore drills, and backward-compatible migrations during rollout. Mention that these pieces are planned, not built in the local demo.
:::

# Portability and heterogeneous environments

- **Public cloud:** Azure (Container Apps/AKS + Flexible Server), AWS (ECS/EKS + RDS), GCP (Cloud Run/GKE + Cloud SQL).
- **Heterogeneous estate:** private cloud, VMs and hypervisors; Kubernetes on-prem or in cloud; OCI images, Helm and GitOps for consistent delivery.
- **Identity and operations:** OIDC/SSO and workload identity; secrets in Key Vault, KMS or Vault; observability, policy-as-code and cost controls.
- **Trade-off:** managed services reduce operations; a portable core reduces lock-in.

::: notes
(80 sec) Portability: containers and PostgreSQL anchor the core. On Azure that maps to Container Apps or AKS with Flexible Server; on AWS to ECS or EKS with RDS; on GCP to Cloud Run or GKE with Cloud SQL. In a mixed estate add private cloud, VMs and hypervisors, and Kubernetes on-prem or in cloud, with consistent OCI images, Helm and GitOps. Identity and secrets stay external: OIDC/SSO, workload identity, Key Vault, KMS or Vault. Day-2 needs observability, policy-as-code and cost controls. Trade-off: managed services reduce operations; a portable core reduces lock-in, so decide per workload.
:::

# Takeaways

- **Context beats prompts:** spec, skills and board cards make agents predictable.
- **Visibility earns autonomy:** parallel agents need clear control points and approvals.
- **Automate the safe parts:** gate reviews in CI; keep humans at merge and production.
- **Close:** a working app, a real agentic workflow and a judge gate that earns trust.

::: notes
(60 sec) Close with three takeaways: context beats prompts; visibility earns autonomy; automate the safe parts. Then the line: architecture stays portable, agents stay bounded, humans keep the keys. If asked about limits, say honestly: local Docker only; Redis, queue, HA and OpenTelemetry are narrative only, not built; minor code-level advisories are tracked as follow-ups; the CI judge is gated behind repository variables/secrets in this demo; dev secrets are local-only. Repo/PR: github.com/muzammil-iftikhar/interview-assessment (PR #1). Live: localhost:8000, kanban localhost:6420.
:::
