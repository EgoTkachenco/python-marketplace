import uuid
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.db import DbSession
from app.listings import service as listings_service
from app.listings.schemas import ListingCreate, ListingFilters
from app.security import create_access_token, decode_access_token
from app.users import service as users_service
from app.users.models import User, UserRole
from app.users.schemas import UserCreate

router = APIRouter(prefix="/web", tags=["web"])
templates = Jinja2Templates(directory="app/web/templates")


async def get_current_web_user(
    db: DbSession, access_token: Annotated[str | None, Cookie()] = None
) -> User | None:
    # той самий JWT, що і в JSON API — тільки тут дістаємо його з cookie,
    # бо звичайні <form>/HTMX-запити не проставляють Authorization-заголовок самі.
    if access_token is None:
        return None
    try:
        payload = decode_access_token(access_token)
        user_id = uuid.UUID(payload["sub"])
    except Exception:
        return None
    return await users_service.get_user_by_id(db, user_id)


CurrentWebUser = Annotated[User | None, Depends(get_current_web_user)]


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, error: str | None = None):
    return templates.TemplateResponse(request, "login.html", {"error": error})


@router.post("/login")
async def login_submit(
    db: DbSession, email: Annotated[str, Form()], password: Annotated[str, Form()]
):
    user = await users_service.authenticate_user(db, email, password)
    if user is None:
        return RedirectResponse("/web/login?error=1", status_code=303)
    token = create_access_token(subject=str(user.id))
    response = RedirectResponse("/web", status_code=303)
    response.set_cookie("access_token", token, httponly=True, max_age=60 * 60 * 24)
    return response


@router.post("/register")
async def register_submit(
    db: DbSession,
    username: Annotated[str, Form()],
    email: Annotated[str, Form()],
    password: Annotated[str, Form()],
    role: Annotated[UserRole, Form()] = UserRole.tenant,
):
    if await users_service.get_user_by_email(db, email) is not None:
        return RedirectResponse("/web/login?error=exists", status_code=303)
    await users_service.register_user(
        db, UserCreate(username=username, email=email, password=password, role=role)
    )
    return RedirectResponse("/web/login", status_code=303)


@router.get("/logout")
async def logout():
    response = RedirectResponse("/web/login", status_code=303)
    response.delete_cookie("access_token")
    return response


@router.get("", response_class=HTMLResponse)
async def browse_listings(
    request: Request,
    db: DbSession,
    current_user: CurrentWebUser,
    city: str | None = None,
    price_min: int | None = None,
    price_max: int | None = None,
    rooms: int | None = None,
    cursor: str | None = None,
):
    filters = ListingFilters(city=city, price_min=price_min, price_max=price_max, rooms=rooms)
    items, next_cursor = await listings_service.get_listings(db, filters, cursor, 10)
    context = {
        "items": items,
        "next_cursor": next_cursor,
        "current_user": current_user,
        "city": city,
        "price_min": price_min,
        "price_max": price_max,
        "rooms": rooms,
    }
    # HX-Request — заголовок, який HTMX сам додає до КОЖНОГО свого запиту.
    # Є він -> це підвантаження/фільтрація на вже відкритій сторінці, віддаємо
    # лише фрагмент. Нема -> звичайний перехід за посиланням, віддаємо повну сторінку.
    if request.headers.get("hx-request"):
        return templates.TemplateResponse(request, "_listing_items.html", context)
    return templates.TemplateResponse(request, "listings.html", context)


@router.get("/listings/new", response_class=HTMLResponse)
async def new_listing_page(request: Request, current_user: CurrentWebUser):
    return templates.TemplateResponse(request, "new_listing.html", {"current_user": current_user})


@router.post("/listings/new")
async def new_listing_submit(
    db: DbSession,
    current_user: CurrentWebUser,
    title: Annotated[str, Form()],
    description: Annotated[str, Form()],
    price: Annotated[int, Form()],
    rooms: Annotated[int, Form()],
    city: Annotated[str, Form()],
    lat: Annotated[float, Form()],
    lng: Annotated[float, Form()],
    district: Annotated[str | None, Form()] = None,
):
    data = ListingCreate(
        title=title, description=description, price=price, rooms=rooms,
        city=city, district=district, lat=lat, lng=lng,
    )
    await listings_service.create_listing(db, current_user, data)
    return RedirectResponse("/web/my-listings", status_code=303)


@router.get("/my-listings", response_class=HTMLResponse)
async def my_listings_page(request: Request, db: DbSession, current_user: CurrentWebUser):
    items, _ = await listings_service.get_my_listings(db, current_user.id, None, 100)
    return templates.TemplateResponse(
        request, "my_listings.html", {"items": items, "current_user": current_user}
    )


@router.delete("/listings/{listing_id}", response_class=HTMLResponse)
async def archive_listing_web(db: DbSession, current_user: CurrentWebUser, listing_id: uuid.UUID):
    await listings_service.archive_listing(db, listing_id, current_user.id)
    # порожній рядок + звичайний 200 (НЕ 204!) — HTMX трактує 204 як "нічого не робити",
    # свап не спрацює, картка не зникне з DOM.
    return HTMLResponse("")


@router.get("/listings/{listing_id}", response_class=HTMLResponse)
async def listing_detail_page(
    request: Request, db: DbSession, current_user: CurrentWebUser, listing_id: uuid.UUID
):
    listing = await listings_service.get_listing(db, listing_id)
    if listing is None:
        raise HTTPException(404, "Listing not found")
    return templates.TemplateResponse(
        request, "listing_detail.html", {"l": listing, "current_user": current_user}
    )


@router.get("/favorites", response_class=HTMLResponse)
async def favorites_page(request: Request, current_user: CurrentWebUser):
    return templates.TemplateResponse(
        request,
        "coming_soon.html",
        {
            "current_user": current_user,
            "title": "Обране",
            "description": "Домен favorites ще не реалізований — тут буде список збережених оголошень.",
        },
    )


@router.get("/saved-searches", response_class=HTMLResponse)
async def saved_searches_page(request: Request, current_user: CurrentWebUser):
    return templates.TemplateResponse(
        request,
        "coming_soon.html",
        {
            "current_user": current_user,
            "title": "Збережені пошуки",
            "description": "Домен saved_searches ще не реалізований — тут можна буде зберігати фільтри й отримувати сповіщення про нові оголошення.",
        },
    )
