---
id: IA-13
title: Local Docker Compose sandbox deploy + chrome-devtools smoke
status: Done
assignee:
  - '@worker-deploy'
created_date: '2026-12-19T11:55:04Z'
updated_date: '2026-12-19T15:41:29Z'
field_updated_at:
  status: '2026-12-19T15:41:29.054Z'
  assignee: '2026-12-19T15:25:12.633Z'
  content: '2026-12-19T15:41:29.054Z'
labels:
  - deploy
dependencies: []
ordinal: 13000
workflow_history:
  - at: '2026-12-19T11:55:04Z'
    status: Backlog
  - at: '2026-12-19T15:25:12Z'
    from: Backlog
    status: In Progress
  - at: '2026-12-19T15:41:29Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Deploy locally with Docker Compose sandbox and run a chrome-devtools smoke test.
<!-- SECTION:DESCRIPTION:END -->

## Comments

<!-- COMMENTS:BEGIN -->
author: @orchestrator
created: 2026-12-19T15:25:12Z

---

Local Docker Compose deploy: build backend image, run migrations, start stack, verify health/UI/API login.

---

author: @orchestrator
created: 2026-12-19T15:41:29Z

---

Local Docker Compose stack healthy: backend:latest + db + mailpit + proxy + adminer on localhost (8000/80/8080/8025/8090); migrations at 8f3c2a1b9d4e; seed item with demo/fastapi tags; chrome-devtools MCP smoke verified login -> Items -> tag filter demo returns item.

---
<!-- COMMENTS:END -->
