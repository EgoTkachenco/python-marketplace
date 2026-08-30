import uuid
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from app.listings.models import ListingStatus
from app.pagination import Page
from app.users.schemas import UserOut

class ListingBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str
    price: int
    currency: str = "UAH"
    rooms: int
    city: str
    district: str | None = None
    lat: float
    lng: float
    status: ListingStatus
    created_at: datetime
    updated_at: datetime

class ListingOut(ListingBase):
    owner: UserOut
    pass

class MyListingOut(ListingBase):
    pass

class ListingCreate(BaseModel):
    title: str
    description: str
    price: int = Field(gt=0)
    currency: str = "UAH"
    rooms: int = Field(ge=0)
    city: str
    district: str | None = None
    lat: float
    lng: float

class ListingPatch(BaseModel):
    title: str | None = None
    description: str | None = None
    price: int | None = Field(None, gt=0)
    currency: str | None = "UAH"
    rooms: int | None = Field(None, ge=0)
    city: str | None = None
    district: str | None = None
    lat: float | None = None
    lng: float | None = None

class ListingFilters(BaseModel):
    city: str | None = None
    price_min: int | None = Field(None, ge=0)
    price_max: int | None = Field(None, ge=0)
    rooms: int | None = Field(None, ge=0)

class ListingsPagination(Page[ListingOut]):
    pass