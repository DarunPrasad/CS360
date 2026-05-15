"""SQLAlchemy models — Module 3.1 / 3.2 (contracts, revenue, credits, CSAT)."""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Date, ForeignKey, Integer, Numeric, String, Text, func, text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class CsatNpsSummary(Base):
    __tablename__ = "csat_nps_summary"

    csat_nps_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    csat_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    nps_category: Mapped[str | None] = mapped_column(String(100))
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_date: Mapped[datetime | None] = mapped_column(nullable=True)


class BusinessOutlook(Base):
    __tablename__ = "business_outlook"

    outlook_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    business_context: Mapped[str | None] = mapped_column(Text)
    regulatory_context: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_date: Mapped[datetime | None] = mapped_column(nullable=True)


class OperationalData(Base):
    __tablename__ = "operational_data"

    operational_data_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    attribute_name: Mapped[str] = mapped_column(String(150), nullable=False)
    attribute_value: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    created_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_date: Mapped[datetime | None] = mapped_column(nullable=True)


class Contract(Base):
    __tablename__ = "contract"

    contract_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    contract_name: Mapped[str] = mapped_column(String(200), nullable=False)
    licensed_users: Mapped[int | None] = mapped_column(Integer)
    active_users: Mapped[int | None] = mapped_column(Integer)
    annual_recurring_revenue: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date)
    renewal_status: Mapped[str | None] = mapped_column(String(50))
    renewal_rag: Mapped[str | None] = mapped_column(String(20))
    contract_status: Mapped[str] = mapped_column(String(50), nullable=False)
    auto_email_status: Mapped[str | None] = mapped_column(String(50))
    escalation_status: Mapped[str | None] = mapped_column(String(50))
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_date: Mapped[datetime | None] = mapped_column(nullable=True)


# ── Stub models for tables not yet in DB ─────────────────────────────────────
# These keep the route imports working; their GET endpoints will return empty.

class ContractPaymentHistory(Base):
    __tablename__ = "contract_payment_history"
    __table_args__ = {"extend_existing": True}

    payment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str | None] = mapped_column(String(36))
    contract_id: Mapped[int | None] = mapped_column(Integer)
    payment_date: Mapped[date | None] = mapped_column(Date)
    paid_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    remarks: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())


class ContractRenewal(Base):
    __tablename__ = "contract_renewal"
    __table_args__ = {"extend_existing": True}

    renewal_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    contract_id: Mapped[int | None] = mapped_column(Integer)
    renewal_status: Mapped[str | None] = mapped_column(String(50))
    renewal_date: Mapped[date | None] = mapped_column(Date)
    auto_email_status: Mapped[str | None] = mapped_column(String(50))
    escalation_status: Mapped[str | None] = mapped_column(String(50))
    remarks: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


# ── Revenue (renamed from SOW) ─────────────────────────────────────────────────

class Sow(Base):
    """Revenue table — was formerly SOW."""
    __tablename__ = "revenue_table"

    sow_number: Mapped[str] = mapped_column(String(20), primary_key=True, server_default=text("nextval('revenue_table_sow_number_seq'::regclass)"))
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    sow_description: Mapped[str | None] = mapped_column(Text)
    currency: Mapped[str | None] = mapped_column(String(50))
    payment_basis: Mapped[str | None] = mapped_column(String(100))
    nature_of_revenue: Mapped[str | None] = mapped_column(String(100))
    invoice_value: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    paid_value: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    invoice_status: Mapped[str | None] = mapped_column(String(50))
    payment_date: Mapped[date | None] = mapped_column(Date)
    paid_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    payment_status: Mapped[str | None] = mapped_column(String(50))
    notes: Mapped[str | None] = mapped_column(Text)
    risks: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_date: Mapped[datetime | None] = mapped_column(nullable=True)


class SowPaymentHistory(Base):
    """Stub — table may not exist."""
    __tablename__ = "sow_payment_history"
    __table_args__ = {"extend_existing": True}

    sow_payment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sow_id: Mapped[str | None] = mapped_column(String(20))
    payment_date: Mapped[date | None] = mapped_column(Date)
    paid_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())


class ServiceCredit(Base):
    __tablename__ = "service_credits"

    credit_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str] = mapped_column(String(36), nullable=False)
    service_name: Mapped[str] = mapped_column(String(150), nullable=False)
    credit_type: Mapped[str | None] = mapped_column(String(100))
    allocated_credits: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    used_credits: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0")
    credit_status: Mapped[str | None] = mapped_column(String(100))
    notes: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_date: Mapped[datetime | None] = mapped_column(nullable=True)


class RevenueBreakdown(Base):
    """Stub — table may not exist."""
    __tablename__ = "revenue_breakdown"
    __table_args__ = {"extend_existing": True}

    revenue_breakdown_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str | None] = mapped_column(String(36))
    revenue_year: Mapped[Decimal | None] = mapped_column(Numeric)
    annual_maintainance_cost: Mapped[Decimal | None] = mapped_column(Numeric)
    statment_of_work_cost: Mapped[Decimal | None] = mapped_column(Numeric)
    licensed_fee: Mapped[Decimal | None] = mapped_column(Numeric)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
