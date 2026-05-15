"""Meta / lookup tables router — read-only endpoints backed by cs_parameter_details."""
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.meta import CSParameter

router = APIRouter(prefix="/meta", tags=["Meta / Lookups"])
# ===== AUTHENTICATION DISABLED FOR TESTING =====


@router.get("/test")
async def test_endpoint():
    return {"message": "This works without authentication!"}


async def _by_param_type(db: AsyncSession, param_type: str):
    q = select(CSParameter).where(CSParameter.param_type == param_type).order_by(CSParameter.display_order)
    rows = (await db.execute(q)).scalars().all()
    return [{"id": r.cs_param_id, "code": r.param_code, "name": r.param_description, "display_order": r.display_order} for r in rows]


@router.get("/regions")
async def get_regions(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_region")


@router.get("/classifications")
async def get_classifications(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_classification")


@router.get("/segments")
async def get_segments(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_business_segment")


@router.get("/segments/{segment_id}/sub-segments")
async def get_sub_segments(segment_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_sub_segment")


@router.get("/rag-statuses")
async def get_rag_statuses(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_rag_status")


@router.get("/nps-categories")
async def get_nps_categories(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_nps_category")


@router.get("/influence-levels")
async def get_influence_levels(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_influence_level")


@router.get("/alignments")
async def get_alignments(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_alignment")


@router.get("/engagement-levels")
async def get_engagement_levels(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_engagement_level")


@router.get("/currencies")
async def get_currencies(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_currency")


@router.get("/payment-bases")
async def get_payment_bases(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_payment_basis")


@router.get("/nature-of-revenue")
async def get_nature_of_revenue(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_nature_of_revenue")


@router.get("/invoice-statuses")
async def get_invoice_statuses(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_invoice_status")


@router.get("/renewal-types")
async def get_renewal_types(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_renewal_type")


@router.get("/renewal-statuses")
async def get_renewal_statuses(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_renewal_status")


@router.get("/credit-types")
async def get_credit_types(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_credit_type")


@router.get("/credit-statuses")
async def get_credit_statuses(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_credit_status")


@router.get("/operational-attributes")
async def get_operational_attributes(db: Annotated[AsyncSession, Depends(get_db)]):
    return await _by_param_type(db, "cs_operational_attribute")
