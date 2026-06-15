from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db

from models import User

from schemas import (
    UserRegistration,
    UserLogin
)

from dependencies import (
    password_hashing,
    password_verifying,
    create_user_token
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register")
async def register(
    user: UserRegistration,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(User)
        .where(User.email == user.email)
    )

    existing = result.scalar_one_or_none()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password=password_hashing(
            user.password
        )
    )

    db.add(new_user)

    await db.commit()

    return {
        "message":
        "Registration successful. Wait for activation."
    }


@router.post("/login")
async def login(
    user: UserLogin,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(User)
        .where(User.email == user.email)
    )

    db_user = result.scalar_one_or_none()

    if not db_user:
        raise HTTPException(
            status_code=400,
            detail="Invalid credentials"
        )

    if not password_verifying(
        user.password,
        db_user.password
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid credentials"
        )

    if db_user.status != "activated":
        raise HTTPException(
            status_code=403,
            detail="Account not activated"
        )

    token = create_user_token(
        db_user.userid
    )

    return {
        "access_token": token,
        "token_type": "Bearer"
    }