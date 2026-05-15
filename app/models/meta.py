"""SQLAlchemy models — Meta / lookup tables."""
from datetime import datetime

from sqlalchemy import Integer, SmallInteger, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class RegionMaster(Base):
    __tablename__ = "region_master"

    region_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    region_name: Mapped[str | None] = mapped_column(String(50))
    region_code: Mapped[str | None] = mapped_column(String(50))
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class ClassificationMaster(Base):
    __tablename__ = "classification_master"

    classification_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    classification_name: Mapped[str | None] = mapped_column(String(50))
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class SegmentMaster(Base):
    __tablename__ = "segment_master"

    segment_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    segment_name: Mapped[str | None] = mapped_column(String(50))
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class SubSegmentMaster(Base):
    __tablename__ = "sub_segment_master"

    sub_segment_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    segment_id: Mapped[int | None] = mapped_column(SmallInteger)
    sub_segment_name: Mapped[str | None] = mapped_column(String(100))
    created_by: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class RagStatus(Base):
    __tablename__ = "rag_status"

    rag_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    rag_code: Mapped[str] = mapped_column(String(10), nullable=False)
    rag_label: Mapped[str] = mapped_column(String(20), nullable=False)
    hex_color: Mapped[str | None] = mapped_column(String(7))
    created_by: Mapped[str | None] = mapped_column(String(30))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())


class NpsCategory(Base):
    __tablename__ = "nps_category"

    nps_category_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    nps_category_name: Mapped[str | None] = mapped_column(String(30))
    category_description: Mapped[str | None] = mapped_column(String(255))
    created_by: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(20))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class CSParameter(Base):
    """cs_parameter_details — single table replacing all individual meta lookup tables."""
    __tablename__ = "cs_parameter_details"

    cs_param_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    component_name: Mapped[str] = mapped_column(String(100), nullable=False)
    param_category: Mapped[str | None] = mapped_column(String(100))
    param_type: Mapped[str] = mapped_column(String(100), nullable=False)
    param_code: Mapped[str] = mapped_column(String(50), nullable=False)
    param_description: Mapped[str] = mapped_column(String(255), nullable=False)
    display_order: Mapped[int | None] = mapped_column(Integer)
    extra_value: Mapped[str | None] = mapped_column(String(255))


class MstInfluenceLevel(Base):
    __tablename__ = "mst_influence_level"

    influence_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    influence_name: Mapped[str] = mapped_column(String(20), nullable=False)
    created_by: Mapped[str | None] = mapped_column(String(30))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class MstAlignment(Base):
    __tablename__ = "mst_alignment"

    alignment_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    alignment_name: Mapped[str] = mapped_column(String(20), nullable=False)
    created_by: Mapped[str | None] = mapped_column(String(30))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class MstEngagementLevel(Base):
    __tablename__ = "mst_engagement_level"

    engagement_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    engagement_name: Mapped[str] = mapped_column(String(20), nullable=False)
    created_by: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class MstNatureOfRevenue(Base):
    __tablename__ = "mst_nature_of_revenue"

    nature_of_revenue_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    nature_of_revenue_code: Mapped[str] = mapped_column(String(20), nullable=False)
    nature_of_revenue_name: Mapped[str] = mapped_column(String(60), nullable=False)
    created_by: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class MstPaymentBasis(Base):
    __tablename__ = "mst_payment_basis"

    payment_basis_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    payment_basis_name: Mapped[str] = mapped_column(String(40), nullable=False)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class MstCurrency(Base):
    __tablename__ = "mst_currency"

    currency_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    currency_code: Mapped[str] = mapped_column(String(3), nullable=False)
    currency_name: Mapped[str] = mapped_column(String(40), nullable=False)
    symbol: Mapped[str | None] = mapped_column(String(5))
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class OperationalAttributeTable(Base):
    __tablename__ = "operational_attribute_table"

    attribute_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    attribute_name: Mapped[str | None] = mapped_column(String(50))
    segment_id: Mapped[int | None] = mapped_column(SmallInteger)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class InvoiceStatus(Base):
    __tablename__ = "invoice_status"

    invoice_status_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    invoice_status_name: Mapped[str | None] = mapped_column(String(50))
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(nullable=True, server_default=func.now())


class RenewalType(Base):
    __tablename__ = "renewal_type"

    renewal_type_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    renewal_type_name: Mapped[str | None] = mapped_column(String(50))


class CreditType(Base):
    __tablename__ = "credit_type"

    credit_type_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    credit_type_name: Mapped[str] = mapped_column(String(20), nullable=False)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(nullable=True, server_default=func.now())


class CreditStatus(Base):
    __tablename__ = "credit_status"

    credit_status_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    credit_status_name: Mapped[str | None] = mapped_column(String(50))


class RenewalStatus(Base):
    __tablename__ = "renewal_status"

    renewal_status_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    renewal_status_name: Mapped[str] = mapped_column(String(30), nullable=False)
