"""SQLAlchemy models — Admin module (users, roles, activities, sessions)."""
from datetime import datetime

from sqlalchemy import (
    Boolean, ForeignKey, Integer, String, Text, UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_by: Mapped[int | None] = mapped_column(Integer)
    created_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    modified_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())

    roles: Mapped[list["UserRole"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    sessions: Mapped[list["UserSession"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class Role(Base):
    __tablename__ = "roles"

    role_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(String(255))
    created_by: Mapped[int | None] = mapped_column(Integer)
    created_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    modified_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())

    users: Mapped[list["UserRole"]] = relationship(back_populates="role", cascade="all, delete-orphan")
    activities: Mapped[list["RoleActivity"]] = relationship(back_populates="role", cascade="all, delete-orphan")


class Activity(Base):
    __tablename__ = "activities"

    activity_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    activity_code: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(String(255))
    created_by: Mapped[int | None] = mapped_column(Integer)
    created_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    modified_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())

    roles: Mapped[list["RoleActivity"]] = relationship(back_populates="activity", cascade="all, delete-orphan")


class UserRole(Base):
    __tablename__ = "user_role"
    __table_args__ = (UniqueConstraint("user_id", "role_id"),)

    user_role_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.role_id"), nullable=False)
    created_by: Mapped[int | None] = mapped_column(Integer)
    created_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    modified_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="roles")
    role: Mapped["Role"] = relationship(back_populates="users")


class RoleActivity(Base):
    __tablename__ = "role_activity"
    __table_args__ = (UniqueConstraint("role_id", "activity_id"),)

    role_activity_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.role_id"), nullable=False)
    activity_id: Mapped[int] = mapped_column(ForeignKey("activities.activity_id"), nullable=False)
    created_by: Mapped[int | None] = mapped_column(Integer)
    created_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    modified_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())

    role: Mapped["Role"] = relationship(back_populates="activities")
    activity: Mapped["Activity"] = relationship(back_populates="roles")


class UserSession(Base):
    __tablename__ = "user_sessions"

    session_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    login_time: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    logout_time: Mapped[datetime | None] = mapped_column(nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_by: Mapped[int | None] = mapped_column(Integer)
    created_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    modified_date: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="sessions")
