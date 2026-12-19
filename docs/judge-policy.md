# Judge Gate Policy

This repository runs a read-only judge on every pull request to `master` and a post-merge
incremental audit on every push to `master`. The workflow is `.github/workflows/judge.yml`.
It implements the Cloudflare `security-audit` diff-review mode
(`.agents/skills/security-audit/DIFF-REVIEW.md`) plus an edge-case review pass.

## Flow

```text
PR opened/synchronized/reopened (branches: master)
  checkout (fetch-depth: 0, persist-credentials: false)
  pin skill scripts from the base branch (never from the PR head)
  build-packet (security packet + edge-case packet)
  read-only model judge (stdin packet -> stdout reply)
  gate --fail-on high for both passes
  verdict ACCEPT / REJECT -> PR comment + required check

push to master (post-merge incremental audit)
  same pipeline, base = github.event.before
  ACCEPT -> done
  REJECT (blocking finding) -> open revert PR against master
```

The judge is read-only: the reviewer steps have no shell, write, or network tools and receive
only `MODEL_API_KEY`. Review scripts and instructions are extracted from the base branch/base
commit, not from the head under review. The PR comment is posted from a separate job with
`pull-requests: write`; the post-merge revert PR is opened from a separate job with
`contents: write` and `pull-requests: write`. The workflow uses `pull_request` (never
`pull_request_target`) and triggers on same-repository branches only, because `pull_request`
withholds secrets from fork pipelines. Fork PRs are reviewed manually by a maintainer.

## Gate Policy

