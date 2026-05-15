"""Users router."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.admin import (
    list_users, get_user_by_id, create_user, update_user,
    deactivate_user, change_password, list_sessions,
)
from app.db.session import get_db
from app.dependencies import get_current_active_user, require_roles
from app.models.admin import User
from app.schemas.admin import (
    UserCreate, UserOut, UserUpdate, PasswordChange,
    SessionOut,
)
from app.schemas.common import PaginatedResponse, MessageResponse

router = APIRouter(prefix="/users", tags=["Users"])
# ===== AUTHENTICATION DISABLED FOR TESTING =====
# AdminOnly = require_roles("Admin")


@router.get("", response_model=PaginatedResponse[UserOut])
async def get_users(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search: str | None = None,
    is_active: bool | None = None,
):
    items, total = await list_users(db, page, size, search, is_active)
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def add_user(
    data: UserCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user = await create_user(db, data, 0)
    return user


@router.get("/{user_id}", response_model=UserOut)
async def get_user(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    return user


@router.put("/{user_id}", response_model=UserOut)
async def edit_user(
    user_id: int,
    data: UserUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    return await update_user(db, user, data)


@router.delete("/{user_id}", response_model=MessageResponse)
async def remove_user(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    await deactivate_user(db, user)
    return MessageResponse(message="User deactivated.")



@router.put("/{user_id}/password", response_model=MessageResponse)
async def update_password(
    user_id: int,
    data: PasswordChange,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    await change_password(db, user, data.current_password, data.new_password)
    return MessageResponse(message="Password updated.")


@router.get("/{user_id}/sessions", response_model=list[SessionOut])
async def get_sessions(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    is_active: bool | None = None,
):
    return await list_sessions(db, user_id, is_active)


# ── User-Customer access mapping ───────────────────────────────────────────────

@router.get("/{user_id}/customers", response_model=PaginatedResponse)
async def get_user_customers(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    from sqlalchemy import select, func
    from app.models.customer import UserCustomer, CustomerMaster
    q = (
        select(CustomerMaster.customer_id, CustomerMaster.customer_name)
        .join(UserCustomer, UserCustomer.customer_id == CustomerMaster.customer_id)
        .where(UserCustomer.user_id == user_id)
    )
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    rows = (await db.execute(q.offset((page - 1) * size).limit(size))).all()
    items = [{"customer_id": r.customer_id, "customer_name": r.customer_name} for r in rows]
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post("/{user_id}/customers", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def assign_customers_to_user(
    user_id: int,
    data: dict,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    from sqlalchemy import select
    from sqlalchemy.exc import IntegrityError
    from app.models.customer import UserCustomer
    from pydantic import BaseModel

    customer_ids: list[str] = data.get("customer_ids", [])
    for cid in customer_ids:
        existing = await db.execute(
            select(UserCustomer).where(UserCustomer.user_id == user_id, UserCustomer.customer_id == cid)
        )
        if not existing.scalar_one_or_none():
            db.add(UserCustomer(user_id=user_id, customer_id=cid))
    return MessageResponse(message="Customers assigned.")


@router.delete("/{user_id}/customers/{customer_id}", response_model=MessageResponse)
async def remove_customer_from_user(
    user_id: int,
    customer_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    from sqlalchemy import select
    from app.models.customer import UserCustomer
    result = await db.execute(
        select(UserCustomer).where(UserCustomer.user_id == user_id, UserCustomer.customer_id == customer_id)
    )
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found.")
    await db.delete(obj)
    return MessageResponse(message="Customer access removed.")
