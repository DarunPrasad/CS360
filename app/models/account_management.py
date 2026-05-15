"""SQLAlchemy models — Module 3.4 (QBR, Meetings, Initiatives, Risks, Actions)."""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean, Date, ForeignKey, Integer, Numeric, String, Text, func, text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class Attachment(Base):
    __tablename__ = "attachments"

    attachment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[int | None] = mapped_column(Integer)
    meeting_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("meeting.meeting_id"))
    qbr_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("qbr.qbr_id"))
    initiative_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("initiatives.initiative_id"))
    action_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("action_item.action_id"))
    file_id: Mapped[str | None] = mapped_column(String(100))
    file_url: Mapped[str | None] = mapped_column(String(500))
    uploaded_by: Mapped[str | None] = mapped_column(String(100))
    uploaded_at: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())


class Qbr(Base):
    __tablename__ = "qbr"

    qbr_id: Mapped[str] = mapped_column(String(20), primary_key=True, server_default=text("nextval('qbr_qbr_id_seq'::regclass)"))
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    quarter: Mapped[str] = mapped_column(String(20), nullable=False)
    qbr_date: Mapped[date] = mapped_column(Date, nullable=False)
    status_id: Mapped[str | None] = mapped_column(String(50))
    qbr_type: Mapped[bool | None] = mapped_column(Boolean)
    ramco_rep: Mapped[int | None] = mapped_column(Integer)
    ramco_rep_info: Mapped[str | None] = mapped_column(String(150))
    customer_rep: Mapped[int | None] = mapped_column(Integer)
    customer_rep_info: Mapped[str | None] = mapped_column(String(150))
    key_discussion_summary: Mapped[str | None] = mapped_column(String(255))
    decisions_taken: Mapped[str | None] = mapped_column(String(255))
    attachment_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("attachments.attachment_id"))
    next_qbr_date: Mapped[date | None] = mapped_column(Date)
    agenda_item: Mapped[str | None] = mapped_column(String(255))
    customer_sentiment: Mapped[str | None] = mapped_column(String(150))


class QbrTalkingPoint(Base):
    __tablename__ = "qbr_talking_points"

    talk_pt_id: Mapped[str] = mapped_column(String(10), primary_key=True)
    qbr_id: Mapped[str] = mapped_column(String(20), ForeignKey("qbr.qbr_id"), nullable=False)
    talk_pt_description: Mapped[str] = mapped_column(String(255), nullable=False)
    discussed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    reason_not_discussed: Mapped[str | None] = mapped_column(String(150))


class Meeting(Base):
    __tablename__ = "meeting"

    meeting_id: Mapped[str] = mapped_column(String(20), primary_key=True, server_default=text("nextval('meeting_meeting_id_seq'::regclass)"))
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    meeting_title: Mapped[str] = mapped_column(String(255), nullable=False)
    meeting_type: Mapped[str | None] = mapped_column(String(50))
    category_id: Mapped[str | None] = mapped_column(String(50))
    priority: Mapped[str | None] = mapped_column(String(20))
    status_id: Mapped[str | None] = mapped_column(String(50))
    meeting_date: Mapped[date] = mapped_column(Date, nullable=False)
    mode: Mapped[str | None] = mapped_column(String(20))
    start_time: Mapped[datetime | None] = mapped_column(nullable=True)
    end_time: Mapped[datetime | None] = mapped_column(nullable=True)
    ramco_rep: Mapped[int | None] = mapped_column(Integer)
    ramco_rep_info: Mapped[str | None] = mapped_column(String(150))
    customer_rep: Mapped[int | None] = mapped_column(Integer)
    customer_rep_info: Mapped[str | None] = mapped_column(String(255))
    meet_agenda: Mapped[str | None] = mapped_column(String(255))
    meeting_summary: Mapped[str | None] = mapped_column(String(255))
    decisions_taken: Mapped[str | None] = mapped_column(String(255))
    outcome_notes: Mapped[str | None] = mapped_column(String(255))
    attachment_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("attachments.attachment_id"))


