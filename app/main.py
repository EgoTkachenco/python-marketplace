from fastapi import FastAPI
from app.users.router import router as users_router

app = FastAPI()

app.include_router(users_router)

@app.get("/health")
async def health():
    return { "status": "ok" }