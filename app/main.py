from fastapi import FastAPI
from app.users.router import router as users_router
from app.listings.router import router as listings_router
from app.web.router import router as web_router

app = FastAPI()

app.include_router(users_router)
app.include_router(listings_router)
app.include_router(web_router)

@app.get("/health")
async def health():
    return { "status": "ok" }