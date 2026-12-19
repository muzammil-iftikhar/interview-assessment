---
id: IA-5
title: 'CI: judge workflow and judge policy docs'
status: Review
assignee:
  - '@worker-t3'
created_date: '2026-12-19T11:55:03Z'
updated_date: '2026-12-19T14:56:20Z'
field_updated_at:
  status: '2026-12-19T14:56:20.649Z'
  assignee: '2026-12-19T12:01:15.628Z'
  content: '2026-12-19T14:56:20.649Z'
labels:
  - ci
  - judge
dependencies: []
ordinal: 5000
workflow_history:
  - at: '2026-12-19T11:55:03Z'
    status: Backlog
  - at: '2026-12-19T12:01:15Z'
    from: Backlog
    status: In Progress
  - at: '2026-12-19T14:56:20Z'
    from: In Progress
    status: Review
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Add the judge CI workflow and document the judge review policy.
<!-- SECTION:DESCRIPTION:END -->

## Comments

<!-- COMMENTS:BEGIN -->
author: @orchestrator
created: 2026-12-19T12:01:15Z

---

Dispatched to worker-t3 in isolated worktree: judge workflow + policy docs.

---

author: @worker-t3
created: 2026-12-19T14:56:20Z

---

t3-ops: judge.yml (PR+push master, security+edge gates --fail-on high, fail-closed, revert PR on post-merge REJECT) + docs/judge-policy.md; YAML verified, CLI flags checked against skill scripts.

---
<!-- COMMENTS:END -->
