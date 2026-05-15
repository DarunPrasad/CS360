"""Customer Master router."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.customer import (
    list_customers, get_customer, create_customer, update_customer, deactivate_customer,
    list_contacts, get_contact, create_contact, update_contact, delete_contact,
    list_ramco_contacts, create_ramco_contact,
)
from app.db.session import get_db
from app.dependencies import get_current_active_user, require_roles
from app.models.admin import User
from app.schemas.customer import (
    CustomerCreate, CustomerOut, CustomerUpdate,
    ContactCreate, ContactOut, ContactUpdate,
    RamcoContactCreate, RamcoContactUpdate, RamcoContactOut,
)
from app.schemas.common import PaginatedResponse, MessageResponse

router = APIRouter(prefix="/customers", tags=["Customer Master"])
# ===== AUTHENTICATION DISABLED FOR TESTING =====
# Auth = Depends(get_current_active_user)
# AdminOnly = require_roles("Admin")
# CSMOrAdmin = require_roles("Admin", "CSM")


@router.get("", response_model=PaginatedResponse[CustomerOut])
async def get_customers(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    region: str | None = None,
    segment: str | None = None,
    classification: str | None = None,
    rag_status: str | None = None,
    search: str | None = None,
):
    items, total = await list_customers(
        db, page, size,
        {"region_id": region, "segment_id": segment,
         "classification_id": classification, "rag_id": rag_status, "search": search},
    )
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post("", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
async def add_customer(
    data: CustomerCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await create_customer(db, data, "system")


@router.get("/{customer_id}", response_model=CustomerOut)
async def get_customer_detail(
    customer_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    customer = await get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return customer


@router.put("/{customer_id}", response_model=CustomerOut)
async def edit_customer(
    customer_id: str,
    data: CustomerUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    customer = await get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return await update_customer(db, customer, data, "system")


@router.delete("/{customer_id}", response_model=MessageResponse)
async def remove_customer(
    customer_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    customer = await get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    await deactivate_customer(db, customer)
    return MessageResponse(message="Customer deactivated.")


# ── Contacts ──────────────────────────────────────────────────────────────────

@router.get("/{customer_id}/contacts", response_model=PaginatedResponse[ContactOut])
async def get_contacts(
    customer_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    items, total = await list_contacts(db, customer_id, page, size)
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post("/{customer_id}/contacts", response_model=ContactOut, status_code=status.HTTP_201_CREATED)
async def add_contact(
    customer_id: str,
    data: ContactCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await create_contact(db, customer_id, data, "system")


@router.get("/{customer_id}/contacts/{contact_id}", response_model=ContactOut)
async def get_contact_detail(
    customer_id: str,
    contact_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    contact = await get_contact(db, contact_id)
    if not contact or contact.customer_id != customer_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found.")
    return contact


@router.put("/{customer_id}/contacts/{contact_id}", response_model=ContactOut)
async def edit_contact(
    customer_id: str,
    contact_id: int,
    data: ContactUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    contact = await get_contact(db, contact_id)
    if not contact or contact.customer_id != customer_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found.")
    return await update_contact(db, contact, data, "system")


@router.delete("/{customer_id}/contacts/{contact_id}", response_model=MessageResponse)
async def remove_contact(
    customer_id: str,
    contact_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    contact = await get_contact(db, contact_id)
    if not contact or contact.customer_id != customer_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found.")
    await delete_contact(db, contact)
    return MessageResponse(message="Contact deleted.")


# ── Ramco Contacts ────────────────────────────────────────────────────────────

@router.get("/{customer_id}/ramco-contacts", response_model=list[RamcoContactOut])
async def get_ramco_contacts(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    return await list_ramco_contacts(db)


@router.post("/{customer_id}/ramco-contacts", response_model=RamcoContactOut, status_code=status.HTTP_201_CREATED)
async def add_ramco_contact(customer_id: str, data: RamcoContactCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    return await create_ramco_contact(db, data, "system", customer_id)


@router.get("/{customer_id}/ramco-contacts/{ramco_contact_id}", response_model=RamcoContactOut)
async def get_ramco_contact_detail(customer_id: str, ramco_contact_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    from sqlalchemy import select
    from app.models.customer import RamcoContact
    result = await db.execute(select(RamcoContact).where(RamcoContact.ramco_contact_id == ramco_contact_id))
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ramco contact not found.")
    return obj


@router.put("/{customer_id}/ramco-contacts/{ramco_contact_id}", response_model=RamcoContactOut)
async def edit_ramco_contact(customer_id: str, ramco_contact_id: int, data: RamcoContactUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    from sqlalchemy import select
    from app.models.customer import RamcoContact
    result = await db.execute(select(RamcoContact).where(RamcoContact.ramco_contact_id == ramco_contact_id))
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ramco contact not found.")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete("/{customer_id}/ramco-contacts/{ramco_contact_id}", response_model=MessageResponse)
async def remove_ramco_contact(customer_id: str, ramco_contact_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    from sqlalchemy import select
    from app.models.customer import RamcoContact
    result = await db.execute(select(RamcoContact).where(RamcoContact.ramco_contact_id == ramco_contact_id))
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ramco contact not found.")
    await db.delete(obj)
    return MessageResponse(message="Ramco contact deleted.")
