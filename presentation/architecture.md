# Architecture Diagrams

## (a) Local Docker Compose sandbox (deployed target)

```mermaid
flowchart TB
  Browser["Browser<br/>http://localhost"]
  subgraph Sandbox["Local Docker Compose sandbox"]
    Traefik["Traefik v3.7 :80<br/>(dashboard :8090)"]
    Backend["FastAPI container :8000<br/>serves React SPA + /api/v1<br/>(Swagger /docs)"]
    DB[("PostgreSQL 18<br/>app-db-data :5432")]
    Mailpit["Mailpit<br/>UI :8025 / SMTP :1025"]
    Adminer["Adminer :8080"]
    Playwright["Playwright test container<br/>frontend/Dockerfile.playwright"]
  end
  subgraph Agentic["Agentic workflow (host)"]
    Pi["pi orchestrator + worker subagents<br/>t1/t2/t3 git worktrees"]
    Board["Backlog.md board<br/>backlog/ (6 columns)"]
    MCP["MCP servers: GitHub (47 tools),<br/>Context7 (docs), chrome-devtools"]
    Judge["Local read-only judge<br/>build-packet.cjs -> judge -> gate.cjs --fail-on high"]
  end
  subgraph GitHub["GitHub"]
    PR["PR #1 / master"]
    CI["Actions: Test Backend, Playwright (4 shards),<br/>Docker Compose, zizmor, pre-commit, Judge"]
  end

  Browser --> Traefik --> Backend
  Traefik --> Adminer --> DB
  Backend --> DB
  Backend --> Mailpit
  Playwright -->|"http://backend:8000"| Backend
  Pi -->|"edits, tests, docker compose"| Sandbox
  Pi -->|"backlog CLI"| Board
  Pi --> MCP
  Pi -->|"git push / open PR"| PR
  PR --> CI -->|"checks + verdict comment"| PR
  Judge -->|"verdict (local)"| PR
  CI -->|"ACCEPT/REJECT"| Board
```

Local URLs: app `http://localhost` (Traefik) or `http://localhost:8000` (FastAPI); docs `http://localhost:8000/docs`; Mailpit `http://localhost:8025`; Adminer `http://localhost:8080`; Traefik UI `http://localhost:8090`.

## (b) Scaling evolution on cloud

```mermaid
flowchart TB
  User["Users"] --> DNS["DNS + WAF/CDN + DDoS"]
  DNS --> LB["L7 Load Balancer / Ingress<br/>multi-AZ"]
  LB --> API1["Stateless FastAPI pod"]
  LB --> API2["Stateless FastAPI pod (HPA)"]
  API1 --> Redis[("Redis<br/>cache + sessions + rate limit")]
  API2 --> Redis
  API1 --> Primary[("Postgres primary<br/>multi-AZ")]
  API2 --> Primary
  Primary -->|"async/sync replication"| Replica[("Postgres read replica(s)")]
  API1 --> Queue["Queue<br/>SQS/Service Bus/PubSub"]
  Queue --> Workers["Async workers<br/>email, exports, reindex"]
  Workers --> Primary
  API1 --> Obj[("Object storage<br/>S3/Blob/GCS")]
  API1 --> OTel["OpenTelemetry SDK"]
  Workers --> OTel
  OTel --> Obs["Prometheus + Grafana<br/>logs: EFK/OpenSearch<br/>traces + alerts/SLOs"]
  subgraph Identity["Platform"]
    IdP["OIDC IdP / workload identity"]
    Secrets["Vault / KMS secrets"]
    Policy["OPA/Kyverno + signed images/SBOM"]
  end
  LB -.-> IdP
  API1 -.-> Secrets
  API1 -.-> Policy
  Replica -.->|"DR region"| DR[("Cross-region replica<br/>PITR backups RTO/RPO")]
```

## (c) Judge gate flow (PR + post-merge)

```mermaid
flowchart TD
  Open["PR opened / synchronized / reopened<br/>(branch -> master, same repo only)"] --> Checkout["checkout fetch-depth 0<br/>pin skill scripts from base branch"]
  Checkout --> Packet["build-packet.cjs<br/>security packet + edge-case packet"]
  Packet --> Sec["Read-only security reviewer<br/>Cloudflare security-audit diff-review"]
  Packet --> Edge["Read-only edge-case reviewer<br/>correctness, API/DB, authz, tests, concurrency, perf"]
  Sec --> Gate["gate.cjs --fail-on high<br/>exit 0 pass; 1 blocking; 2/4 fail-closed"]
  Edge --> Gate
  Gate --> Verdict{"Both passes exit 0?"}
  Verdict -->|"yes: ACCEPT"| CommentA["PR comment + required check<br/>card Judge Running -> Done<br/>(after human merge approval)"]
  Verdict -->|"no: REJECT"| CommentR["PR comment + required check<br/>card -> Changes Requested<br/>(card stays until fixed)"]
  CommentR --> Fix["Fix on same branch<br/>new commit re-runs judge"]
  Fix --> Open
  CommentA --> Merge["Human merges to master"]
  Merge --> Post["Post-merge incremental audit<br/>base = github.event.before"]
  Post --> PostVerdict{"Verdict / gate exits"}
  PostVerdict -->|"ACCEPT (0)"| Done["Done"]
  PostVerdict -->|"REJECT (1 blocking)"| Revert["Open revert PR<br/>revert/judge-SHA-RUN-ATTEMPT"]
  PostVerdict -->|"exit 2 or 4"| Fail["Fail loudly; no auto revert PR<br/>(no blocking finding established)"]
  Revert --> Open
```
