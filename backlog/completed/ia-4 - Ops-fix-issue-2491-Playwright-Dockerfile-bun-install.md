---
id: IA-4
title: 'Ops: fix issue #2491 Playwright Dockerfile bun install'
status: Done
assignee:
  - '@worker-t3'
created_date: '2026-12-19T11:55:03Z'
updated_date: '2026-12-19T15:20:49Z'
field_updated_at:
  status: '2026-12-19T15:20:49.451Z'
  assignee: '2026-12-19T12:01:15.566Z'
  content: '2026-12-19T15:20:49.451Z'
labels:
  - ops
dependencies: []
ordinal: 4000
workflow_history:
  - at: '2026-12-19T11:55:03Z'
    status: Backlog
  - at: '2026-12-19T12:01:15Z'
    from: Backlog
    status: In Progress
  - at: '2026-12-19T14:56:20Z'
    from: In Progress
    status: Review
  - at: '2026-12-19T15:20:49Z'
    from: Review
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Fix Playwright container build by correcting bun install in the Dockerfile per issue #2491.
<!-- SECTION:DESCRIPTION:END -->

## Comments

<!-- COMMENTS:BEGIN -->
author: @orchestrator
created: 2026-12-19T12:01:15Z

---

Dispatched to worker-t3 in isolated worktree: fix #2491 Dockerfile.playwright.

---

author: @worker-t3
created: 2026-12-19T14:56:20Z

---

t3-ops: frontend/Dockerfile.playwright now copies bun from oven/bun:1.3.12 stage (replaces failing curl install).

---

author: @orchestrator
created: 2026-12-19T15:20:49Z

---

Merged to master via PR #1 (merge commit edd3c41) after final judge ACCEPT.

---
<!-- COMMENTS:END -->
