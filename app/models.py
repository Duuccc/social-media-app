from app.database import Base
from typing import Optional, List
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, func, ForeignKey
from datetime import datetime

class User(Base):
  __tablename__ = "users"

  id: Mapped[int] = mapped_column(primary_key=True, index=True, nullable=False)
  email: Mapped[str] = mapped_column(unique=True, nullable=False)
  password: Mapped[str] = mapped_column(nullable=False)
  created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

  posts: Mapped[List["Post"]] = relationship(back_populates="user")

class Post(Base):
  __tablename__ = "posts"

  id: Mapped[int] = mapped_column(primary_key=True, index=True, nullable=False)
  title: Mapped[str] = mapped_column(nullable=False)
  content: Mapped[str] = mapped_column(nullable=False)
  published: Mapped[bool] = mapped_column(nullable=False, server_default="TRUE")
  created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

  user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
  user: Mapped["User"] = relationship(back_populates="posts", lazy="selectin")

class Vote(Base):
  __tablename__ = "vote"

  user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
  post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True)