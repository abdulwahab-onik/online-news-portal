from fastapi import (
    Depends,
    HTTPException
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from jose import jwt, JWTError

from pwdlib import PasswordHash

from datetime import (
    datetime,
    timedelta
)

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models import User


SECRET_KEY = "kahsdfkjjahskfjhakldsj234"
ALGORITHM = "HS256"

security = HTTPBearer()

password_manager = PasswordHash.recommended()


def password_hashing(password: str):
    return password_manager.hash(password)


def password_verifying(
    plain_password: str,
    hashed_password: str
):
    return password_manager.verify(
        plain_password,
        hashed_password
    )


def create_user_token(userid: int):

    payload = {
        "sub": str(userid),
        "exp": datetime.utcnow()
        + timedelta(hours=24)
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def decode_token(token: str):

    try:
        return jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

    except JWTError:
        return None


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):

    token = credentials.credentials

    payload = decode_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    userid = int(payload["sub"])

    result = await db.execute(
        select(User)
        .where(User.userid == userid)
    )

    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    if user.status == "deactivated":
        raise HTTPException(
            status_code=403,
            detail="Account deactivated"
        )

    return user


async def is_admin(
    user: User = Depends(
        get_current_user
    )
):
    if user.role != "Admin":
        raise HTTPException(
            status_code=403,
            detail="Admin only"
        )

    return user