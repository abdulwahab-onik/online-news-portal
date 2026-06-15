from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db

from models import User

from schemas import UpdateUser

from dependencies import is_admin

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


@router.patch("/user-status")
async def change_status(
    data: UpdateUser,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(
        is_admin
    )
):

    result = await db.execute(
        select(User)
        .where(
            User.userid == data.userid
        )
    )

    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    user.status = data.status

    await db.commit()

    return {
        "message":
        f"User {data.status}"
    }


@router.get("/users")
async def all_users(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(
        is_admin
    )
):

    result = await db.execute(
        select(User)
    )

    users = result.scalars().all()

    return users