---
id: IA-10
title: Fix SQL injection in tag filter and re-run tests
status: Done
assignee:
  - '@worker-t1'
created_date: '2026-12-19T11:55:04Z'
updated_date: '2026-12-19T15:02:41Z'
field_updated_at:
  status: '2026-12-19T15:02:41.387Z'
  assignee: '2026-12-19T15:01:24.065Z'
  content: '2026-12-19T15:02:41.387Z'
labels:
  - backend
  - security
dependencies: []
ordinal: 10000
workflow_history:
  - at: '2026-12-19T11:55:04Z'
    status: Backlog
  - at: '2026-12-19T15:01:24Z'
    from: Backlog
    status: In Progress
  - at: '2026-12-19T15:02:41Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Fix the SQL injection in the tag filter endpoint and re-run backend and frontend tests.
<!-- SECTION:DESCRIPTION:END -->

## Comments

<!-- COMMENTS:BEGIN -->
author: @orchestrator
created: 2026-12-19T15:01:24Z

---

Fix blocking SQLi: restore parameterized tag filter and add quote-payload regression test; re-run backend tests.

---

author: @worker-t1
created: 2026-12-19T15:02:41Z

---

Fixed SQLi: tags filter back to parameterized col(Item.tags).any(literal(tag)); added quote/SQLi payload regression tests; 73 passed, 93% coverage; commit 1d6da93.

---
<!-- COMMENTS:END -->
