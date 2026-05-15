"""CS Parameters router — single endpoint replacing all individual meta lookup tables."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.meta import CSParameter
from app.schemas.common import PaginatedResponse, MessageResponse

router = APIRouter(prefix="/params", tags=["CS Parameters"])
# ===== AUTHENTICATION DISABLED FOR TESTING =====
# AdminOnly = require_roles("Admin")


# ── Schemas (inline — lightweight) ────────────────────────────────────────────

class CSParameterCreate(BaseModel):
    component_name: str = Field(..., max_length=100)
    param_category: str | None = Field(None, max_length=100)
    param_type: str = Field(..., max_length=100)
    param_code: str = Field(..., max_length=50)
    param_description: str = Field(..., max_length=255)
    display_order: int | None = None
    extra_value: str | None = Field(None, max_length=255)


class CSParameterUpdate(BaseModel):
    param_description: str | None = Field(None, max_length=255)
    display_order: int | None = None
    extra_value: str | None = Field(None, max_length=255)


class CSParameterOut(BaseModel):
    cs_param_id: int
    component_name: str
    param_category: str | None
    param_type: str
    param_code: str
    param_description: str
    display_order: int | None
    extra_value: str | None

    model_config = {"from_attributes": True}


# ── Routes ────────────────────────────────────────────────────────────────────

@router.get("", response_model=PaginatedResponse[CSParameterOut])
async def list_params(
    db: Annotated[AsyncSession, Depends(get_db)],
    component_name: str | None = None,
    param_category: str | None = None,
    param_type: str | None = None,
    page: int = Query(1, ge=1),
    size: int = Query(100, ge=1, le=500),
):
    q = select(CSParameter)
    if component_name:
        q = q.where(CSParameter.component_name == component_name)
    if param_category:
        q = q.where(CSParameter.param_category == param_category)
    if param_type:
        q = q.where(CSParameter.param_type == param_type)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.order_by(CSParameter.display_order).offset((page - 1) * size).limit(size))).scalars().all()
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.get("/{cs_param_id}", response_model=CSParameterOut)
async def get_param(cs_param_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(CSParameter).where(CSParameter.cs_param_id == cs_param_id))
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Parameter not found.")
    return obj


@router.post("", response_model=CSParameterOut, status_code=status.HTTP_201_CREATED)
async def create_param(data: CSParameterCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = CSParameter(**data.model_dump())
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


@router.put("/{cs_param_id}", response_model=CSParameterOut)
async def update_param(cs_param_id: int, data: CSParameterUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(CSParameter).where(CSParameter.cs_param_id == cs_param_id))
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Parameter not found.")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete("/{cs_param_id}", response_model=MessageResponse)
async def delete_param(cs_param_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(CSParameter).where(CSParameter.cs_param_id == cs_param_id))
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Parameter not found.")
    await db.delete(obj)
    return MessageResponse(message="Parameter deleted.")
