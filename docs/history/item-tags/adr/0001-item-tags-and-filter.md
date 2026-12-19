# ADR-0001: Store Item Tags as a PostgreSQL ARRAY(String) Column

## Status
Accepted (implemented in PR #1, merged as edd3c41)

## Date
2026-12-19

## Context
Items need a small list of string tags with exact-match filtering
(`GET /api/v1/items/?tag=...`). The backend uses FastAPI + SQLModel (SQLAlchemy) on PostgreSQL,
with Alembic migrations. Existing rows must remain valid after the schema change, which
should keep the template's typed model style and avoid new dependencies.

## Decision
Store tags on the `item` table as a PostgreSQL `ARRAY(VARCHAR)` via SQLAlchemy's
`sqlalchemy.dialects.postgresql.ARRAY` (already reachable through the installed SQLAlchemy that
SQLModel depends on; `sqlalchemy` is already imported in Alembic migrations).

SQLModel sketch:
```python
from sqlalchemy import Column, String, text
from sqlalchemy.dialects.postgresql import ARRAY

tags: list[str] = Field(
    default_factory=list,
    sa_column=Column(
        ARRAY(String),
        nullable=False,
        server_default=text("'{}'::varchar[]"),
    ),
)
```
(`ItemBase`/`ItemPublic` carry `tags: list[str] = []` for the API schema; `Item` overrides with the
`sa_column` definition above.)

Filtering in `read_items`: when a non-empty `tag` is given, add `.where(col(Item.tags).any(tag))` to
both the count statement and the data statement so scoping, `skip`/`limit`, and `count` stay consistent.

Migration: new Alembic revision with `down_revision = 'fe56fa70289e'` (current head):
```python
def upgrade():
    op.add_column(
        "item",
        sa.Column(
            "tags",
            postgresql.ARRAY(sa.String()),
            nullable=False,
            server_default=sa.text("'{}'::varchar[]"),
        ),
    )

def downgrade():
    op.drop_column("item", "tags")
```
The server default backfills existing rows with `{}` (and can remain for safety; application writes
always send an explicit list).

## Alternatives Considered
- **JSON / JSONB**: workable with `jsonb_exists` or `op('?')` for membership, but the column type is
  untyped for Pydantic (`list[str]` needs casting), and migration/read paths are no simpler. ARRAY is
  natively `list[str]`, supports `col(Item.tags).any(tag)`, and maps directly to `text[]`.
- **Join table (`item_tag`)**: normalized and index-friendly, but adds a second model, relationship,
  CRUD joins, and extra migration for a demo whose only query is single exact tag. Rejected for scope;
  can be introduced later if tag queries become relational.
- **Comma-separated TEXT**: brittle around escaping and whitespace; rejected.

## Consequences
- Simple typed reads/writes, single-column migration, no new dependencies.
- Exact-match filter uses `ANY(tags)`; without an index it is a sequential scan. For scale, add a GIN
  index in a future migration: `op.create_index('ix_item_tags_gin', 'item', ['tags'], postgresql_using='gin')`.
  Not added now to keep migration minimal (demo scale, small rows).
- Tags are stored in insertion order after normalization (trim, drop empties, dedupe preserving order,
  case-sensitive); no uniqueness at DB level, normalization enforced in Pydantic validators on
  `ItemCreate` and `ItemUpdate`.
- Postgres-specific column type; tests run against Postgres as the repo already requires.
