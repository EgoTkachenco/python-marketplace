from typing import Annotated
import uuid
from fastapi import APIRouter, Depends, HTTPException

from app.db import DbSession
from app.users.dependencies import CurrentUser, RequireLandlord
from app.listings import service
from app.listings.dependencies import get_listing_filters
from app.listings.schemas import ListingFilters, ListingOut, ListingPatch, MyListingOut,ListingCreate
from app.pagination import Page, PageLimit

router = APIRouter(prefix="/listings", tags=["listings"])

@router.get("", response_model=Page[ListingOut])
async def get_listings(
    db: DbSession,
    filters: Annotated[ListingFilters, Depends(get_listing_filters)],
    cursor: str | None = None,
    limit: PageLimit = 20,
):
    items, next_cursor = await service.get_listings(db, filters, cursor, limit)
    return Page(items=items, next_cursor=next_cursor)

@router.get("/me", response_model=Page[MyListingOut])
async def get_my_listings(
    db: DbSession,
    current_user: CurrentUser,
    cursor: str | None = None,
    limit: PageLimit = 20,
):
    items, next_cursor = await service.get_my_listings(db, current_user.id, cursor, limit)
    return Page(items=items, next_cursor=next_cursor)

@router.get("/{listing_id}", response_model=ListingOut)
async def get_listing(
    db: DbSession,
    listing_id: uuid.UUID,
):
    listing = await service.get_listing(db, listing_id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing

@router.post("", response_model=ListingOut)
async def create_listing(
    db: DbSession,
    owner: RequireLandlord,
    data: ListingCreate,
):
    return await service.create_listing(db, owner, data)

@router.patch("/{listing_id}", response_model=ListingOut)
async def update_listing(
    db: DbSession,
    listing_id: uuid.UUID,
    data: ListingPatch,
    owner: RequireLandlord,
):
    listing = await service.update_listing(db, listing_id, data, owner.id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing

@router.delete("/{listing_id}", status_code=204)
async def archive_listing(
    db: DbSession,
    listing_id: uuid.UUID,
    owner: RequireLandlord,
):
    listing = await service.archive_listing(db, listing_id, owner.id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")