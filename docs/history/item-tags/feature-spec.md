# Feature Spec: Item Tags and Tag Filter (V1)

Status: Implemented (PR #1, merged as edd3c41). References ADR `docs/history/item-tags/adr/0001-item-tags-and-filter.md`.

## Problem
The FastAPI full-stack template demo has items with only title/description. Interviewers need a
non-trivial vertical slice (schema + migration + API + generated client + UI + e2e) to evaluate
agents. Adding tags to items and filtering items by tag exercises that slice end to end.

## Goals
- Persist a list of string tags on each `Item` (default empty list).
- Accept tags on item create and update; return tags on every item payload.
- Filter `GET /api/v1/items/` by one exact tag.
- Keep existing auth, owner/superuser scoping, pagination, and UI patterns intact.

## Non-Goals
- Tag management endpoints, autocomplete, tag colors, multi-tag/boolean filters.
- Case-insensitive or fuzzy/substring matching.
- Per-tag length limits or max tag count beyond what is stated here.
- Backfilling existing rows with tags (empty list is fine).

## Current Code Facts (verified)
- Routes live in `backend/app/api/routes/items.py`, prefix `/items`, mounted under `settings.API_V1_STR` = `/api/v1`.
- Update endpoint is **`PUT /api/v1/items/{id}`** with `ItemUpdate` and `model_dump(exclude_unset=True)`. There is no PATCH route.
- Models in `backend/app/models.py`: `ItemBase`, `ItemCreate`, `ItemUpdate`, `Item`, `ItemPublic`, `ItemsPublic`.
- Alembic head is `fe56fa70289e` (`add_created_at_to_user_and_item`).

## API Contract
### Models (`backend/app/models.py`)
- `tags: list[str]` default `[]` on `ItemBase` (so `ItemCreate`/`ItemPublic` inherit it), optional on
  `ItemUpdate`, and persisted on `Item` (see ADR for column definition).
- Normalization on all inbound tag lists (create/update): trim each entry's whitespace, drop empty
  strings, deduplicate preserving first-seen order. Matching is case-sensitive.
  Example: `[" work ", "Work", "", "work", "Work"]` → `["work", "Work"]`.
- `POST /api/v1/items/`: request body `{title, description?, tags?}`; omitted `tags` → `[]`.
  Response `ItemPublic` includes `tags`, e.g. `{"id","title","description","tags":["work"],"owner_id","created_at"}`.
- `PUT /api/v1/items/{id}`: `ItemUpdate` gains optional `tags`; omitted `tags` leaves stored tags unchanged
  (existing `exclude_unset` behaviour); provided `tags` replaces the list after normalization; `[]` clears.
- `GET /api/v1/items/{id}`, `POST`, `PUT`, `DELETE`: response shapes and permission checks unchanged
  (404 "Item not found", 403 "Not enough permissions").
### List filter (`GET /api/v1/items/`)
- New optional query param `tag: str | None = None`.
- Missing, empty, or whitespace-only `tag` ⇒ no filter. Otherwise trim and apply exact (case-sensitive) match:
  items whose `tags` array contains that value.
- Owner scoping is preserved: normal users match only their own items; superusers match all items.
- Filter applies to **both** the `count` query and the `data` query; `skip`/`limit` apply after filtering, and
  `count` is the total matching the filter within the caller's scope.
- Response remains `ItemsPublic`: `{"data": [ItemPublic], "count": int}`.

## Frontend Contract
- `frontend/src/routes/_layout/items.tsx`: add a tag filter input (e.g. "Filter by tag") that passes
  `tag` to `ItemsService.readItems({ query: { skip: 0, limit: 100, tag } })`; empty input sends no `tag`;
  query key includes the tag so results refresh. Empty-state copy: distinguish "no items" from "no items
  match tag" (minimal: show existing empty state or a simple no-match message).
- `AddItem.tsx` and `EditItem.tsx`: add a "Tags" text input accepting comma-separated tags; split on `,`,
  trim, drop empties before submit. Edit prefills `item.tags.join(", ")`.
- `columns.tsx`: add a "Tags" column rendering tags as badges (or comma-separated text) with an empty fallback.
- `frontend/src/client/*` is generated. Do **not** hand-edit it. The orchestrator regenerates it from the
  backend OpenAPI schema (`bun run generate-client` in `frontend/` after fetching `/openapi.json`) during integration.

## Test Plan
Backend (`backend/tests/api/routes/test_items.py`, pytest via `bash backend/scripts/test.sh`):
- Create item with tags → returned and persisted; create without tags → `tags == []`.
- Update item with tags replaces list; update without tags preserves; `tags: []` clears.
- Normalization: whitespace trim, empty removal, dedupe preserving order, case preserved.
- List filter: matching tag returns only matching items; non-matching tag returns empty data and count 0;
  case-mismatch does not match; empty/whitespace/absent `tag` returns unfiltered list.
- Pagination + count: filter with `skip`/`limit` paginates the filtered set; `count` equals filtered total.
- Owner scoping: normal user filtering only sees own tagged items; other user's same-tag item excluded.
- Superuser: sees all users' items, filtered by tag, count matches.
- Migration: `alembic upgrade head` adds non-null `tags` defaulting to `{}` on existing rows; `alembic downgrade -1` drops it.

E2E (`frontend/tests/items.spec.ts`, Playwright): create item with comma-separated tags → tags visible in
row; edit tags → updated; type tag in filter → only matching rows shown; clear filter → all rows shown.

## Parallel Worktree Ownership
- T1 (backend worker): `backend/**` only (models, items route, migration, backend tests).
- T2 (frontend worker): `frontend/src/**` and `frontend/tests/**`, excluding `frontend/src/client/**` generated files.
- T3 (ops worker): `frontend/Dockerfile.playwright`, `.github/workflows/judge.yml`, `docs/judge-policy.md`.
- Orchestrator integration: regenerate OpenAPI client, resolve conflicts, run backend + frontend tests.
- Docs (`docs/feature-spec.md`, `docs/history/item-tags/adr/0001-item-tags-and-filter.md`) owned by spec task; no `backlog/` edits.

## Success Criteria
- Above API contract holds for create/update/get/list; existing item tests still pass unchanged.
- Migration upgrades and downgrades cleanly on Postgres.
- UI supports entering, displaying, and filtering by tags; Playwright tags flow passes.
- Generated client compiles with tags and `tag` query param; frontend build passes.
