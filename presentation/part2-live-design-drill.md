# Part 2 — 30-Minute Live Architecture Design Drill (Excalidraw / draw.io)

**Ground rules:** clarify before drawing; narrate every box and arrow; write assumptions and open questions on the canvas; label every trust boundary; prefer a simple design you can defend over a complete one you cannot.

## 0–5 min — Frame the problem (say it out loud)

Ask, in this order (cap ~4 min):
1. **Outcome & users:** Who uses it, what decision/transaction does it enable, what fails if it is down?
2. **Scope:** In scope for v1 vs explicitly out? Read/write paths, channels (web/mobile/API/batch/agents).
3. **Tenancy & data:** Single vs multi-tenant; data classification, residency, retention, audit/compliance (PII, claims, documents).
4. **Quality attributes (make them measurable):** Availability/SLO (e.g. 99.9%), p95 latency, throughput (peak TPS/docs/day), RTO/RPO, cost ceiling, time-to-market.
5. **Constraints:** Existing cloud/on-prem, network (ExpressRoute/VPN/air-gap), identity provider, team skills, budget, timeline.
6. **Assumptions:** State 5–7 concrete assumptions; park unknowns in a “Questions” box on canvas.

**Frame script:** “I’ll assume X for now, draw the happy path first, then layer security, DR and ops. Stop me if an assumption is wrong.”

## 5–20 min — Design in layers (continuous narration)

Draw and narrate in this order. For each layer say: *what it is, why it is there, the alternative, and the trade-off.*

| # | Layer | Draw / narrate | Narration cue |
|---|-------|----------------|---------------|
| 1 | **Client / edge / network** | Users/channels -> DNS -> Front Door/WAF/CDN -> APIM -> VNet/hub-spoke, private endpoints, firewall, ExpressRoute/VPN to on-prem | “TLS terminates at the edge; APIM does authN/authZ, throttling, versioning; workload is private.” |
| 2 | **Compute** | Container Apps (simple, scale-to-zero) or AKS (complex, portable, fine control); ingress controller, worker pools, jobs/functions | “Choose Container Apps unless we need portable K8s, custom networking, or GPUs.” |
| 3 | **Data** | Postgres Flexible Server (zone-redundant HA, PITR, read replica), Blob Storage (immutable/legal hold, lifecycle, versioning), Redis cache; tenant key/RLS strategy | “Postgres is system of record; Blob holds documents; cache only hot reads; no secrets in code.” |
| 4 | **Async / integration** | Service Bus queues/topics, outbox pattern, idempotency keys, retries/backoff, DLQ; on-prem connectors (BizTalk/SAP/hypervisor APIs) via relay or private link | “Everything slow or failure-prone is async and idempotent; failures land in DLQ with replay.” |
| 5 | **Security / identity** | Entra ID (B2B/B2C), OIDC/OAuth2, RBAC/roles, managed identities end-to-end, Key Vault + CMK, private endpoints, audit logging, tenant isolation | “No connection strings; identities are managed; trust boundaries are drawn and labeled.” |
| 6 | **Observability / ops** | Azure Monitor + OpenTelemetry, App Insights, structured logs/metrics/traces, SLO dashboards, alerts, IaC + GitOps (Flux/ArgoCD), CI/CD gates, cost tags | “Every request carries correlation ID; we alert on SLO burn, not CPU; rollback is Git revert.” |

**Layer-done check:** every arrow is labeled (protocol/purpose), every external dependency has a failure mode, and every trust boundary is drawn.

## (a) Worked sample scenario — Multi-tenant claims & document processing SaaS

**Prompt:** Insurer-facing SaaS that ingests claims documents, extracts/routes them, and syncs with on-prem systems. Multi-tenant; 5k tenants; 200 docs/sec peak; 99.9% SLO; 15-min RPO / 1-hour RTO.

**Assumptions (write on canvas):** (1) Entra ID is IdP with B2B guest insurers; (2) one Azure region primary + paired secondary for DR; (3) tenant isolation via tenant_id + Postgres RLS, dedicated Blob containers; (4) OCR/AI optional first release, async workers; (5) on-prem integration over ExpressRoute with a small on-prem gateway; (6) regulated docs need 7-year immutable retention; (7) small platform team (~6 engineers) favors managed services.

**Sketch:**
```
Insurer users / APIs
   -> Front Door + WAF -> APIM (OIDC, rate limit, versioning)
   -> Container Apps [api]  (or AKS if portability/custom net needed)
   -> Postgres Flexible Server (HA, PITR, RLS by tenant) + Redis
   -> Blob Storage (documents, immutability, lifecycle)
   -> Service Bus (ingest/extract/sync queues + DLQ)
        -> Container Apps [workers + Durable jobs]
        -> on-prem gateway (ExpressRoute) -> legacy claims / hypervisor APIs
Entra ID / managed identities -> Key Vault -> all services
Azure Monitor + OpenTelemetry -> Logs / Metrics / Traces / Alerts
GitHub Actions -> ACR -> GitOps (Flux) -> Container Apps envs (primary/secondary)
```

