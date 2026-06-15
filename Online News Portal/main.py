from fastapi import FastAPI

from database import db_init

from routes.auth import router as auth_router
from routes.user import router as user_router
from routes.admin import router as admin_router

app = FastAPI(
    title="Blog API"
)


@app.on_event("startup")
async def startup():
    await db_init()


app.include_router(auth_router)
app.include_router(user_router)
app.include_router(admin_router)