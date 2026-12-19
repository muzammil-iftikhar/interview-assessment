# Q&A Defense — Part 1

Crisp answers for the likely 10-minute Q&A. Cite repo evidence; flag honest gaps instead of bluffing.

## Strategy & architecture

**Q: Why this repo and architecture for the assessment?**
A: It is the official `fastapi/full-stack-fastapi-template` fork, so the stack is realistic and already solves auth, migrations, generated client, tests, and Compose. That lets the demo focus on the vertical slice (tags + filter) and the agentic workflow instead of boilerplate. FastAPI + React served by one container + Postgres 18 is simple to reason about yet exercises schema, migration, API contract, UI, e2e, and CI/judge gates.

**Q: Why tags stored as `ARRAY(VARCHAR)` and not JSONB or a join table?**
A: ADR-0001: single-column migration, no new dependency, typed `list[str]` end-to-end, exact-match via `ARRAY.contains([tag])`. JSONB needs casting/operators; join table adds model/joins/migration for a demo whose only query is one exact tag. Trade-off: no GIN index yet → sequential scan; ADR documents adding `ix_item_tags_gin` later.

**Q: Why a fork + feature branch + PR instead of working on master?**
A: PR #1 is the reviewable unit the judge gate runs on, and it keeps the seeded SQLi demo off `master`. Master only gets the fixed, accepted merge `edd3c41`.

**Q: Why three parallel worktrees instead of one agent doing everything?**
A: The spec defines disjoint ownership: T1 `backend/**`, T2 `frontend/src+ tests` (excluding generated client), T3 Dockerfile/judge workflow/policy. Worktrees prevent cross-edit collisions; the orchestrator owns integration, client regeneration, tests, and `backlog/`. One card per task and board columns make progress auditable.

## Agent workflow & context

**Q: Why agent-skills instead of plain prompts or a custom framework?**
A: Skills are versioned, project-local, composable instructions with scripts/checklists (`.agents/skills/`), so the workflow is reproducible and reviewable in git. Plain prompts drift and are hard to audit; a custom framework adds dependency/ops overhead for no gain. Cloudflare `security-audit` supplies the diff-review packet/gate scripts, and symlinked `fastapi`/`sqlmodel` package skills give framework-current guidance.

**Q: How is context provided to the agent?**
A: Layered: project `AGENTS.md` (scope, commands, approvals, security), spec + ADR (contract and chosen schema), Backlog cards with descriptions/comments/acceptance criteria and status history, project-local skills and slash commands, MCP servers (Context7 for library docs, GitHub 47 tools, chrome-devtools for browser checks), and repo facts read directly from code/git.

**Q: How are agent changes reviewed and validated?**
A: Automated gates: Backend pytest (73 passed, 93% coverage), ruff/mypy, frontend build + lint, Playwright e2e (4 shards in CI), Docker Compose tests, pre-commit, zizmor (workflow security, actions pinned to SHAs), and the read-only judge (security diff-review + edge-case review, `gate.cjs --fail-on high`). Then human approval is required to merge to `master`.

**Q: What is automated vs where must a human approve?**
A: Agents may edit code/tests/docs and run local Docker in the sandbox; orchestrator records board transitions via Backlog CLI; CI posts verdicts. Humans must approve merging to `master` after an ACCEPT verdict, deleting data, or touching non-sandbox environments. Judge itself is read-only (no shell/write/network).

**Q: How was the SQL injection seeded and controlled?**
A: Deliberately on the feature branch only — commit `512097b` put a raw f-string in `items.py:31`; it is never on `master`. The judge caught it: 512097b got REJECT (security exit 1 CRITICAL, edge exit 1 HIGH, comment 7869267877) and card IA-9 moved to Changes Requested. Fix `1d6da93` parameterized it and added quote/SQLi regression tests; final ACCEPT at `ffb7db1`, merge `edd3c41`. If an injection ever reached `master`, the post-merge audit would open a revert PR, never force-push.

