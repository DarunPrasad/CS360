"""SQLAlchemy models — Customer Master module."""
from datetime import datetime

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class CustomerMaster(Base):
    __tablename__ = "customer_master"

    customer_id: Mapped[str] = mapped_column(String(10), primary_key=True)
    customer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    customer_code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    region: Mapped[str | None] = mapped_column(String(50))
    classification: Mapped[str | None] = mapped_column(String(50))
    segment: Mapped[str | None] = mapped_column(String(50))
    sub_segment: Mapped[str | None] = mapped_column(String(50))
    headquarters_location: Mapped[str | None] = mapped_column(String(150))
    rag_status: Mapped[str | None] = mapped_column(String(50))
    revenue_band: Mapped[str | None] = mapped_column(String(50))
    employee_count: Mapped[str | None] = mapped_column(String(50))
    csm_owner: Mapped[str | None] = mapped_column(String(150))
    product_version: Mapped[str | None] = mapped_column(String(100))
    run_time_version: Mapped[str | None] = mapped_column(String(100))
    lite_users_version: Mapped[str | None] = mapped_column(String(100))
    hcm_cu_version: Mapped[str | None] = mapped_column(String(100))
    epubs_version: Mapped[str | None] = mapped_column(String(100))
    account_manager: Mapped[str | None] = mapped_column(String(150))
    single_point_of_contact: Mapped[str | None] = mapped_column(String(150))
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_date: Mapped[datetime | None] = mapped_column(nullable=True)

    contacts: Mapped[list["CustomerContact"]] = relationship(back_populates="customer", cascade="all, delete-orphan")


class RoleCustomer(Base):
    __tablename__ = "role_customer"
    __table_args__ = (UniqueConstraint("role_id", "customer_id"),)

    role_customer_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.role_id"), nullable=False)
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_at: Mapped[datetime | None] = mapped_column(nullable=True)


class UserCustomer(Base):
    """Row-level access control: which customers a user can access."""
    __tablename__ = "user_customer"
    __table_args__ = (UniqueConstraint("user_id", "customer_id"),)

    user_customer_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    created_by: Mapped[int | None] = mapped_column(Integer)
    created_date: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    modified_date: Mapped[datetime | None] = mapped_column(nullable=True)


class RamcoContact(Base):
    __tablename__ = "ramco_contacts"

    ramco_contact_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("customer_master.customer_id"))
    ramco_contact_name: Mapped[str] = mapped_column(String(150), nullable=False)
    role_description: Mapped[str | None] = mapped_column(String(100))
    designation: Mapped[str | None] = mapped_column(String(100))
    email: Mapped[str | None] = mapped_column(String(254))
    phone: Mapped[str | None] = mapped_column(String(20))
    location: Mapped[str | None] = mapped_column(String(200))
    responsibility: Mapped[str | None] = mapped_column(String(200))
    photo_url: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_date: Mapped[datetime | None] = mapped_column(nullable=True)


class CustomerContact(Base):
    __tablename__ = "customer_contacts"

    customer_contact_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    customer_contact_name: Mapped[str] = mapped_column(String(150), nullable=False)
    role_description: Mapped[str] = mapped_column(String(100), nullable=False)
    designation: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str | None] = mapped_column(String(254), unique=True)
    phone: Mapped[str | None] = mapped_column(String(20))
    location: Mapped[str] = mapped_column(String(200), nullable=False)
    responsibility: Mapped[str] = mapped_column(String(200), nullable=False)
    influence_level: Mapped[str | None] = mapped_column(String(100))
    ramco_alignment: Mapped[str | None] = mapped_column(String(100))
    engagement_level: Mapped[str | None] = mapped_column(String(100))
    photo_url: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    last_updated_by: Mapped[str | None] = mapped_column(String(50))
    last_updated_date: Mapped[datetime | None] = mapped_column(nullable=True)

    customer: Mapped["CustomerMaster"] = relationship(back_populates="contacts")
