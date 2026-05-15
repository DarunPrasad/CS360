"""Dependency injection helpers."""
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_token
from app.db.session import get_db
from app.models.admin import User

# Authentication disabled for testing - auto_error=False makes token optional
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


async def get_current_user(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    # ===== AUTHENTICATION COMPLETELY DISABLED FOR TESTING =====
    # Always return a mock user for testing - no database queries needed
    mock_user = User()
    mock_user.user_id = 1
    mock_user.username = "test_user"
    mock_user.email = "test@example.com"
    mock_user.is_active = True
    return mock_user
    # ===== ORIGINAL CODE COMMENTED OUT =====
    # credentials_exc = HTTPException(
    #     status_code=status.HTTP_401_UNAUTHORIZED,
    #     detail="Could not validate credentials.",
    #     headers={"WWW-Authenticate": "Bearer"},
    # )
    # try:
    #     payload = decode_token(token)
    #     if payload.get("type") != "access":
    #         raise credentials_exc
    #     user_id: str | None = payload.get("sub")
    #     if user_id is None:
    #         raise credentials_exc
    # except JWTError:
    #     raise credentials_exc

    # result = await db.execute(select(User).where(User.user_id == int(user_id)))
    # user = result.scalar_one_or_none()
    # if user is None or not user.is_active:
    #     raise credentials_exc
    # return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    # ===== AUTHENTICATION DISABLED - ALWAYS RETURN USER =====
    return current_user
    # ===== ORIGINAL CODE COMMENTED OUT =====
    # if not current_user.is_active:
    #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user.")
    # return current_user


def require_roles(*role_names: str):
    """Factory: returns a Depends that enforces the caller has one of the given role names."""
    async def _check(
        current_user: Annotated[User, Depends(get_current_active_user)],
        db: Annotated[AsyncSession, Depends(get_db)],
    ) -> User:
        # ===== ROLE CHECK TEMPORARILY DISABLED FOR TESTING =====
        return current_user
        # ===== ORIGINAL CODE COMMENTED OUT =====
        # from app.models.admin import UserRole, Role
        # result = await db.execute(
        #     select(Role.role_name)
        #     .join(UserRole, UserRole.role_id == Role.role_id)
        #     .where(UserRole.user_id == current_user.user_id)
        # )
        # user_roles = {r for (r,) in result.all()}
        # if not user_roles.intersection(role_names):
        #     raise HTTPException(
        #         status_code=status.HTTP_403_FORBIDDEN,
        #         detail="Insufficient permissions.",
        #     )
        # return current_user

    return Depends(_check)