## Security & delivery controls

**Q: What is the security model?**
A: JWT auth, password hashing, owner/superuser scoping with 403 vs 404, parameterized SQL only, secrets never committed. Judge pipeline: `pull_request` not `pull_request_target`, same-repo branches only (fork PRs skipped/manual), base-branch skill scripts pinned (never trust head), reviewers read-only with only `MODEL_API_KEY`, separate jobs for PR comment (`pull-requests: write`) and revert PR (`contents: write`, `pull-requests: write`), workflow actions pinned to SHAs (zizmor).

**Q: What delivery controls prevent bad merges and regressions?**
A: Required checks: Judge review ACCEPT plus backend, Playwright 4-shard, Compose, zizmor, pre-commit. Gate exits 2/4 fail closed as REJECT. Migration tested upgrade/downgrade on Postgres. PR comment records both gate reports and exit codes. Board stays honest: REJECT card remains in Changes Requested; Done only after accepted+merged.

**Q: How does failure handling work?**
A: Gate exit 1 = blocking finding → REJECT, card Changes Requested, fix on same branch re-runs judge. Exit 2 (missing/malformed reviewer) or 4 (diff >160000 bytes incomplete) → fail closed REJECT. Post-merge push to master: exit 1 → revert PR branch `revert/judge-<sha>-<run>-<attempt>`, no force push; exit 2/4 → fail loudly, no auto-revert. Fork PRs → manual maintainer review. Missing `JUDGE_ENABLED` → CI judge jobs skipped; local pi gate documented.

## Honest gaps & limitations

**Q: What is not production-ready here?**
A: Local Docker Compose sandbox only — no cloud deployment executed; full stack wasn't left running for the talk (only db + mailpit were up; app URL is documented from compose). Redis caching, queues/workers, read replicas, HA/DR, and hyperscaler/heterogeneous infra are design narrative only, not implemented in code. Judge CI requires `JUDGE_ENABLED=true` + `JUDGE_AGENT_CMD` + `MODEL_API_KEY`; in this sandbox it ran locally with same build-packet → judge → gate pipeline. Advisories (Medium/Low, e.g. nullable tags schema mismatch) are reported but non-blocking by policy. No GIN index yet; exact case-sensitive single-tag only; no tag management. Cards IA-12 (post-merge revert dry run) and IA-13 (local deploy + chrome smoke) are still Backlog.

**Q: Are you hiding weaknesses in the demo?**
A: The intentionally vulnerable commit `512097b` remains in feature-branch history as the demo fixture, but `master` contains the fix. The advisory Medium (nullable tags schema mismatch) was deliberately non-blocking; if policy tightened to `--fail-on medium`, it would need addressing. The judge scripts are from the base branch, limiting but not eliminating prompt-injection/supply-chain risk; human merge approval remains the backstop.

## Alternative approaches / defense

**Q: Why not just run a linter/scanner (Semgrep/CodeQL) instead of an LLM judge?**
A: Static tools are complementary and still useful; the judge adds contextual diff review and edge-case reasoning (authz/IDOR, migration compatibility, contract, concurrency) plus a fail-closed gate. It does not replace deterministic tests/CI or human review.

**Q: Why not use a single long-running agent session?**
A: Parallel worktrees + one card per task give clean ownership, smaller diffs, and an auditable board. A single session serializes work and makes it harder to see which task changed what.

**Q: Why not let the judge auto-merge on ACCEPT?**
A: Policy requires human approval for merge to master; judge is read-only and fail-closed. Keeping merge human preserves accountability for production changes; post-merge audit + revert PR covers mistakes that slip through.

**Q: Why not JSONB / relational tags at scale?**
A: Revisit when multi-tag/boolean filters or tag analytics are needed: a join table or GIN index is the migration path; ADR documents this trigger. Current scope is exact single-tag filtering.