class MeetingParticipant(Base):
    __tablename__ = "meeting_participants"

    participant_id: Mapped[str] = mapped_column(String(10), primary_key=True)
    meeting_id: Mapped[str] = mapped_column(String(20), ForeignKey("meeting.meeting_id"), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    designation: Mapped[str | None] = mapped_column(String(100))


class StrategicPlanning(Base):
    __tablename__ = "strategic_planning"

    opportunity_id: Mapped[str] = mapped_column(String(20), primary_key=True, server_default=text("nextval('strategic_planning_opportunity_id_seq'::regclass)"))
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    opportunity_details: Mapped[str | None] = mapped_column(String(150))
    currency_id: Mapped[int | None] = mapped_column(Integer)
    value_amount: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    revenue_head_type: Mapped[str | None] = mapped_column(String(150))
    responsible_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"))
    status_id: Mapped[str | None] = mapped_column(String(50))
    probability_percent: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    expected_closure_date: Mapped[date | None] = mapped_column(Date)
    remarks: Mapped[str | None] = mapped_column(String(2000))
    last_updated_date: Mapped[datetime | None] = mapped_column(nullable=True)


class Initiative(Base):
    __tablename__ = "initiatives"

    initiative_id: Mapped[str] = mapped_column(String(20), primary_key=True, server_default=text("nextval('initiatives_initiative_id_seq'::regclass)"))
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    initiative_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category_id: Mapped[str | None] = mapped_column(String(100))
    source_id: Mapped[str | None] = mapped_column(String(100))
    business_driver: Mapped[str] = mapped_column(String(30), nullable=False)
    requested_by: Mapped[str] = mapped_column(String(150), nullable=False)
    responsibility_user: Mapped[str] = mapped_column(String(150), nullable=False)
    priority: Mapped[str | None] = mapped_column(String(20))
    status_id: Mapped[str | None] = mapped_column(String(50))
    progress_percent: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    planned_start_date: Mapped[date] = mapped_column(Date, nullable=False)
    planned_end_date: Mapped[date] = mapped_column(Date, nullable=False)
    actual_start_date: Mapped[date | None] = mapped_column(Date)
    actual_end_date: Mapped[date | None] = mapped_column(Date)
    current_rag: Mapped[str | None] = mapped_column(String(10))
    previous_rag: Mapped[str | None] = mapped_column(String(10))
    remarks: Mapped[str | None] = mapped_column(String(2000))
    progress_notes: Mapped[str | None] = mapped_column(String(2000))
    wrike_link: Mapped[str | None] = mapped_column(String(155))
    attachment_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("attachments.attachment_id"))
    is_active: Mapped[bool | None] = mapped_column(Boolean, server_default="true")
    year_end_targets: Mapped[str | None] = mapped_column(String(255))
    created_by: Mapped[str | None] = mapped_column(String(50))
    created_date: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())


class SubTask(Base):
    __tablename__ = "sub_tasks"

    subtask_id: Mapped[str] = mapped_column(String(10), primary_key=True)
    initiative_id: Mapped[str] = mapped_column(String(20), ForeignKey("initiatives.initiative_id"), nullable=False)
    subtask: Mapped[str] = mapped_column(String(255), nullable=False)
    assigned_to: Mapped[str] = mapped_column(String(150), nullable=False)
    status: Mapped[str | None] = mapped_column(String(20))
    due_date: Mapped[date | None] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(String(500))


class Risk(Base):
    __tablename__ = "risks"

    risk_id: Mapped[str] = mapped_column(String(20), primary_key=True, server_default=text("nextval('risks_risk_id_seq'::regclass)"))
    meeting_id: Mapped[str | None] = mapped_column(String(20), ForeignKey("meeting.meeting_id"))
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    risk_type: Mapped[str | None] = mapped_column(String(20))
    priority: Mapped[str | None] = mapped_column(String(10))
    risk_title: Mapped[str | None] = mapped_column(String(200))
    risk_description: Mapped[str | None] = mapped_column(String(255))
    raised_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"))
    date_identified: Mapped[datetime | None] = mapped_column(nullable=True)
    impact: Mapped[str | None] = mapped_column(String(10))
    risk_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    probability_pct: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    affect_description: Mapped[str | None] = mapped_column(String(255))
    mitigation_plan: Mapped[str | None] = mapped_column(String(200))
    contingency_plan: Mapped[str | None] = mapped_column(String(200))
    responsibility_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"))
    status_id: Mapped[str | None] = mapped_column(String(50))
    date_closed: Mapped[date | None] = mapped_column(Date)
    comments: Mapped[str | None] = mapped_column(String(255))
    is_active: Mapped[bool | None] = mapped_column(Boolean, server_default="true")


class ActionItem(Base):
    __tablename__ = "action_item"

    action_id: Mapped[str] = mapped_column(String(20), primary_key=True, server_default=text("nextval('action_item_action_id_seq'::regclass)"))
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer_master.customer_id"), nullable=False)
    source_id: Mapped[str | None] = mapped_column(String(50))
    action_title: Mapped[str] = mapped_column(String(20), nullable=False)
    responsibility: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"))
    status: Mapped[str | None] = mapped_column(String(20))
    action_description: Mapped[str] = mapped_column(String(255), nullable=False)
    priority: Mapped[str | None] = mapped_column(String(20))
    remarks: Mapped[str | None] = mapped_column(String(150))
    attachment_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("attachments.attachment_id"))
    is_active: Mapped[bool | None] = mapped_column(Boolean, server_default="true")
    created_date: Mapped[datetime | None] = mapped_column(nullable=True, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(nullable=True)
    due_date: Mapped[datetime | None] = mapped_column(nullable=True)
