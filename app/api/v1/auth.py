"""Auth router — login, logout, refresh."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    create_access_token, create_refresh_token, decode_token, verify_password,
)
from app.crud.admin import create_session, close_session, get_user_by_username
from app.db.session import get_db
from app.dependencies import get_current_user
from app.models.admin import User
from app.schemas.admin import RefreshRequest, TokenPairResponse, TokenResponse
from app.schemas.common import MessageResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenPairResponse, summary="Authenticate and receive JWT tokens")
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user = await get_user_by_username(db, form_data.username)
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated.")

    await create_session(db, user.user_id)
    return TokenPairResponse(
        access_token=create_access_token(user.user_id),
        refresh_token=create_refresh_token(user.user_id),
        expires_in=1800,
    )


@router.post("/logout", response_model=MessageResponse, summary="Invalidate current session")
async def logout(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    # Closes the most recent active session for this user
    from sqlalchemy import select
    from app.models.admin import UserSession
    result = await db.execute(
        select(UserSession)
        .where(UserSession.user_id == current_user.user_id, UserSession.is_active == True)
        .order_by(UserSession.login_time.desc())
        .limit(1)
    )
    sess = result.scalar_one_or_none()
    if sess:
        await close_session(db, sess.session_id)
    return MessageResponse(message="Logged out successfully.")


@router.post("/refresh", response_model=TokenResponse, summary="Obtain new access token via refresh token")
async def refresh_token(
    payload: RefreshRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    from jose import JWTError
    try:
        data = decode_token(payload.refresh_token)
        if data.get("type") != "refresh":
            raise ValueError
        user_id = int(data["sub"])
    except (JWTError, ValueError, KeyError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.")

    from sqlalchemy import select
    from app.models.admin import User
    user = (await db.execute(select(User).where(User.user_id == user_id))).scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive.")

    return TokenResponse(access_token=create_access_token(user_id), expires_in=1800)
