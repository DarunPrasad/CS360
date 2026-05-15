"""Pydantic schemas — Module 3.1 / 3.2."""
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator

ContractStatus = Literal["Active", "Expired", "Terminated"]
PaymentStatus = Literal["Paid", "Partially Paid", "Not Due", "Due but not Paid"]


# ── CSAT / NPS ────────────────────────────────────────────────────────────────

class CsatNpsCreate(BaseModel):
    csat_score: Decimal | None = Field(None, ge=0, le=100)
    nps_category: str | None = Field(None, max_length=100)


class CsatNpsUpdate(CsatNpsCreate):
    pass


class CsatNpsOut(CsatNpsCreate):
    csat_nps_id: int
    customer_id: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Business Outlook ──────────────────────────────────────────────────────────

class BusinessOutlookCreate(BaseModel):
    business_context: str | None = None
    regulatory_context: str | None = None


class BusinessOutlookOut(BusinessOutlookCreate):
    outlook_id: int
    customer_id: str

    model_config = {"from_attributes": True}


# ── Operational Data ──────────────────────────────────────────────────────────

class OperationalDataCreate(BaseModel):
    attribute_name: str = Field(..., max_length=150)
    attribute_value: str | None = None


class OperationalDataUpdate(BaseModel):
    attribute_value: str | None = None


class OperationalDataOut(OperationalDataCreate):
    operational_data_id: int
    customer_id: str

    model_config = {"from_attributes": True}


# ── Contract ──────────────────────────────────────────────────────────────────

class ContractCreate(BaseModel):
    contract_name: str = Field(..., max_length=200)
    licensed_users: int | None = None
    active_users: int | None = None
    annual_recurring_revenue: Decimal | None = None
    start_date: date
    end_date: date | None = None
    contract_status: str = Field("Active", max_length=50)
    renewal_status: str | None = Field(None, max_length=50)
    renewal_rag: str | None = Field(None, max_length=20)
    auto_email_status: str | None = Field(None, max_length=50)
    escalation_status: str | None = Field(None, max_length=50)

    @model_validator(mode="after")
    def date_order(self) -> "ContractCreate":
        if self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date.")
        return self


class ContractUpdate(BaseModel):
    contract_name: str | None = Field(None, max_length=200)
    licensed_users: int | None = None
    active_users: int | None = None
    annual_recurring_revenue: Decimal | None = None
    start_date: date | None = None
    end_date: date | None = None
    contract_status: str | None = None
    renewal_status: str | None = None
    renewal_rag: str | None = None


class ContractOut(ContractCreate):
    contract_id: int
    customer_id: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Contract Payment History ──────────────────────────────────────────────────

class ContractPaymentCreate(BaseModel):
    payment_date: date
    paid_amount: Decimal = Field(..., gt=0)
    remarks: str | None = None


class ContractPaymentOut(ContractPaymentCreate):
    payment_id: int
    contract_id: int

    model_config = {"from_attributes": True}


# ── Contract Renewal ──────────────────────────────────────────────────────────

class ContractRenewalCreate(BaseModel):
    renewal_status: str | None = Field(None, max_length=50)
    renewal_date: date
    auto_email_status: str | None = Field(None, max_length=50)
    escalation_status: str | None = Field(None, max_length=50)
    remarks: str | None = None


class ContractRenewalUpdate(BaseModel):
    renewal_status: str | None = None
    remarks: str | None = None


class ContractRenewalOut(ContractRenewalCreate):
    renewal_id: int
    contract_id: int

    model_config = {"from_attributes": True}


# ── SOW ───────────────────────────────────────────────────────────────────────

class SowCreate(BaseModel):
    sow_description: str | None = None
    currency: str | None = Field(None, max_length=50)
    payment_basis: str | None = Field(None, max_length=100)
    nature_of_revenue: str | None = Field(None, max_length=100)
    invoice_value: Decimal = Field(..., gt=0)
    paid_value: Decimal = Field(..., ge=0)
    invoice_status: str | None = Field(None, max_length=50)
    payment_date: date | None = None
    paid_amount: Decimal | None = Field(None, ge=0)
    payment_status: PaymentStatus | None = None
    notes: str | None = None
    risks: str | None = None


class SowUpdate(BaseModel):
    invoice_value: Decimal | None = Field(None, gt=0)
    paid_value: Decimal | None = Field(None, ge=0)
    payment_status: PaymentStatus | None = None
    notes: str | None = None
    risks: str | None = None


class SowOut(SowCreate):
    sow_number: str
    customer_id: str

    model_config = {"from_attributes": True}


# ── SOW Payment ───────────────────────────────────────────────────────────────

class SowPaymentCreate(BaseModel):
    payment_date: date
    paid_amount: Decimal = Field(..., gt=0)


class SowPaymentOut(SowPaymentCreate):
    sow_payment_id: int
    sow_id: int

    model_config = {"from_attributes": True}


# ── Service Credits ───────────────────────────────────────────────────────────

class ServiceCreditCreate(BaseModel):
    service_name: str = Field(..., max_length=150)
    credit_type: str | None = Field(None, max_length=100)
    allocated_credits: Decimal = Field(..., gt=0)
    credit_status: str | None = Field(None, max_length=100)
    notes: str | None = None


class ServiceCreditUpdate(BaseModel):
    used_credits: Decimal | None = Field(None, ge=0)
    credit_status: str | None = None
    notes: str | None = None


class ServiceCreditOut(ServiceCreditCreate):
    credit_id: int
    customer_id: str
    used_credits: Decimal

    model_config = {"from_attributes": True}


# ── Revenue Breakdown ─────────────────────────────────────────────────────────

class RevenueBreakdownCreate(BaseModel):
    revenue_year: int = Field(..., gt=1900, lt=2200)
    annual_maintainance_cost: Decimal | None = Field(None, ge=0)
    statment_of_work_cost: Decimal | None = Field(None, ge=0)
    licensed_fee: Decimal | None = Field(None, ge=0)


class RevenueBreakdownUpdate(BaseModel):
    annual_maintainance_cost: Decimal | None = Field(None, ge=0)
    statment_of_work_cost: Decimal | None = Field(None, ge=0)
    licensed_fee: Decimal | None = Field(None, ge=0)


class RevenueBreakdownOut(RevenueBreakdownCreate):
    revenue_breakdown_id: int
    customer_id: str

    model_config = {"from_attributes": True}