- **Blocking threshold: `--fail-on high`.** Only **Critical** and **High** findings block
  (with the gate's default minimum confidence `medium` and scope `any`).
- **Medium, Low, and advisory findings do not block.** They are still reported in the PR comment
  and reports; low-confidence and informational observations are advisory.
- **Gate exit codes (fail closed):**
  - `0`: pass (no blocking finding).
  - `1`: at least one blocking finding, so **REJECT**.
  - `2`: reviewer output missing or malformed, or a file error. The review did not complete;
    it never counts as "no findings": **REJECT** (job fails).
  - `4`: no blocking finding, but the packet did not hold every changed line (diff budget
    exceeded, 160000 bytes). The review is incomplete: **REJECT** (job fails). Split large changes.
  - `3`: only occurs when the optional second check is enabled; this repo keeps the second
    check off with `--fail-on high` (the skill recommends the second check only with
    `--fail-on medium`).
- **Overall verdict:** `ACCEPT` only when both the security diff-review gate and the edge-case
  review gate exit `0`. Any other result is `REJECT`.
- **Merge requirement:** `ACCEPT` is required to merge; the `Judge review` check must be green
  together with the rest of CI, and human approval is still required per `AGENTS.md`.

### Multi-angle Review Scope

1. **Security diff review**: Cloudflare `security-audit` diff-review packet with reviewer
   instructions, threat model (when present), and the change; findings follow the review schema
   and are gated with `gate.cjs --fail-on high`.
2. **Edge-case review**: same packet builder and gate, with a correctness-focused instruction
   set covering:
   - correctness (logic, defaults, edge inputs, error handling)
   - API contract compatibility (schemas, status codes, query params, pagination, clients)
   - DB/migration compatibility (Alembic upgrade/downgrade, backfills, NOT NULL/defaults, Postgres)
   - authorization / IDOR (owner scoping, superuser paths, 403 vs 404, user isolation)
   - tests (missing/broken tests, failing tests)
   - concurrency (races, lost updates, duplicate writes)
   - performance (N+1 queries, full scans, unbounded loops)

   Correctness review blocks only security, data loss, a broken API contract, or failing tests
   (these may be rated High). Other edge-case observations (performance, style, non-blocking
   concurrency, etc.) are capped at Medium/Low and are advisory only.

## Verdict, PR Comment, and Board Transitions

- Each run posts one PR comment (or updates the run artifact when there is nothing to review)
  with the header `## Judge verdict: ACCEPT` or `## Judge verdict: REJECT`, both gate reports,
  and gate exit codes. Artifacts include the comment, JSON result, and SARIF reports.
- **ACCEPT:** the card moves **Judge Running -> Done** (after the required human merge approval
  and merge; `Done` is only for an accepted, merged task).
- **REJECT:** the card moves **Judge Running -> Changes Requested**. The rejected task **stays on
  the board in `Changes Requested`** until it is fixed; do not delete or archive it. Fix the
  findings in a new commit on the branch, which re-runs the judge; expected re-review is
  `ACCEPT`.
- When a PR enters review, the orchestrator moves the linked card to **Judge Running** before
  the verdict is recorded. The judge workflow reports the verdict through the PR comment and
  required check; the orchestrator owns `backlog/` and records the card transitions with the
  Backlog.md CLI (`backlog`). CI never edits `backlog/` directly.
- Board columns: `Backlog`, `In Progress`, `Review`, `Judge Running`,
  `Changes Requested`, `Done`.

## Post-Merge Check and Revert PR

- Every push to `master` runs the same judge incrementally: base is `github.event.before`,
  head is the pushed commit (fallback `HEAD~1` when the previous commit cannot be resolved).
- On `ACCEPT`, the post-merge check finishes cleanly.
- On `REJECT` with a blocking finding (gate exit `1` in either pass), the workflow opens a
  **revert PR** against `master` from a branch named
  `revert/judge-<short-sha>-<run-id>-<attempt>`. It reverts the pushed merge commit or push
  range and links the judge run. The workflow never force-pushes or rewrites `master`.
- If the post-merge review cannot complete (gate exit `2` or `4`, e.g. missing review
  configuration or oversized diff), the workflow fails loudly and does not auto-open a revert
  PR because no blocking finding was established; fix the review setup or split/re-audit the
  push manually.
- The revert PR itself goes through the normal Judge review on `pull_request`.

## Seeded SQL Injection Demo

The deliberate seeded SQL injection used for the judge demo (IA-9/IA-10) lives **only on a
feature branch, never on `master`**. The feature-branch PR is expected to receive
`REJECT` from the judge; the fix is committed on the same branch and re-reviewed to
`ACCEPT` before merge. If an injection ever reached `master`, the post-merge audit would
reject it and open a revert PR. Never merge a known-vulnerable demo commit to `master`.

## Local `pi` Judge Demo vs CI Model Secret

- **Local demo:** run the same flow by hand from the repo root: build the packet with
  `node .agents/skills/security-audit/diff-review/build-packet.cjs --base origin/master --head HEAD --out ... --meta ...`,
  give the packet to a local read-only `pi` judge session (local provider login, file read/grep
  tools only, no shell/write/network), save its final JSON reply, then run
  `gate.cjs --fail-on high`. No repository secret is involved; local credentials stay local.
- **CI:** the model-backed reviewer is parameterized by:
  - repository secret **`MODEL_API_KEY`**, the only credential exposed to the reviewer steps;
  - repository variable **`JUDGE_AGENT_CMD`**, a headless read-only agent command that reads
    the packet prompt on stdin, prints the final reply on stdout, runs in the checkout, and
    exits non-zero on failure. It must expose only file read/search tools (no shell, write,
    network, or extra skills).
  Both are configured under **Settings -> Secrets and variables -> Actions** on GitHub. Never
  commit the key or command credentials.
- Missing `JUDGE_AGENT_CMD` or `MODEL_API_KEY` produces empty reviewer output; the gate exits
  `2` (review not completed) and the run fails closed as `REJECT`. Fork PRs do not receive
  repository secrets, so the workflow skips them and a maintainer reviews manually.
- Required check for branch protection: **Judge review** (`review` job). `ACCEPT` is required
  to merge `master`.


## Enabling / disabling the CI judge

The Judge workflow jobs are gated by the repository variable JUDGE_ENABLED == 'true'.
When it is unset (as in this sandbox demo repository, which has no model secret configured),
GitHub Actions skips the judge jobs and the demo gate is executed locally with pi using the
same build-packet.cjs -> read-only judge -> gate.cjs --fail-on high pipeline. Before enabling
CI enforcement, set JUDGE_ENABLED=true, JUDGE_AGENT_CMD, and MODEL_API_KEY together; make
Judge review a required check for master.
