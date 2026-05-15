"""Pydantic schemas — Admin module."""
import re
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

_PASSWORD_RE = re.compile(r"^(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$")


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=8)


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenPairResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


# ── Users ──────────────────────────────────────────────────────────────────────

class UserBase(BaseModel):
    username: str = Field(..., min_length=1, max_length=100)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    role_ids: list[int] = Field(default_factory=list)

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not _PASSWORD_RE.match(v):
            raise ValueError(
                "Password must be at least 8 characters and contain an uppercase letter, "
                "a digit, and a special character."
            )
        return v


class UserUpdate(BaseModel):
    username: str | None = Field(None, min_length=1, max_length=100)
    email: EmailStr | None = None
    is_active: bool | None = None


class UserOut(UserBase):
    user_id: int
    is_active: bool
    created_date: datetime

    model_config = {"from_attributes": True}


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8)

    @field_validator("new_password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not _PASSWORD_RE.match(v):
            raise ValueError(
                "Password must be at least 8 characters and contain an uppercase letter, "
                "a digit, and a special character."
            )
        return v

    @model_validator(mode="after")
    def passwords_differ(self) -> "PasswordChange":
        if self.current_password == self.new_password:
            raise ValueError("New password must differ from current password.")
        return self


# ── Roles ──────────────────────────────────────────────────────────────────────

class RoleBase(BaseModel):
    role_name: str = Field(..., min_length=1, max_length=50)
    description: str | None = Field(None, max_length=255)


class RoleCreate(RoleBase):
    pass


class RoleUpdate(BaseModel):
    role_name: str | None = Field(None, min_length=1, max_length=50)
    description: str | None = None


class RoleOut(RoleBase):
    role_id: int
    created_date: datetime

    model_config = {"from_attributes": True}


# ── Activities ────────────────────────────────────────────────────────────────

class ActivityCreate(BaseModel):
    activity_code: str = Field(..., min_length=1, max_length=100)
    description: str | None = Field(None, max_length=255)


class ActivityOut(ActivityCreate):
    activity_id: int

    model_config = {"from_attributes": True}


class AssignUsersRequest(BaseModel):
    user_ids: list[int] = Field(..., min_length=1)


class AssignActivitiesRequest(BaseModel):
    activity_ids: list[int] = Field(..., min_length=1)


# ── Sessions ──────────────────────────────────────────────────────────────────

class SessionOut(BaseModel):
    session_id: int
    login_time: datetime
    logout_time: datetime | None
    is_active: bool

    model_config = {"from_attributes": True}
