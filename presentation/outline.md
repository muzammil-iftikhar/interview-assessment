# Part 1 — 10-Minute Talk: Item Tags + Filter, Built with an Agentic Workflow

Run of show: 0–2 min problem + strategy · 2–7 min working flow + evidence · 7–10 min scaling + operations.
Speaker timing cues are in **[brackets]**. Every claim is grounded in the repo (commit/PR/board/doc cited).

---

## 0–2 min — Problem framing + strategy

**0:00–0:30 — The ask.** [Slow, frame the interview demo]
- Fork of `fastapi/full-stack-fastapi-template`: FastAPI + React SPA + PostgreSQL 18 + SQLModel + Alembic + pytest + Playwright + Docker Compose.
- Non-trivial vertical slice: `Item.tags: string[]` (default `[]`), `GET /api/v1/items/?tag=<tag>` with exact, case-sensitive match, preserving owner/superuser scoping and pagination.
- Full slice proves the workflow: schema → migration → API → generated OpenAPI client → UI → e2e.

**0:30–1:15 — Repo strategy + board.** [Point to board/commits]
- Spec first: `docs/feature-spec.md` + `docs/adr/0001-item-tags-and-filter.md` (commit `d5d5112`).
- Backlog.md v2 board in `backlog/`: 6 columns — Backlog, In Progress, Review, Judge Running, Changes Requested, Done; 15 cards IA-1…IA-15.
- Three parallel `pi` worktree tasks (one card each, workers never edit `backlog/`):
  - T1 backend, branch `t1-backend-mxuexnbx`, commit `fd3e62b` — models, ARRAY migration, filter API, pytest.
  - T2 frontend, branch `t2-frontend-mxuexnic`, commit `7d2d96d` — tags inputs, column, filter, Playwright.
  - T3 ops, branch `t3-ops-mxuexnkz`, commit `c038cb1` — Playwright Dockerfile fix (#2491), judge workflow + policy.
- Orchestrator owns integration: merged T1/T2/T3 (`caa4b55`, `569804b`, `a60b6aa`), regenerated OpenAPI client (`5b5d79c`), ran tests, opened PR #1.

**1:15–2:00 — Agent tooling.** [Show `.agents/`, `.pi/mcp.json`, board]
- Project-local `.agents/skills/`: 26 addyosmani agent-skills + Cloudflare `security-audit` + symlinked `fastapi`/`sqlmodel` package skills; 10 slash commands in `.pi/prompts/` (`/spec` → `/plan` → `/build` → `/test` → `/review` → `/ship`).
- Context: `AGENTS.md` (commands, scope, approvals, security), spec/ADR, card descriptions/comments.
- MCP: project GitHub MCP connected with 47 tools via `.pi/mcp.json` (IA-7); user-level Context7 for current library docs and chrome-devtools for browser smoke tests.
- Subagents/scouts for recon; read-only judge for review; workers in isolated worktrees/panes.

---

## 2–7 min — Working flow + evidence

**2:00–2:45 — Architecture.** [Show `presentation/architecture.md` diagram (a)]
- Browser → Traefik (:80) → FastAPI container (:8000) serving React SPA + `/api/v1` → PostgreSQL 18 (`db:5432`).
- Support services: Mailpit (:8025 UI / :1025 SMTP), Adminer (:8080), Playwright container against `http://backend:8000`.
- Local sandbox URL (stack up): `http://localhost` (Traefik) or `http://localhost:8000` (FastAPI, Swagger at `/docs`); Adminer `http://localhost:8080`; Mailpit `http://localhost:8025`; Traefik dashboard `http://localhost:8090`.
  - Commands: `docker compose up -d --build`; `docker compose run --rm backend bash scripts/prestart.sh`.

**2:45–4:00 — Tags feature + migration.** [Show `backend/app/api/routes/items.py`, migration]
- Model: `Item.tags` stored as PostgreSQL `ARRAY(VARCHAR)`, `NOT NULL`, server default `'{}'::varchar[]` (backfills existing rows). Migration `8f3c2a1b9d4e_add_tags_to_item.py`, `down_revision = 'fe56fa70289e'`; downgrade drops column.
- Normalization in Pydantic validators: trim, drop empties, dedupe preserving first-seen order, case-sensitive.
- API: create/read/update return `tags`; `PUT /api/v1/items/{id}` (no PATCH) omitted tags preserves, `[]` clears; list filter `tag` applies exact match to both count and data queries: `col(Item.tags).contains([normalized_tag])` at `items.py:29` (`491dceb`); owner scoping (403/404) unchanged.
- Frontend: `AddItem.tsx`/`EditItem.tsx` comma-separated tags input; `columns.tsx` badge column with “No tags”; `_layout/items.tsx` filter input wired to `ItemsService.readItems({ skip: 0, limit: 100, tag })`, query key includes tag, distinct no-match empty state.
- OpenAPI client regenerated (`5b5d79c`) — not hand-edited.

**4:00–4:45 — Tests + CI badges.** [Show README badges + Actions]
- Backend: `73 passed, 93% coverage`, ruff/mypy clean after regression tests (IA-10, `1d6da93`); 26 tests in `backend/tests/api/routes/test_items.py` covering normalization, filter/count/pagination, owner/superuser, quote/SQLi payloads.
- Playwright e2e in `frontend/tests/items.spec.ts` (create/edit tags, filter, clear, toast handling `ffb7db1`).
- CI checks/workflows: **Test Backend**, **Playwright Tests** (4 shards: `shardIndex [1,2,3,4]`), **Test Docker Compose**, **Zizmor** (workflow security; actions pinned to SHAs `92092b0`), **pre-commit**, **Judge**.
- Ops fix: issue #2491 — `frontend/Dockerfile.playwright` now copies `bun` from `oven/bun:1.3.12` stage instead of failing curl install (`c038cb1`).

**4:45–6:15 — Judge gate live demo story.** [Show PR #1 + board cards IA-9/10/11]
- Policy `docs/judge-policy.md`: PR to `master` → checkout → pin skill scripts from base branch → build security + edge-case packets → read-only model judge → `gate.cjs --fail-on high` → ACCEPT/REJECT PR comment + required check.
- Blocking only Critical/High; Medium/Low/advisory reported but non-blocking. Fail closed: exit 2 (malformed/missing) or 4 (diff budget >160000 bytes) = REJECT.
- PR #1 (https://github.com/muzammil-iftikhar/interview-assessment/pull/1):
  1. `512097b` introduced raw f-string SQL in filter at `backend/app/api/routes/items.py:31`: `text(f"EXISTS (... WHERE tag_value = '{normalized_tag}')")`.
  2. Judge verdict **REJECT** on `512097b`: security gate exit 1 — CRITICAL SQLi; edge gate exit 1 — HIGH same SQLi; 1 advisory MEDIUM nullable tags schema mismatch (non-blocking). Comment posted: PR comment `7869267877`; card IA-9 moved to **Changes Requested** (`cf7cd0f`).
  3. Fix `1d6da93`: parameterized `col(Item.tags).any(literal(tag))`, added quote/SQLi regression tests; later hardened to typed `ARRAY.contains` (`491dceb`).
  4. Re-review at `ffb7db1`: security gate 0, edge gate 0, advisories only → **ACCEPT** (IA-11), merged as `edd3c41`; card IA-9 → Done. Advisory Medium/Low never blocked merge.

**6:15–7:00 — Local judge + board commands.** [Terminal-ready]
- Local gate: `node .agents/skills/security-audit/diff-review/build-packet.cjs --base origin/master --head HEAD --out /tmp/packet.md --meta /tmp/meta.json`, read-only judge reply, then `node .agents/skills/security-audit/diff-review/gate.cjs --fail-on high`.
- Board: `backlog board`, `backlog task list --plain`, `backlog task view IA-9 --plain`, `backlog task edit IA-9 --status "Judge Running" --comment "..."`.

---

## 7–10 min — Scaling, operating, and judge evolution

**7:00–7:45 — Scaling model.** [Diagram (b)]
- Clearly split **stateless** (FastAPI/React API tier) from **stateful** (Postgres, Redis, object storage, queue).
- Stateless API: horizontal scaling (HPA on CPU/RPS/latency); vertical as short-term; sticky sessions avoided.
- Load distribution: DNS → WAF/CDN → L7 LB/Ingress across AZs; readiness/liveness probes; graceful shutdown; connection draining.
- Caching: Redis for hot reads (e.g. tag list/filters) + rate limiting; explicit invalidation; cache-aside with TTL; guard stampede.
- Sessions: today JWT in browser localStorage; scale/hardening option is httpOnly Secure cookie + server-side session store (Redis) with rotation/revocation.
- Async jobs: queue (SQS/Service Bus/Pub/Sub or RabbitMQ) + workers for email, exports, reindexing; idempotency keys + retries + DLQ.
- Data tier: Postgres primary + read replicas; PgBouncer/pooling; add GIN index on `tags` when filter volume grows (ADR explicitly defers `ix_item_tags_gin` at demo scale).
- Failure domains: multi-AZ active/active API, Postgres synchronous/async standby, single-writer constraints called out.

**7:45–8:30 — Resilience, portability, heterogeneous infra.** [Diagram (b) callouts]
- AZ/region: deploy across ≥2 AZs; DR region with async replication; documented RTO/RPO (e.g. RPO minutes with async replica, RTO ~1h) — targets to agree with business; backups (PITR + daily snapshots), restore drills.
- Hyperscaler mapping: AWS ALB/WAF + EKS/ECS + RDS/Aurora + ElastiCache + SQS/SNS + S3; Azure Front Door/App Gateway + AKS/App Service + Azure Database for PostgreSQL + Azure Cache for Redis + Service Bus + Blob; GCP Cloud Load Balancing/Cloud Armor + GKE/Cloud Run + Cloud SQL/AlloyDB + Memorystore + Pub/Sub + GCS.
- Heterogeneous: Kubernetes (EKS/AKS/GKE/on-prem), VMs, private data centers, hypervisors (VMware/KVM) — standardize on OCI images, Helm/Kustomize, IaC (Terraform), GitOps; service mesh/ingress abstractions.
- Data/integration: outbox + CDC (Debezium), idempotent consumers, schema registry, reconciliation; consistency vs latency trade-offs; replication lag handling; identity via OIDC/SSO + workload identity/SPIFFE; secrets in Vault/KMS/Key Vault/Secret Manager (never repo).

**8:30–9:15 — Operational model + day-2.** [Runbook view]
- Observability: OpenTelemetry traces/metrics/logs → Prometheus + Grafana + EFK/OpenSearch (or cloud equivalents); RED/USE dashboards, SLOs + error budgets, alerting on symptoms; audit logs; synthetic checks.
- Policy: OPA/Kyverno admission policy, image signing/SBOM (cosign/Syft), zizmor + pinned Actions, least-privilege IAM, dependency scanning.
- Cost: right-sizing, autoscaling, spot for workers, storage lifecycle, budget alerts, per-env tagging.
- Day-2: runbooks, on-call rotation, backup/restore & DR game-days, patching, Postgres/Alembic migration playbook (expand/contract; upgrade/downgrade tested), incident postmortems.

**9:15–10:00 — Judge gate evolution to agentic CI/CD.** [Diagram (c)]
- Current: `JUDGE_ENABLED` + `JUDGE_AGENT_CMD` + `MODEL_API_KEY`; fork PRs skipped/reviewed manually; never `pull_request_target`; read-only reviewers get only model key; base-branch scripts pinned.
- Push to `master`: post-merge incremental audit; blocking finding → revert PR (`revert/judge-<sha>-<run>-<attempt>`), never force-push; exit 2/4 fail loudly, no auto-revert.
- Roadmap: org-wide reusable workflow, SARIF → code scanning, risk-tiered gates (critical services stricter than docs), human-in-the-loop approvals retained for merges, board/audit trail automation, eval set from real REJECT/ACCEPT cases.

---

## Evidence quick reference

- Spec: `docs/feature-spec.md` · ADR: `docs/adr/0001-item-tags-and-filter.md` · Policy: `docs/judge-policy.md` · Repo guide: `AGENTS.md`
- Repo/PR: `https://github.com/muzammil-iftikhar/interview-assessment` · PR #1: `https://github.com/muzammil-iftikhar/interview-assessment/pull/1` · REJECT comment: `7869267877`
- Upstream issue #2491: `https://github.com/fastapi/full-stack-fastapi-template/issues/2491`
- Commits: spec/ADR `d5d5112` · T1 `fd3e62b` · T2 `7d2d96d` · T3 `c038cb1` · integration `5b5d79c` · SQLi `512097b` (items.py:31) · fix `1d6da93` · typed contains `491dceb` · ACCEPT `ffb7db1` · merge `edd3c41`
- Tests: `73 passed, 93% coverage` (IA-10, `1d6da93`); `bash scripts/test.sh`; `cd frontend && bunx playwright test`
- Local stack: `docker compose up -d --build` → `http://localhost` / `http://localhost:8000` / `/docs` / `:8025` / `:8080` / `:8090`
- Board: `backlog board` · `backlog task view IA-9 --plain` · `backlog agent-instructions`
- Local judge: `build-packet.cjs --base origin/master --head HEAD` → read-only judge → `gate.cjs --fail-on high`
