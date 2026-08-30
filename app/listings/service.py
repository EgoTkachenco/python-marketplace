import uuid
from app.listings.models import Listing, ListingStatus
from app.listings.schemas import ListingCreate, ListingFilters, ListingOut, MyListingOut, ListingPatch
from app.users.models import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import select
from sqlalchemy.orm import selectinload
from app.pagination import PageLimit, paginate

async def get_listings(
    db: AsyncSession, filters: ListingFilters, cursor: str | None, limit: PageLimit
) -> tuple[list[ListingOut], str | None]:
    stmt = select(Listing).options(selectinload(Listing.owner))
    stmt = apply_listing_filters(stmt, filters)
    return await paginate(db, stmt, Listing.created_at, Listing.id, cursor, limit)

async def get_my_listings(
    db: AsyncSession, owner_id: uuid.UUID, cursor: str | None, limit: PageLimit
) -> tuple[list[MyListingOut], str | None]:
    stmt = select(Listing).where(Listing.owner_id == owner_id)
    return await paginate(db, stmt, Listing.created_at, Listing.id, cursor, limit)

def apply_listing_filters(query, filters: ListingFilters):
    query = query.where(Listing.status == ListingStatus.published)
    if filters.city:
        query = query.where(Listing.city == filters.city)
    if filters.price_min is not None:
        query = query.where(Listing.price >= filters.price_min)
    if filters.price_max is not None:
        query = query.where(Listing.price <= filters.price_max)
    if filters.rooms is not None:
        query = query.where(Listing.rooms == filters.rooms)
    return query

async def get_listing(db: AsyncSession, listing_id: uuid.UUID) -> Listing | None:
    stmt = select(Listing).options(selectinload(Listing.owner)).where(Listing.id == listing_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def create_listing(db: AsyncSession, owner: User, data: ListingCreate) -> Listing:
    listing = Listing(owner=owner, status=ListingStatus.pending, **data.model_dump())
    db.add(listing)
    await db.commit()
    await db.refresh(listing, attribute_names=["created_at", "updated_at"])
    return listing


async def update_listing(
    db: AsyncSession, listing_id: uuid.UUID, data: ListingPatch, owner_id: uuid.UUID
) -> Listing | None:
    stmt = select(Listing).options(selectinload(Listing.owner)).where(Listing.id == listing_id)
    result = await db.execute(stmt)
    listing = result.scalar_one_or_none()
    if listing is None or listing.owner_id != owner_id:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(listing, field, value)
    await db.commit()
    await db.refresh(listing, attribute_names=["updated_at"])
    return listing


async def archive_listing(db: AsyncSession, listing_id: uuid.UUID, owner_id: uuid.UUID) -> Listing | None:
    stmt = select(Listing).where(Listing.id == listing_id)
    result = await db.execute(stmt)
    listing = result.scalar_one_or_none()
    if listing is None or listing.owner_id != owner_id:
        return None
    listing.status = ListingStatus.archived
    await db.commit()
    return listing