**Key trade-offs to say:** Container Apps over AKS (lower ops burden vs less portability/custom networking); shared Postgres + RLS over DB-per-tenant (cost/simplicity vs noisy-neighbor and blast radius); async Service Bus + outbox (resilience vs eventual consistency); active-passive multi-region over active-active (simpler conflict handling, higher RTO vs lower write availability); managed identity over stored credentials (rotation removed, less flexible cross-tenant tooling).

## 20–27 min — Stress-test checklist

- **Scale:** peak vs average, hot tenants, queue backlog, DB connections/pooling, file size limits, autoscale signals and cold starts.
- **Failure scenarios:** zone loss, region loss, DB failover, Service Bus outage/DLQ, on-prem link down, dependency throttling, poison messages; degraded-mode behavior for each.
- **Security / trust boundaries:** tenant isolation/IDOR, authZ at APIM + service, prompt/input validation, SSRF from document URLs, storage SAS scope, secretless access, encryption in transit/at rest, audit trail.
- **DR / RTO / RPO:** backup/PITR retention, Blob replication (GRS/RA-GRS), IaC redeploy in secondary, DNS/Front Door failover, runbook and test cadence.
- **Deployment:** IaC + GitOps, migrations strategy (expand/contract), canary/blue-green, rollback, feature flags.
- **Observability:** SLOs, golden signals, distributed tracing, DLQ alerting, tenant-level dashboards.
- **Cost:** scale-to-zero vs reserved, storage lifecycle, egress/replication, log retention, per-tenant unit economics.

## 27–30 min — Summarize

1. **Architecture in 3 sentences** (walk the happy path, then the failure path).
2. **Top 3 trade-offs** you made and what would change the decision.
3. **Unresolved questions** (on canvas) needing business input.
4. **Next validation:** spike/PoC, load test, threat model, DR game-day, cost estimate — with owners/timeframes.

## (b) Excalidraw drawing order (reusable)

**Legend:** blue = client/edge; green = compute; yellow = data; purple = async/integration; red dashed = trust boundary; orange = security/identity; grey = observability/ops.
**Order (boxes first, arrows last):**
1. Draw 5 swimlane boxes: Client/Edge, Compute, Data, Integration, External (on-prem/SaaS).
2. Add external users + on-prem systems at edges; draw **red dashed trust boundaries** (internet/edge, workload VNet, data, on-prem).
3. Place compute + data boxes inside boundaries; add Service Bus between compute and workers.
4. Add identity/Key Vault box spanning lanes; draw dashed identity arrows.
5. Add observability bar at bottom; draw dotted telemetry arrows only from key components.
6. Draw solid request arrows (numbered 1–6 happy path); add async arrows with queue names and retry/DLQ notes.
7. Add sticky notes: assumptions, SLOs, DR targets, open questions.

## (c) Common ad-hoc scenario variants

| Scenario | First 5 questions | Skeleton design |
|----------|-------------------|-----------------|
| **Migrate legacy integration to cloud** | What protocols/contracts (SOAP/file/SFTP/MQ)? Volume & SLA? Cutover window? On-prem dependencies? Data residency? | Edge gateway / VPN-ExpressRoute -> API adapter on Container Apps -> Service Bus topic -> canonical mapper -> Postgres/Blob; strangler facade; dual-run + reconciliation; DLQ/replay; Key Vault + MI; OTel + dashboards; phased cutover |
| **High-volume telecom event processing** | Events/sec peak + burst? Ordering/dedup needs? Latency SLO? Retention/replay? Geo/regulatory? | Edge ingest (APIM/Event Hubs/Front Door) -> partitioned stream (Event Hubs/Kafka) -> stateless consumers (AKS/Container Apps) -> hot store (Cosmos/Postgres time-series) + cold lake/Blob; idempotent keys + dead-letter; multi-region active-active; per-partition scaling; OTel + SLO alerts |
| **AI agent platform** | Use cases/tools & autonomy level? Data sensitivity/prompt injection? Model hosting (Foundry/OpenAI/self-host)? Eval/guardrails? Cost/latency budget? | Front Door/WAF -> APIM (auth, quota) -> Agent orchestrator (Container Apps/AKS) with tool registry/MCP; Azure AI Foundry models; Blob/Postgres + vector store; Redis session; Service Bus for long-running jobs; Key Vault/MI; guardrails + eval harness; tracing/token cost dashboards; human approval gate |

## (d) 30-min timer script & practice checklist

- **0:00–5:00** clarify + assumptions on canvas; **5:00–9:00** edge/network + compute; **9:00–13:00** data + async; **13:00–17:00** security + observability; **17:00–20:00** walk happy path; **20:00–27:00** stress-test; **27:00–30:00** summarize.
- **Practice:** 3 solo dry-runs with timer; record 60-sec playback; verify every arrow labeled; keep max 15 boxes; pre-write legend and 6 sticky assumptions; prepare 2 “if wrong assumption then…” pivots; do one variant cold (legacy / telecom / AI).
