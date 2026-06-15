from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from datetime import datetime

from database import get_db

from models import (
    User,
    Blog
)

from schemas import (
    WriteBlog,
    UpdateBlog
)

from dependencies import (
    get_current_user
)

router = APIRouter(
    prefix="/user",
    tags=["User"]
)


@router.post("/blogs")
async def create_blog(
    blog: WriteBlog,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(
        get_current_user
    )
):

    new_blog = Blog(
        author=user.userid,
        blog_title=blog.blog_title,
        blog=blog.blog,
        created_at=datetime.utcnow()
    )

    db.add(new_blog)

    await db.commit()

    return {"message": "Blog created"}


@router.put("/blogs/{blogid}")
async def update_blog(
    blogid: int,
    data: UpdateBlog,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(
        get_current_user
    )
):

    result = await db.execute(
        select(Blog)
        .where(Blog.blogid == blogid)
    )

    blog = result.scalar_one_or_none()

    if not blog:
        raise HTTPException(
            status_code=404,
            detail="Blog not found"
        )

    if blog.author != user.userid:
        raise HTTPException(
            status_code=403,
            detail="Not your blog"
        )

    blog.blog_title = data.blog_title
    blog.blog = data.blog
    blog.updated_at = datetime.utcnow()
    blog.status = "Updated"

    await db.commit()

    return {"message": "Updated"}                                                                                             
@router.delete("/blogs/{blogid}")
async def delete_blog(
    blogid: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(
        get_current_user
    )
):

    result = await db.execute(
        select(Blog)
        .where(Blog.blogid == blogid)
    )

    blog = result.scalar_one_or_none()

    if not blog:
        raise HTTPException(
            status_code=404,
            detail="Blog not found"
        )

    if blog.author != user.userid:
        raise HTTPException(
            status_code=403,
            detail="Not your blog"
        )

    await db.delete(blog)
    await db.commit()

    return {"message": "Deleted"}


@router.get("/blogs")
async def all_blogs(
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(Blog, User)
        .join(
            User,
            Blog.author == User.userid
        )
        .where(
            User.status == "activated"
        )
    )

    rows = result.all()

    return [
        {
            "blogid": blog.blogid,
            "title": blog.blog_title,
            "author": user.username
        }
        for blog, user in rows
    ]