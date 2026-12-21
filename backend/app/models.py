import uuid
from datetime import UTC, datetime
from enum import StrEnum

from pydantic import EmailStr, field_validator
from sqlalchemy import Column, String, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlmodel import Field, Relationship, SQLModel


def get_datetime_utc() -> datetime:
    return datetime.now(UTC)


# Shared properties
class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    is_active: bool = True
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on creation
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on update, all are optional
class UserUpdate(SQLModel):
    email: EmailStr | None = Field(default=None, max_length=255)
    is_active: bool | None = None
    is_superuser: bool | None = None
    full_name: str | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


# Database model, database table inferred from class name
class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    items: list[Item] = Relationship(back_populates="owner", cascade_delete=True)


# Properties to return via API, id is always required
class UserPublic(UserBase):
    id: uuid.UUID
    created_at: datetime | None = None


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


def normalize_tags(tags: list[str]) -> list[str]:
    normalized: list[str] = []
    seen: set[str] = set()
    for tag in tags:
        cleaned = tag.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            normalized.append(cleaned)
    return normalized


class ItemStatus(StrEnum):
    PENDING = "pending"
    DONE = "done"
    IN_PROGRESS = "in_progress"


# Shared properties
class ItemBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)
    tags: list[str] = Field(default_factory=list)
    status: ItemStatus = Field(default=ItemStatus.PENDING)
    assigned: str = Field(default="", max_length=255)

    @field_validator("assigned", mode="before")
    @classmethod
    def _strip_assigned(cls, assigned: object) -> object:
        if isinstance(assigned, str):
            return assigned.strip()
        return assigned


# Properties to receive on item creation
class ItemCreate(ItemBase):
    @field_validator("tags", mode="after")
    @classmethod
    def _normalize_tags(cls, tags: list[str]) -> list[str]:
        return normalize_tags(tags)


# Properties to receive on item update
class ItemUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)
    tags: list[str] | None = Field(default=None)
    status: ItemStatus | None = None
    assigned: str | None = Field(default=None, max_length=255)

    @field_validator("assigned", mode="before")
    @classmethod
    def _validate_assigned(cls, assigned: object) -> object:
        if assigned is None:
            raise ValueError("assigned cannot be null")
        if isinstance(assigned, str):
            return assigned.strip()
        return assigned

    @field_validator("tags", mode="after")
    @classmethod
    def _normalize_tags(cls, tags: list[str] | None) -> list[str]:
        if tags is None:
            raise ValueError("tags must be a list of strings")
        return normalize_tags(tags)

    @field_validator("status", mode="after")
    @classmethod
    def _validate_status(cls, status: ItemStatus | None) -> ItemStatus:
        if status is None:
            raise ValueError("status cannot be null")
        return status


# Database model, database table inferred from class name
class Item(ItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    owner: User | None = Relationship(back_populates="items")
    tags: list[str] = Field(
        default_factory=list,
        sa_column=Column(
            ARRAY(String),
            nullable=False,
            server_default=text("'{}'::varchar[]"),
        ),
    )
    status: ItemStatus = Field(
        default=ItemStatus.PENDING,
        sa_column=Column(
            String,
            nullable=False,
            server_default=text("'pending'"),
        ),
    )
    assigned: str = Field(
        default="",
        sa_column=Column(
            String(255),
            nullable=False,
            server_default=text("''"),
        ),
    )


# Properties to return via API, id is always required
class ItemPublic(ItemBase):
    id: uuid.UUID
    owner_id: uuid.UUID
    created_at: datetime | None = None


class ItemsPublic(SQLModel):
    data: list[ItemPublic]
    count: int


# Generic message
class Message(SQLModel):
    message: str


# JSON payload containing access token
class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


# Contents of JWT token
class TokenPayload(SQLModel):
    sub: str | None = None


class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)
