from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    userid = Column(Integer, primary_key=True, autoincrement=True)

    username = Column(String(20), nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)

    role = Column(String, default="User")
    status = Column(String, default="deactivated")

    blogs = relationship(
        "Blog",
        back_populates="owner",
        cascade="all, delete"
    )


class Blog(Base):
    __tablename__ = "blogs"

    blogid = Column(Integer, primary_key=True, autoincrement=True)

    author = Column(
        Integer,
        ForeignKey("users.userid")
    )

    blog_title = Column(String(30))
    blog = Column(String(500))

    created_at = Column(DateTime)
    updated_at = Column(DateTime, nullable=True)

    status = Column(String, default="Published")

    owner = relationship(
        "User",
        back_populates="blogs"
    )