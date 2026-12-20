# AGENTS.md

## Project

- Systems Limited Solutions Architect interview demo: item tags + filtering.
- Fork of `fastapi/full-stack-fastapi-template` (FastAPI + React + PostgreSQL, SQLModel, Alembic, pytest + Playwright, Docker Compose).
- Git: default branch `master`; single remote `origin` = `github.com:muzammil-iftikhar/interview-assessment`; no `upstream`.

## Feature scope: item tags + filter

- API contract: `Item` has `tags: string[]` (default `[]`); `GET /api/v1/items/?tag=<tag>` filters items by tag while preserving existing owner/superuser scoping and pagination.
- Frontend: add/edit tags on items, show a tags column, and provide a tag filter.
- Regenerate the frontend OpenAPI client after backend API changes.

## Commands

Requires Docker + Compose; backend commands run from `backend/` with `uv`; frontend commands run from the root or `frontend/` with `bun`.

### Local dev

```bash
docker compose up -d db
cd backend && uv sync && uv run bash scripts/prestart.sh
cd backend && uv run fastapi dev                 # http://localhost:8000/docs
bun install
bun run dev                                       # http://localhost:5173
```

### Backend tests and migrations

```bash
# from backend/
cd backend && uv run bash scripts/test.sh        # coverage + pytest tests/ (DB required)
# from repo root, with stack running
docker compose exec backend bash scripts/tests-start.sh [pytest args]
# from repo root
bash scripts/test.sh                             # full isolated compose test run (cleans volumes)
# from backend/
cd backend && uv run alembic revision --autogenerate -m "Add tags to item"
cd backend && uv run alembic upgrade head        # commit generated migration files
```

### Full stack, frontend, Playwright

```bash
# from repo root
docker compose run --rm backend bash scripts/prestart.sh
docker compose watch                             # http://localhost:8000
# from frontend/
cd frontend && bun run build && bun run lint
# from repo root
bash scripts/generate-client.sh                  # regenerate OpenAPI client after backend changes
# Playwright: from repo root, then frontend/
docker compose run --rm backend bash scripts/prestart.sh
docker compose up -d --wait backend
cd frontend && bunx playwright test              # or: bun run test
cd frontend && bunx playwright test --ui         # or: bun run test:ui
```

## Agentic workflow

- Project-local feature workflow: `.pi/extensions/feature-workflow.ts` provides `/feature --name <branch-name> <requirement>`. It creates `feat/<branch-name>` from `master` first, then starts the workflow state in `.pi/workflow/`. Follow `.agents/skills/feature-workflow/SKILL.md` for every phase.
- Phases: `clarify -> spec -> plan -> implement -> verify -> pr -> judge -> ready -> done`. Clarifying questions are asked with the `ask_user_question` tool (one question per call) and skipped only when the requirement says `do not ask me clarifying questions`. The main session orchestrates; spec, planning, implementation and verification run in `worker` subagents. Parallel plan tasks use subagent worktrees and merge back into the feature branch.
- Supporting project skills live in `.agents/skills/`: `feature-workflow`, `backlog-board-sync`, Cloudflare `security-audit` for the judge gate, `library-skills`, and symlinked package skills (`fastapi`, `sqlmodel`).
- No `.pi/prompts/` slash commands and no Superpowers dependency.

## Backlog.md board

- v2 CLI; data lives in `backlog/`. Columns: `Backlog`, `In Progress`, `Review`, `Judge Running`, `Ready to Merge`, `Changes Requested`, `Done`.
- `backlog agent-instructions` — start here for Backlog work; `backlog <command> --help` — options; record changes via CLI only.
- Multi-session rule: multiple `pi` sessions in tmux tabs + git worktrees. The consolidated board lives in the main checkout's `backlog/`; all sessions update it from the main checkout path.
- Workers in worktrees never edit `backlog/`; one card per task; orchestrator owns merges.

### Feature workflow → Backlog sync (mandatory)

- Feature workflow docs live in `docs/workflows/<slug>/spec.md` and `docs/workflows/<slug>/plan.md`. The Backlog.md board is the visible work board; follow `.agents/skills/backlog-board-sync/SKILL.md` whenever a plan is written, approved or executed.
- Immediately after the plan is approved: create **one Backlog card per plan task** via the `backlog` CLI in `Backlog`, with description, spec/plan references, acceptance criteria, dependencies and label `branch:<feature-branch>`. Record the card IDs via `workflow_update`.
- During implementation: move the current card to `In Progress` at task start, then `Review` when its tests/build pass and its commit exists (add a comment with commit SHA and test result). Never leave active work without an `In Progress` card.
- PR/judge stages: `Judge Running` while the judge runs; `Changes Requested` on rejection; `Ready to Merge` after ACCEPT (human lead merges); `Done` after merge and acceptance-criteria check. Keep plan checkboxes and Backlog statuses in sync.
- Run every `backlog` command from the **main checkout** (the board checkout path injected in the workflow state; currently `/home/muzammil/personal/interview/interview-assessment`), even when a worktree is active. Never edit `backlog/` files directly; worktree workers report to the main session, which owns the board.

## Judge gate policy

- On every PR to `master`, a read-only judge agent runs Cloudflare `security-audit` diff-review plus edge-case review (correctness, API/DB migration compatibility, authz/IDOR, tests, concurrency, performance).
- Security gate uses `--fail-on high` (skill values: `critical`, `high`, `medium`, `low`, `never`; default `high`). Blocking: Critical/High; Medium/Low/Info are advisory only.
- Correctness review blocks only security, data loss, broken API contract, or failing tests.
- Verdict `ACCEPT`/`REJECT` is posted as a PR comment and a backlog card comment. `REJECT` moves the card to `Changes Requested` and blocks merge; `ACCEPT` is required to merge.
- Post-merge push to `master` runs an incremental audit and opens a revert PR on `REJECT`.
- The deliberate seeded SQLi demo lives only on a feature branch, never on `master`.

## Autonomy and approvals

- Agent may edit code/tests/docs and run local Docker commands in the sandbox.
- Feature workflow gates: explicit user approval is required for the spec, the plan, and local testing before opening a PR. After local approval, the workflow opens the PR. If the Judge verdict is `ACCEPT` (no Critical/High findings), cards move to `Ready to Merge` and the workflow stops; a human lead clicks GitHub Merge. `REJECT` stops and moves cards to `Changes Requested`. After the human merge, cards move to `Done`; the publish workflow builds and pushes `muuzii/interview-assessment` to Docker Hub. Local stack updates are requested manually from the pi agent after the image is published.
- Human approval is still required to delete data or touch non-sandbox environments.
- Never commit secrets.

## Security and MCP

- `.pi/mcp.json` configures the remote GitHub MCP server with header `Authorization: !echo Bearer $(gh auth token)`.
- Project trust is required to load `.pi/` and `.agents/skills`.

<!-- BACKLOG.MD GUIDELINES START -->
<!-- backlog.md-instructions-version: 2.0.0 -->
<h2>Backlog.md</h2>
<p>This project uses Backlog.md for tasks (plans, acceptance criteria, Q&amp;A), drafts, milestones, docs and project decisions.</p>
<ul>
<li><code>backlog agent-instructions</code> — Start here for Backlog work.</li>
<li><code>backlog &lt;command&gt; --help</code> — Commands and options (record changes via CLI only).</li>
</ul>
<!-- BACKLOG.MD GUIDELINES END -->
