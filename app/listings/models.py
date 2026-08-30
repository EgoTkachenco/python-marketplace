import enum
import uuid
from datetime import datetime

from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db import Base
from app.users.models import User

class ListingStatus(str, enum.Enum):
    draft = "draft"
    pending = "pending"
    published = "published"
    archived = "archived"
    rejected = "rejected"

class Listing(Base):
    __tablename__ = "listings"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    owner: Mapped["User"] = relationship()

    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)

    price: Mapped[int]
    currency: Mapped[str] = mapped_column(String(3), default="UAH")

    rooms: Mapped[int]

    city: Mapped[str] = mapped_column(String(255), index=True)
    district: Mapped[str | None] = mapped_column(String(255), default=None)

    lat: Mapped[float]
    lng: Mapped[float]

    status: Mapped[ListingStatus] = mapped_column(default=ListingStatus.draft, index=True)

    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )