"""CRUD helpers — Customer Master module."""
import uuid
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import CustomerMaster, CustomerContact, RamcoContact
from app.schemas.customer import CustomerCreate, CustomerUpdate, ContactCreate, ContactUpdate, RamcoContactCreate


async def list_customers(db: AsyncSession, page: int, size: int, filters: dict):
    q = select(CustomerMaster)
    if filters.get("region_id"):
        q = q.where(CustomerMaster.region == filters["region_id"])
    if filters.get("segment_id"):
        q = q.where(CustomerMaster.segment == filters["segment_id"])
    if filters.get("classification_id"):
        q = q.where(CustomerMaster.classification == filters["classification_id"])
    if filters.get("rag_id") is not None:
        q = q.where(CustomerMaster.rag_status == filters["rag_id"])
    if filters.get("search"):
        q = q.where(CustomerMaster.customer_name.ilike(f"%{filters['search']}%"))
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return items, total


async def get_customer(db: AsyncSession, customer_id: str) -> CustomerMaster | None:
    result = await db.execute(select(CustomerMaster).where(CustomerMaster.customer_id == customer_id))
    return result.scalar_one_or_none()


async def create_customer(db: AsyncSession, data: CustomerCreate, created_by: str) -> CustomerMaster:
    # DB FK columns on child tables are VARCHAR(10), so keep ID ≤ 10 chars
    customer_id = uuid.uuid4().hex[-10:]
    customer = CustomerMaster(**data.model_dump(), customer_id=customer_id, created_by=created_by, last_updated_by=created_by)
    db.add(customer)
    await db.flush()
    await db.refresh(customer)
    return customer


async def update_customer(db: AsyncSession, customer: CustomerMaster, data: CustomerUpdate, updated_by: str) -> CustomerMaster:
    for field, val in data.model_dump(exclude_unset=True).items():
        setattr(customer, field, val)
    customer.last_updated_by = updated_by
    return customer


async def deactivate_customer(db: AsyncSession, customer: CustomerMaster) -> None:
    from sqlalchemy import text
    cid = customer.customer_id
    # Delete grandchildren first
    await db.execute(text("DELETE FROM meeting_participants WHERE meeting_id IN (SELECT meeting_id FROM meeting WHERE customer_id = :cid)"), {"cid": cid})
    await db.execute(text("DELETE FROM qbr_talking_points WHERE qbr_id IN (SELECT qbr_id FROM qbr WHERE customer_id = :cid)"), {"cid": cid})
    await db.execute(text("DELETE FROM sub_tasks WHERE initiative_id IN (SELECT initiative_id FROM initiatives WHERE customer_id = :cid)"), {"cid": cid})
    for table, col in [
        ("business_outlook", "customer_id"),
        ("csat_nps_summary", "customer_id"),
        ("operational_data", "customer_id"),
        ("service_credits", "customer_id"),
        ("contract", "customer_id"),
        ("revenue_table", "customer_id"),
        ("meeting", "customer_id"),
        ("qbr", "customer_id"),
        ("initiatives", "customer_id"),
        ("risks", "customer_id"),
        ("action_item", "customer_id"),
        ("strategic_planning", "customer_id"),
        ("user_customer", "customer_id"),
    ]:
        await db.execute(text(f"DELETE FROM {table} WHERE {col} = :cid"), {"cid": cid})
    await db.delete(customer)


# ── Contacts ──────────────────────────────────────────────────────────────────

async def list_contacts(db: AsyncSession, customer_id: str, page: int, size: int):
    q = select(CustomerContact).where(CustomerContact.customer_id == customer_id)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return items, total


async def get_contact(db: AsyncSession, contact_id: int) -> CustomerContact | None:
    result = await db.execute(select(CustomerContact).where(CustomerContact.customer_contact_id == contact_id))
    return result.scalar_one_or_none()


async def create_contact(db: AsyncSession, customer_id: str, data: ContactCreate, created_by: str) -> CustomerContact:
    contact = CustomerContact(customer_id=customer_id, **data.model_dump(), created_by=created_by, last_updated_by=created_by)
    db.add(contact)
    await db.flush()
    await db.refresh(contact)
    return contact


async def update_contact(db: AsyncSession, contact: CustomerContact, data: ContactUpdate, updated_by: str) -> CustomerContact:
    for field, val in data.model_dump(exclude_unset=True).items():
        setattr(contact, field, val)
    contact.last_updated_by = updated_by
    return contact


async def delete_contact(db: AsyncSession, contact: CustomerContact) -> None:
    await db.delete(contact)


# ── Ramco Contacts ────────────────────────────────────────────────────────────

async def list_ramco_contacts(db: AsyncSession):
    result = await db.execute(select(RamcoContact))
    return result.scalars().all()


async def create_ramco_contact(db: AsyncSession, data: RamcoContactCreate, created_by: str, customer_id: str) -> RamcoContact:
    contact = RamcoContact(**data.model_dump(), customer_id=customer_id, created_by=created_by, last_updated_by=created_by)
    db.add(contact)
    await db.flush()
    await db.refresh(contact)
    return contact
