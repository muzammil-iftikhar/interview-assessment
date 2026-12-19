---
id: IA-10
title: Fix SQL injection in tag filter and re-run tests
status: In Progress
assignee:
  - '@worker-t1'
created_date: '2026-12-19T11:55:04Z'
updated_date: '2026-12-19T15:01:24Z'
field_updated_at:
  status: '2026-12-19T15:01:24.065Z'
  assignee: '2026-12-19T15:01:24.065Z'
  content: '2026-12-19T15:01:24.065Z'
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
<!-- COMMENTS:END -->
