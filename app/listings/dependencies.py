from fastapi import Query

from app.listings.schemas import ListingFilters


def get_listing_filters(
    city: str | None = None,
    price_min: int | None = Query(None, ge=0),
    price_max: int | None = Query(None, ge=0),
    rooms: int | None = Query(None, ge=0),
) -> ListingFilters:
    return ListingFilters(city=city, price_min=price_min, price_max=price_max, rooms=rooms)
