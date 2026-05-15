"""Customer Profile & Subscription router — contracts, SOW, CSAT, revenue, service credits."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import get_current_active_user, require_roles
from app.models.admin import User
from app.models.customer_profile_subscription import (
    CsatNpsSummary, BusinessOutlook, OperationalData,
    Contract, ContractPaymentHistory, ContractRenewal,
    Sow, SowPaymentHistory, ServiceCredit, RevenueBreakdown,
)
from app.schemas.customer_profile_subscription import (
    CsatNpsCreate, CsatNpsUpdate, CsatNpsOut,
    BusinessOutlookCreate, BusinessOutlookOut,
    OperationalDataCreate, OperationalDataUpdate, OperationalDataOut,
    ContractCreate, ContractUpdate, ContractOut,
    ContractPaymentCreate, ContractPaymentOut,
    ContractRenewalCreate, ContractRenewalUpdate, ContractRenewalOut,
    SowCreate, SowUpdate, SowOut,
    SowPaymentCreate, SowPaymentOut,
    ServiceCreditCreate, ServiceCreditUpdate, ServiceCreditOut,
    RevenueBreakdownCreate, RevenueBreakdownUpdate, RevenueBreakdownOut,
)
from app.schemas.common import PaginatedResponse, MessageResponse

router = APIRouter(prefix="/customers/{customer_id}", tags=["Customer Profile & Subscription"])
# ===== AUTHENTICATION DISABLED FOR TESTING =====
# Auth = Depends(get_current_active_user)
# CSMOrAdmin = require_roles("Admin", "CSM")
# AdminOnly = require_roles("Admin")


def _not_found(name: str):
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{name} not found.")


async def _get_or_404(db: AsyncSession, model, pk_col, pk_val, name: str):
    result = await db.execute(select(model).where(pk_col == pk_val))
    obj = result.scalar_one_or_none()
    if not obj:
        _not_found(name)
    return obj


# ── CSAT / NPS ────────────────────────────────────────────────────────────────

@router.get("/csat-nps", response_model=list[CsatNpsOut])
async def get_csat_nps(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(CsatNpsSummary).where(CsatNpsSummary.customer_id == customer_id))
    return result.scalars().all()


@router.post("/csat-nps", response_model=CsatNpsOut, status_code=status.HTTP_201_CREATED)
async def add_csat_nps(customer_id: str, data: CsatNpsCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = CsatNpsSummary(customer_id=customer_id, **data.model_dump(), created_by="system", last_updated_by="system")
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


@router.put("/csat-nps/{csat_nps_id}", response_model=CsatNpsOut)
async def update_csat_nps(customer_id: str, csat_nps_id: int, data: CsatNpsUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, CsatNpsSummary, CsatNpsSummary.csat_nps_id, csat_nps_id, "CSAT/NPS entry")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    obj.last_updated_by = "system"
    return obj


# ── Business Outlook ──────────────────────────────────────────────────────────

@router.get("/business-outlook", response_model=list[BusinessOutlookOut])
async def get_business_outlook(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(BusinessOutlook).where(BusinessOutlook.customer_id == customer_id))
    return result.scalars().all()


@router.post("/business-outlook", response_model=BusinessOutlookOut, status_code=status.HTTP_201_CREATED)
async def add_business_outlook(customer_id: str, data: BusinessOutlookCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = BusinessOutlook(customer_id=customer_id, **data.model_dump(), created_by="system", last_updated_by="system")
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


@router.put("/business-outlook/{outlook_id}", response_model=BusinessOutlookOut)
async def update_business_outlook(customer_id: str, outlook_id: int, data: BusinessOutlookCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, BusinessOutlook, BusinessOutlook.outlook_id, outlook_id, "Business Outlook")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    obj.last_updated_by = "system"
    return obj


# ── Operational Data ──────────────────────────────────────────────────────────

@router.get("/operational-data", response_model=list[OperationalDataOut])
async def get_operational_data(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)], attribute_name: str | None = None):
    q = select(OperationalData).where(OperationalData.customer_id == customer_id)
    if attribute_name:
        q = q.where(OperationalData.attribute_name == attribute_name)
    return (await db.execute(q)).scalars().all()


@router.post("/operational-data", response_model=OperationalDataOut, status_code=status.HTTP_201_CREATED)
async def add_operational_data(customer_id: str, data: OperationalDataCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = OperationalData(customer_id=customer_id, **data.model_dump(), created_by="system", last_updated_by="system")
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


@router.put("/operational-data/{op_data_id}", response_model=OperationalDataOut)
async def update_operational_data(customer_id: str, op_data_id: int, data: OperationalDataUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, OperationalData, OperationalData.operational_data_id, op_data_id, "Operational Data")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    obj.last_updated_by = "system"
    return obj


# ── Contracts ─────────────────────────────────────────────────────────────────

@router.get("/contracts", response_model=PaginatedResponse[ContractOut])
async def get_contracts(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)], page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), contract_status: str | None = None, renewal_status: str | None = None):
    q = select(Contract).where(Contract.customer_id == customer_id)
    if contract_status:
        q = q.where(Contract.contract_status == contract_status)
    if renewal_status:
        q = q.where(Contract.renewal_status == renewal_status)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post("/contracts", response_model=ContractOut, status_code=status.HTTP_201_CREATED)
async def add_contract(customer_id: str, data: ContractCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = Contract(customer_id=customer_id, **data.model_dump(), created_by="system", last_updated_by="system")
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


@router.get("/contracts/{contract_id}", response_model=ContractOut)
async def get_contract(customer_id: str, contract_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Contract, Contract.contract_id, contract_id, "Contract")
    return obj


@router.put("/contracts/{contract_id}", response_model=ContractOut)
async def update_contract(customer_id: str, contract_id: int, data: ContractUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Contract, Contract.contract_id, contract_id, "Contract")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    obj.last_updated_by = "system"
    return obj


@router.delete("/contracts/{contract_id}", response_model=MessageResponse)
async def delete_contract(customer_id: str, contract_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Contract, Contract.contract_id, contract_id, "Contract")
    await db.delete(obj)
    return MessageResponse(message="Contract deleted.")


# ── Contract Payments ─────────────────────────────────────────────────────────

@router.get("/contracts/{contract_id}/payments", response_model=PaginatedResponse[ContractPaymentOut])
async def get_contract_payments(customer_id: str, contract_id: int, db: Annotated[AsyncSession, Depends(get_db)], page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
    try:
        q = select(ContractPaymentHistory).where(ContractPaymentHistory.contract_id == contract_id)
        total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
        items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
        return PaginatedResponse(items=items, total=total, page=page, size=size)
    except Exception:
        return PaginatedResponse(items=[], total=0, page=page, size=size)


@router.post("/contracts/{contract_id}/payments", response_model=ContractPaymentOut, status_code=status.HTTP_201_CREATED)
async def add_contract_payment(customer_id: str, contract_id: int, data: ContractPaymentCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = ContractPaymentHistory(customer_id=customer_id, contract_id=contract_id, **data.model_dump(), created_by="system", last_updated_by="system")
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


# ── Contract Renewals ─────────────────────────────────────────────────────────

@router.get("/contracts/{contract_id}/renewals", response_model=list[ContractRenewalOut])
async def get_renewals(customer_id: str, contract_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        result = await db.execute(select(ContractRenewal).where(ContractRenewal.contract_id == contract_id))
        return result.scalars().all()
    except Exception:
        return []


@router.post("/contracts/{contract_id}/renewals", response_model=ContractRenewalOut, status_code=status.HTTP_201_CREATED)
async def add_renewal(customer_id: str, contract_id: int, data: ContractRenewalCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = ContractRenewal(contract_id=contract_id, **data.model_dump())
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


@router.put("/contracts/{contract_id}/renewals/{renewal_id}", response_model=ContractRenewalOut)
async def update_renewal(customer_id: str, contract_id: int, renewal_id: int, data: ContractRenewalUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, ContractRenewal, ContractRenewal.renewal_id, renewal_id, "Renewal")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


# ── Revenue (SOW) ─────────────────────────────────────────────────────────────

@router.get("/revenue", response_model=PaginatedResponse[SowOut])
async def get_revenue_list(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)], page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), payment_status: str | None = None, invoice_status: str | None = None):
    q = select(Sow).where(Sow.customer_id == customer_id)
    if payment_status:
        q = q.where(Sow.payment_status == payment_status)
    if invoice_status:
        q = q.where(Sow.invoice_status == invoice_status)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post("/revenue", response_model=SowOut, status_code=status.HTTP_201_CREATED)
async def add_revenue(customer_id: str, data: SowCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = Sow(customer_id=customer_id, **data.model_dump(), created_by="system", last_updated_by="system")
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


@router.get("/revenue/{sow_id}", response_model=SowOut)
async def get_revenue_detail(customer_id: str, sow_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    return await _get_or_404(db, Sow, Sow.sow_number, sow_id, "Revenue record")


@router.put("/revenue/{sow_id}", response_model=SowOut)
async def update_revenue(customer_id: str, sow_id: str, data: SowUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Sow, Sow.sow_number, sow_id, "Revenue record")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    obj.last_updated_by = "system"
    return obj


@router.delete("/revenue/{sow_id}", response_model=MessageResponse)
async def delete_revenue(customer_id: str, sow_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Sow, Sow.sow_number, sow_id, "Revenue record")
    await db.delete(obj)
    return MessageResponse(message="Revenue record deleted.")


@router.get("/revenue/{sow_id}/payments", response_model=list[SowPaymentOut])
async def get_revenue_payments(customer_id: str, sow_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        result = await db.execute(select(SowPaymentHistory).where(SowPaymentHistory.sow_id == sow_id))
        return result.scalars().all()
    except Exception:
        return []


@router.post("/revenue/{sow_id}/payments", response_model=SowPaymentOut, status_code=status.HTTP_201_CREATED)
async def add_revenue_payment(customer_id: str, sow_id: str, data: SowPaymentCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = SowPaymentHistory(sow_id=sow_id, **data.model_dump(), created_by="system")
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


# ── Service Credits ────────────────────────────────────────────────────────────

@router.get("/service-credits", response_model=list[ServiceCreditOut])
async def get_service_credits(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(ServiceCredit).where(ServiceCredit.customer_id == customer_id))
    return result.scalars().all()


@router.post("/service-credits", response_model=ServiceCreditOut, status_code=status.HTTP_201_CREATED)
async def add_service_credit(customer_id: str, data: ServiceCreditCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = ServiceCredit(customer_id=customer_id, **data.model_dump(), created_by="system", last_updated_by="system")
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


@router.put("/service-credits/{credit_id}", response_model=ServiceCreditOut)
async def update_service_credit(customer_id: str, credit_id: int, data: ServiceCreditUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, ServiceCredit, ServiceCredit.credit_id, credit_id, "Service Credit")
    if data.used_credits is not None and data.used_credits > obj.allocated_credits:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="used_credits cannot exceed allocated_credits.")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    obj.last_updated_by = "system"
    return obj


# ── Revenue Breakdown ─────────────────────────────────────────────────────────

@router.get("/revenue-breakdown", response_model=list[RevenueBreakdownOut])
async def get_revenue_breakdown(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)], revenue_year: int | None = None):
    try:
        q = select(RevenueBreakdown).where(RevenueBreakdown.customer_id == customer_id)
        if revenue_year:
            q = q.where(RevenueBreakdown.revenue_year == revenue_year)
        return (await db.execute(q)).scalars().all()
    except Exception:
        return []


@router.post("/revenue-breakdown", response_model=RevenueBreakdownOut, status_code=status.HTTP_201_CREATED)
async def add_revenue_breakdown(customer_id: str, data: RevenueBreakdownCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = RevenueBreakdown(customer_id=customer_id, **data.model_dump(), created_by="system")
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return obj


@router.put("/revenue-breakdown/{rb_id}", response_model=RevenueBreakdownOut)
async def update_revenue_breakdown(customer_id: str, rb_id: int, data: RevenueBreakdownUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, RevenueBreakdown, RevenueBreakdown.revenue_breakdown_id, rb_id, "Revenue Breakdown")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    obj.last_updated_by = "system"
    return obj

