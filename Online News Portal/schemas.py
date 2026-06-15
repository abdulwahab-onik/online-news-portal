from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    model_validator
)

from typing import Annotated, Literal
from datetime import datetime


class BaseConfiguration(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )


class UserRegistration(BaseConfiguration):
    username: Annotated[
        str,
        Field(min_length=5, max_length=20)
    ]

    email: EmailStr

    password: Annotated[
        str,
        Field(min_length=6)
    ]

    @model_validator(mode="after")
    def validate_password(self):
        symbols = ["!", "@", "#", "$"]

        if not any(
            ch in symbols
            for ch in self.password
        ):
            raise ValueError(
                "Password must contain ! @ # or $"
            )

        return self


class UserLogin(BaseConfiguration):
    email: EmailStr
    password: str


class UserResponse(BaseConfiguration):
    userid: int
    username: str
    email: EmailStr
    role: str
    status: str


class WriteBlog(BaseConfiguration):
    blog_title: Annotated[
        str,
        Field(min_length=10, max_length=30)
    ]

    blog: Annotated[
        str,
        Field(max_length=500)
    ]


class UpdateBlog(BaseConfiguration):
    blog_title: Annotated[
        str,
        Field(min_length=10, max_length=30)
    ]

    blog: Annotated[
        str,
        Field(max_length=500)
    ]


class UpdateUser(BaseConfiguration):
    userid: int

    status: Literal[
        "activated",
        "deactivated"
    ]


class BlogResponse(BaseConfiguration):
    blogid: int
    blog_title: str
    blog: str
    created_at: datetime