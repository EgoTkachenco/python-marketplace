import base64
import uuid
from datetime import datetime
from typing import Annotated, Generic, TypeVar
from fastapi import Query
from pydantic import BaseModel

from sqlalchemy import Select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")

class Page(BaseModel, Generic[T]):
    items: list[T]
    next_cursor: str | None

PageLimit = Annotated[int, Query(ge=1, le=100)]

def encode_cursor(created_at: datetime, id: uuid.UUID) -> str:
    return base64.urlsafe_b64encode(f"{created_at.isoformat()}|{id}".encode()).decode()

def decode_cursor(cursor: str) -> tuple[datetime, uuid.UUID]:
    raw = base64.urlsafe_b64decode(cursor.encode()).decode()
    created_at_str, id_str = raw.split("|")
    return datetime.fromisoformat(created_at_str), uuid.UUID(id_str)

async def paginate(
    db: AsyncSession,
    stmt: Select,
    created_at_col,
    id_col,
    cursor: str | None,
    limit: int,
) -> tuple[list, str | None]:
    stmt = stmt.order_by(created_at_col.desc(), id_col.desc())

    if cursor:
        cursor_created_at, cursor_id = decode_cursor(cursor)
        stmt = stmt.where(tuple_(created_at_col, id_col) < (cursor_created_at, cursor_id))

    stmt = stmt.limit(limit + 1)
    result = await db.execute(stmt)
    items = list(result.scalars().all())

    next_cursor = None
    if len(items) > limit:
        items = items[:limit]
        last = items[-1]
        next_cursor = encode_cursor(
            getattr(last, created_at_col.key), getattr(last, id_col.key)
        )

    return items, next_cursor