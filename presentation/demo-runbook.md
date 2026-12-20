# Interview Demo Runbook — Systems Limited Solutions Architect (Mon 21 Dec 2026)

## Current state (Sat 19 Dec 2026)
- Repo: https://github.com/muzammil-iftikhar/interview-assessment (public; origin only)
- Default branch: master (feature PR #1 merged as edd3c41; board/docs follow-up commits)
- PR #1: https://github.com/muzammil-iftikhar/interview-assessment/pull/1 (REJECT -> fix -> ACCEPT -> merged)
- CI: Test Backend, Playwright (4 shards), Test Docker Compose, Zizmor, pre-commit all passed; Judge jobs skipped because JUDGE_ENABLED is unset (local judge run used for demo).
- Local sandbox: UP and healthy via Docker Compose (started after final merged master).
  - http://localhost/ (Traefik -> backend SPA) or http://localhost:8000/
  - API docs: http://localhost/docs
  - Login: admin@example.com / changethis (local dev only)
  - Seeded item: "Interview demo item" with tags ["demo", "fastapi"]
  - Traefik dashboard: http://localhost:8090
- Board: Backlog.md v2, 6 columns (Backlog, In Progress, Review, Judge Running, Changes Requested, Done). All cards Done except IA-14 (In Progress: backup recording pending) and IA-15 (Backlog: rehearsal).
- MCP: project .pi/mcp.json GitHub remote (47 tools); Context7 + chrome-devtools + chrome-devtools-live configured globally. Project trusted in ~/.pi/agent/trust.json. Verify from repo: pi mcp list.

## Before the interview (next 2 actions)
1. Record a 2-minute backup video of the working flow (login, items with tags, tag filter, board, PR #1 judge comments) in case Wi-Fi/projector fails.
2. Rehearse the 10-minute talk twice with a timer using presentation/outline.md; then do one 30-minute Part 2 Excalidraw drill using presentation/part2-live-design-drill.md.

## Demo start / verify commands (run in repo root)
```bash
cd ~/personal/interview/interview-assessment
docker compose ps                                   # all healthy
docker compose up -d --wait db backend proxy   # if stopped
curl -sS http://localhost/api/v1/utils/health-check/ # -> true
backlog browser                                     # live kanban board (default http://localhost:6420)
backlog task list --plain                           # CLI board state
pi mcp list                                         # context7, chrome-devtools, github tools
git worktree list                                   # t1-backend, t2-frontend, t3-ops parallel worktrees
```
- Board live-move example (orchestrator/agent owns updates from main checkout):
  `backlog task edit IA-14 -s "In Progress" --comment "..." --comment-author @orchestrator`
- Rebuild/restart backend if code changed on master:
  `docker compose build backend && docker compose up -d --wait backend`
  Migrations/initial data: `docker compose run --rm backend bash scripts/prestart.sh`

## Showing the feature workflow in the demo

The workflow is a project-local pi extension at `.pi/extensions/feature-workflow.ts` plus the skill `.agents/skills/feature-workflow/SKILL.md`. Start a feature with `/feature --name <branch-name> <requirement>`; the extension creates `feat/<branch-name>` from master first, writes state under `.pi/workflow/`, and injects the current phase into every turn. The main session stays the orchestrator; `worker` subagents do the spec, plan, implementation and verification work. In the talk, point at the artifact for each phase (about 60 seconds):

1. **clarify**: `/feature --name <name>` creates `feat/<name>` and asks clarifying questions via `ask_user_question` unless the requirement says `do not ask me clarifying questions`.
2. **spec**: a worker writes `docs/workflows/<slug>/spec.md`; you review/edit and explicitly approve before planning.
3. **plan**: a worker writes `docs/workflows/<slug>/plan.md` with sequential/parallel tasks; the orchestrator creates one Backlog card per task with label `branch:<branch>` and records the card IDs.
4. **implement**: the orchestrator delegates tasks to worker subagents; parallel tasks use `worktree: true` and their branches merge back into the feature branch. Cards move `Backlog → In Progress → Review` with commit/test comments.
5. **verify**: a worker rebuilds Docker, runs migrations and Playwright, and smoke-tests with Chrome DevTools; the orchestrator gives you the local URL and waits for your approval.
6. **PR + judge**: only after your local approval does it push and open the PR; the GitHub Actions Judge runs automatically, moves cards to `Judge Running`, then `Changes Requested` on REJECT or `Ready to Merge` on ACCEPT; a human lead clicks Merge, then the publish workflow pushes `muuzii/interview-assessment` to Docker Hub; local stack update is requested from the pi agent.

The Backlog CLI always runs from the main checkout (`/home/muzammil/personal/interview/interview-assessment`) so the live board at http://127.0.0.1:6420 updates even when work happens in a worktree. The judge workflow is `.github/workflows/judge.yml` and the policy is `docs/judge-policy.md`.

## 10-minute demo flow (see presentation/outline.md for detail)
- 0-2 min: repo fork + problem framing + strategy (spec/ADR, Backlog board, project-local feature workflow with subagents/worktrees, Cloudflare security-audit judge gate, MCP).
- 2-7 min: local Docker architecture + tags feature (ARRAY column/migration/API/UI/generated client) + tests (73 passed, 93% coverage) + CI + #2491 fix + judge gate story:
  - PR #1 initial REJECT at 512097b: Critical SQL injection (backend/app/api/routes/items.py:31 raw f-string SQL) caught by security-audit diff-review; edge review High + Medium advisory; card moved to Changes Requested.
  - Fix 1d6da93 (parameterized filter) + regression tests; hardening 491dceb (ARRAY.contains, ty check + revert always()); final ACCEPT at ffb7db1; merged edd3c41.
  - Threshold: --fail-on high -> only Critical/High block; Medium/Low advisory recorded as follow-ups.
  - Board shows stages Backlog -> In Progress (3 workers) -> Review -> Judge Running -> Changes Requested -> Done.
- 7-10 min: scaling/multi-cloud/heterogeneous/operational model (presentation/architecture.md Mermaid diagrams + outline notes): stateless API, Redis/cache, queues/workers, Postgres replicas/pooling, multi-AZ/region DR, portability AWS/Azure/GCP, on-prem/K8s, observability/identity/cost/day-2, judge evolution to agentic CI/CD.

## Judge evidence (no local files needed)
- PR #1 comments: REJECT 7869267877, ACCEPT 7869362159, final ACCEPT 7869435115/7869545145 (see PR conversation).
- Security-audit skill: .agents/skills/security-audit/diff-review/{build-packet,gate}.cjs; policy docs/judge-policy.md.
- Local judge commands: build packet -> read-only pi judge -> gate --fail-on high (see docs/judge-policy.md).
- Post-merge check: gates exit 0 on merge commit edd3c41 vs 71be366; revert dry run `git revert -m 1 edd3c41` clean (temp worktree removed).

## Known non-blocking advisories (follow-up cards if interviewer asks)
1. ItemUpdate.tags OpenAPI advertises nullable (list[str] | None) while validator returns 422 for explicit null (contract drift).
2. Tag count/length unbounded (no max tag length/count).
3. No GIN index on item.tags for tag filter (fine at demo scale).
4. Comma-separated UI cannot round-trip API-created tags containing commas.
5. Post-merge revert range containing intermediate merge commits needs -m handling (always() fixed).

## Honest limits to state if asked
- Deployment is local Docker Compose only (no cloud account used); cloud scaling/HA/multi-cloud content is presentation-only by design.
- Redis cache, async worker queue, object storage, OpenTelemetry stack are architectural discussion, not implemented in this demo.
- Judge CI workflow is SHA-pinned and ready but gated by JUDGE_ENABLED/JUDGE_AGENT_CMD/MODEL_API_KEY; local pi judge was used for the demo.
- Template retains dev secrets ("changethis") for local only; rotation/secrets manager required for production.
