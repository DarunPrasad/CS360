"""Roles & Activities router."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.admin import (
    list_roles, get_role_by_id, create_role, update_role, delete_role,
    list_activities, create_activity,
    assign_users_to_role, remove_user_from_role,
    assign_activities_to_role, revoke_activity_from_role,
)
from app.db.session import get_db
from app.dependencies import require_roles
from app.models.admin import User
from app.schemas.admin import (
    RoleCreate, RoleOut, RoleUpdate,
    ActivityCreate, ActivityOut,
    AssignUsersRequest, AssignActivitiesRequest,
)
from app.schemas.common import PaginatedResponse, MessageResponse

router = APIRouter(tags=["Roles & Activities"])
AdminOnly = require_roles("Admin")


# ── Roles ──────────────────────────────────────────────────────────────────────

@router.get("/roles", response_model=PaginatedResponse[RoleOut])
async def get_roles(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    items, total = await list_roles(db, page, size)
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post("/roles", response_model=RoleOut, status_code=status.HTTP_201_CREATED)
async def add_role(
    data: RoleCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    role = await create_role(db, data, 0)
    return role


@router.get("/roles/{role_id}", response_model=RoleOut)
async def get_role(
    role_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    role = await get_role_by_id(db, role_id)
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found.")
    return role


@router.put("/roles/{role_id}", response_model=RoleOut)
async def edit_role(
    role_id: int,
    data: RoleUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    role = await get_role_by_id(db, role_id)
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found.")
    return await update_role(db, role, data)


@router.delete("/roles/{role_id}", response_model=MessageResponse)
async def remove_role(
    role_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    role = await get_role_by_id(db, role_id)
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found.")
    await delete_role(db, role)
    return MessageResponse(message="Role deleted.")


@router.post("/roles/{role_id}/users", response_model=MessageResponse)
async def assign_users(
    role_id: int,
    data: AssignUsersRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    await assign_users_to_role(db, role_id, data.user_ids, 0)
    return MessageResponse(message="Users assigned.")


@router.delete("/roles/{role_id}/users/{user_id}", response_model=MessageResponse)
async def unassign_user(
    role_id: int,
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    await remove_user_from_role(db, role_id, user_id)
    return MessageResponse(message="User removed from role.")


# ── Activities ─────────────────────────────────────────────────────────────────

@router.get("/activities", response_model=PaginatedResponse[ActivityOut])
async def get_activities(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    items, total = await list_activities(db, page, size)
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post("/activities", response_model=ActivityOut, status_code=status.HTTP_201_CREATED)
async def add_activity(
    data: ActivityCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await create_activity(db, data, 0)


@router.post("/roles/{role_id}/activities", response_model=MessageResponse)
async def assign_activities(
    role_id: int,
    data: AssignActivitiesRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    await assign_activities_to_role(db, role_id, data.activity_ids, 0)
    return MessageResponse(message="Activities assigned.")


@router.delete("/roles/{role_id}/activities/{activity_id}", response_model=MessageResponse)
async def revoke_activity(
    role_id: int,
    activity_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    await revoke_activity_from_role(db, role_id, activity_id)
    return MessageResponse(message="Activity revoked.")
