from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker
)

from models import Base

DATABASE_URL = "sqlite+aiosqlite:///./blogs.db"

engine = create_async_engine(
    DATABASE_URL,
    echo=False
)

SessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    class_=AsyncSession
)


async def get_db():
    async with SessionLocal() as session:
        yield session


async def db_init():
    async with engine.begin() as conn:
        await conn.run_sync(
            Base.metadata.create_all
        )