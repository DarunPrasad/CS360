"""CRUD helpers — Admin module."""
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password
from app.models.admin import User, Role, Activity, UserRole, RoleActivity, UserSession
from app.schemas.admin import UserCreate, UserUpdate, RoleCreate, RoleUpdate, ActivityCreate


# ── Users ──────────────────────────────────────────────────────────────────────

async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    result = await db.execute(select(User).where(User.user_id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_username(db: AsyncSession, username: str) -> User | None:
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


async def list_users(db: AsyncSession, page: int, size: int, search: str | None, is_active: bool | None):
    q = select(User)
    if search:
        q = q.where(User.username.ilike(f"%{search}%"))
    if is_active is not None:
        q = q.where(User.is_active == is_active)
    total_q = select(func.count()).select_from(q.subquery())
    total = (await db.execute(total_q)).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return items, total


async def create_user(db: AsyncSession, data: UserCreate, created_by: int) -> User:
    user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password),
        created_by=created_by,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    for rid in data.role_ids:
        db.add(UserRole(user_id=user.user_id, role_id=rid, created_by=created_by))
    return user


async def update_user(db: AsyncSession, user: User, data: UserUpdate) -> User:
    for field, val in data.model_dump(exclude_unset=True).items():
        setattr(user, field, val)
    return user


async def deactivate_user(db: AsyncSession, user: User) -> None:
    user.is_active = False


async def change_password(db: AsyncSession, user: User, current_password: str, new_password: str) -> None:
    from fastapi import HTTPException, status
    if not verify_password(current_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect.")
    user.password_hash = hash_password(new_password)


# ── Roles ──────────────────────────────────────────────────────────────────────

async def list_roles(db: AsyncSession, page: int, size: int):
    q = select(Role)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return items, total


async def get_role_by_id(db: AsyncSession, role_id: int) -> Role | None:
    result = await db.execute(select(Role).where(Role.role_id == role_id))
    return result.scalar_one_or_none()


async def create_role(db: AsyncSession, data: RoleCreate, created_by: int) -> Role:
    role = Role(**data.model_dump(), created_by=created_by)
    db.add(role)
    await db.flush()
    await db.refresh(role)
    return role


async def update_role(db: AsyncSession, role: Role, data: RoleUpdate) -> Role:
    for field, val in data.model_dump(exclude_unset=True).items():
        setattr(role, field, val)
    return role


async def delete_role(db: AsyncSession, role: Role) -> None:
    await db.delete(role)


# ── Activities ─────────────────────────────────────────────────────────────────

async def list_activities(db: AsyncSession, page: int, size: int):
    q = select(Activity)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return items, total


async def create_activity(db: AsyncSession, data: ActivityCreate, created_by: int) -> Activity:
    act = Activity(**data.model_dump(), created_by=created_by)
    db.add(act)
    await db.flush()
    await db.refresh(act)
    return act


async def assign_users_to_role(db: AsyncSession, role_id: int, user_ids: list[int], created_by: int) -> None:
    for uid in user_ids:
        existing = await db.execute(
            select(UserRole).where(UserRole.role_id == role_id, UserRole.user_id == uid)
        )
        if not existing.scalar_one_or_none():
            db.add(UserRole(role_id=role_id, user_id=uid, created_by=created_by))


async def remove_user_from_role(db: AsyncSession, role_id: int, user_id: int) -> None:
    result = await db.execute(
        select(UserRole).where(UserRole.role_id == role_id, UserRole.user_id == user_id)
    )
    ur = result.scalar_one_or_none()
    if ur:
        await db.delete(ur)


async def assign_activities_to_role(db: AsyncSession, role_id: int, activity_ids: list[int], created_by: int) -> None:
    for aid in activity_ids:
        existing = await db.execute(
            select(RoleActivity).where(RoleActivity.role_id == role_id, RoleActivity.activity_id == aid)
        )
        if not existing.scalar_one_or_none():
            db.add(RoleActivity(role_id=role_id, activity_id=aid, created_by=created_by))


async def revoke_activity_from_role(db: AsyncSession, role_id: int, activity_id: int) -> None:
    result = await db.execute(
        select(RoleActivity).where(RoleActivity.role_id == role_id, RoleActivity.activity_id == activity_id)
    )
    ra = result.scalar_one_or_none()
    if ra:
        await db.delete(ra)


# ── Sessions ───────────────────────────────────────────────────────────────────

async def create_session(db: AsyncSession, user_id: int) -> UserSession:
    session = UserSession(user_id=user_id, created_by=user_id)
    db.add(session)
    await db.flush()
    await db.refresh(session)
    return session


async def close_session(db: AsyncSession, session_id: int) -> None:
    from datetime import datetime, timezone
    result = await db.execute(select(UserSession).where(UserSession.session_id == session_id))
    sess = result.scalar_one_or_none()
    if sess:
        sess.is_active = False
        sess.logout_time = datetime.now(timezone.utc)


async def list_sessions(db: AsyncSession, user_id: int, is_active: bool | None):
    q = select(UserSession).where(UserSession.user_id == user_id)
    if is_active is not None:
        q = q.where(UserSession.is_active == is_active)
    result = await db.execute(q)
    return result.scalars().all()
