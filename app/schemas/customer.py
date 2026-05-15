"""Pydantic schemas — Customer Master module."""
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator
import re


class CustomerBase(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=255)
    customer_code: str = Field(..., min_length=1, max_length=50)
    headquarters_location: str = Field(..., max_length=150)
    csm_owner: str = Field(..., max_length=150)
    product_version: str = Field(..., max_length=100)
    run_time_version: str = Field(..., max_length=100)
    lite_users_version: str = Field(..., max_length=100)
    hcm_cu_version: str = Field(..., max_length=100)
    epubs_version: str = Field(..., max_length=100)
    account_manager: str = Field(..., max_length=150)
    single_point_of_contact: str = Field(..., max_length=150)


class CustomerCreate(CustomerBase):
    region: str | None = Field(None, max_length=50)
    classification: str | None = Field(None, max_length=50)
    segment: str | None = Field(None, max_length=50)
    sub_segment: str | None = Field(None, max_length=50)
    rag_status: str | None = Field(None, max_length=50)
    revenue_band: str | None = Field(None, max_length=50)
    employee_count: str | None = Field(None, max_length=50)


class CustomerUpdate(BaseModel):
    customer_name: str | None = Field(None, max_length=255)
    customer_code: str | None = Field(None, max_length=50)
    headquarters_location: str | None = Field(None, max_length=150)
    region: str | None = Field(None, max_length=50)
    classification: str | None = Field(None, max_length=50)
    segment: str | None = Field(None, max_length=50)
    sub_segment: str | None = Field(None, max_length=50)
    rag_status: str | None = Field(None, max_length=50)
    csm_owner: str | None = Field(None, max_length=150)
    account_manager: str | None = Field(None, max_length=150)
    revenue_band: str | None = None
    employee_count: str | None = None


class CustomerOut(CustomerBase):
    customer_id: str
    region: str | None
    classification: str | None
    segment: str | None
    sub_segment: str | None
    rag_status: str | None
    revenue_band: str | None
    employee_count: str | None
    created_at: datetime | None
    last_updated_date: datetime | None
    # Version fields may be null in DB
    product_version: str | None = None
    run_time_version: str | None = None
    lite_users_version: str | None = None
    hcm_cu_version: str | None = None
    epubs_version: str | None = None
    csm_owner: str | None = None
    account_manager: str | None = None
    single_point_of_contact: str | None = None
    headquarters_location: str | None = None

    model_config = {"from_attributes": True}


# ── Customer Contacts ─────────────────────────────────────────────────────────

_URL_RE = re.compile(r"^https?://", re.IGNORECASE)


class ContactCreate(BaseModel):
    customer_contact_name: str = Field(..., max_length=150)
    role_description: str = Field(..., max_length=100)
    designation: str = Field(..., max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(None, max_length=20)
    location: str = Field(..., max_length=200)
    responsibility: str = Field(..., max_length=200)
    influence_level: str | None = Field(None, max_length=100)
    ramco_alignment: str | None = Field(None, max_length=100)
    engagement_level: str | None = Field(None, max_length=100)
    photo_url: str | None = None

    @field_validator("photo_url")
    @classmethod
    def valid_url(cls, v: str | None) -> str | None:
        if v and not _URL_RE.match(v):
            raise ValueError("photo_url must be a valid http/https URL.")
        return v


class ContactUpdate(BaseModel):
    customer_contact_name: str | None = Field(None, max_length=150)
    role_description: str | None = None
    designation: str | None = None
    email: EmailStr | None = None
    phone: str | None = Field(None, max_length=20)
    location: str | None = None
    responsibility: str | None = None
    influence_level: str | None = None
    ramco_alignment: str | None = None
    engagement_level: str | None = None
    photo_url: str | None = None


class ContactOut(ContactCreate):
    customer_contact_id: int
    customer_id: str

    model_config = {"from_attributes": True}


# ── Ramco Contacts ────────────────────────────────────────────────────────────

class RamcoContactCreate(BaseModel):
    ramco_contact_name: str = Field(..., max_length=150)
    role_description: str | None = Field(None, max_length=100)
    designation: str | None = Field(None, max_length=100)
    email: str | None = None
    phone: str | None = Field(None, max_length=20)
    location: str | None = Field(None, max_length=200)
    responsibility: str | None = Field(None, max_length=200)
    photo_url: str | None = None


class RamcoContactUpdate(BaseModel):
    ramco_contact_name: str | None = Field(None, max_length=150)
    role_description: str | None = Field(None, max_length=100)
    designation: str | None = Field(None, max_length=100)
    email: str | None = None
    phone: str | None = Field(None, max_length=20)
    location: str | None = Field(None, max_length=200)
    responsibility: str | None = Field(None, max_length=200)
    photo_url: str | None = None


class RamcoContactOut(RamcoContactCreate):
    ramco_contact_id: int
    customer_id: str | None

    model_config = {"from_attributes": True}
