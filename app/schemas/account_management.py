"""Pydantic schemas — Module 3.4 (QBR, Meetings, Initiatives, Risks, Actions, Attachments)."""
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator

QbrStatus = Literal["Tentative", "Confirmed", "Completed", "Cancelled"]
MeetingType = Literal["Executive Connect", "Operational Review", "QBR", "Ad-hoc", "Training", "Escalation", "Roadmap Review"]
MeetingCategory = Literal["Customer Success", "Sales", "Support", "Implementation", "Strategy"]
Priority = Literal["High", "Medium", "Low", "Critical"]
MeetingStatus = Literal["Completed", "Cancelled", "No-show", "Tentative", "Scheduled", "Rescheduled"]
MeetingMode = Literal["Virtual", "On-Site", "Hybrid"]
OppStatus = Literal["1-Initial", "2-Discussion", "3-Negotiation", "4-Closed"]
InitiativeCategory = Literal["Training", "Upgrade", "Expansion", "Compliance", "Integration"]
InitiativeSource = Literal["Meeting", "QBR", "Strategic_Planning"]
InitiativePriority = Literal["High", "Medium", "Low"]
InitiativeStatus = Literal["Planned", "In Progress", "On Hold", "Completed"]
RagColor = Literal["Red", "Amber", "Green"]
RiskPriority = Literal["High", "Medium", "Low", "Critical"]
RiskStatus = Literal["Open", "Mitigated", "In Progress", "Accepted", "Closed", "Escalated"]
ActionStatus = Literal["Open", "In Progress", "Hold", "Closed"]
ActionSource = Literal["QBR", "Meeting", "Risk", "Strategic planning"]


# ── Attachments ───────────────────────────────────────────────────────────────

class AttachmentOut(BaseModel):
    attachment_id: int
    file_name: str | None
    file_url: str | None
    attachment_source: str | None
    created_at: datetime | None

    model_config = {"from_attributes": True}


# ── QBR ───────────────────────────────────────────────────────────────────────

class QbrCreate(BaseModel):
    quarter: str = Field(..., max_length=20)
    qbr_date: date
    status_id: str | None = Field(None, max_length=50)
    qbr_type: bool | None = None
    ramco_rep: int | None = None
    customer_rep: int | None = None
    key_discussion_summary: str | None = Field(None, max_length=255)
    decisions_taken: str | None = Field(None, max_length=255)
    next_qbr_date: date | None = None
    agenda_item: str | None = Field(None, max_length=255)
    customer_sentiment: str | None = Field(None, max_length=150)


class QbrUpdate(BaseModel):
    status_id: str | None = Field(None, max_length=50)
    key_discussion_summary: str | None = None
    decisions_taken: str | None = None
    customer_sentiment: str | None = None
    next_qbr_date: date | None = None


class QbrOut(QbrCreate):
    qbr_id: str
    customer_id: str

    model_config = {"from_attributes": True}


# ── QBR Talking Points ────────────────────────────────────────────────────────

class TalkingPointCreate(BaseModel):
    talk_pt_id: str = Field(..., max_length=10)
    talk_pt_description: str = Field(..., max_length=255)
    discussed: bool
    reason_not_discussed: str | None = Field(None, max_length=150)


class TalkingPointUpdate(BaseModel):
    discussed: bool | None = None
    reason_not_discussed: str | None = None


class TalkingPointOut(TalkingPointCreate):
    qbr_id: str

    model_config = {"from_attributes": True}


# ── Meeting ───────────────────────────────────────────────────────────────────

class MeetingCreate(BaseModel):
    meeting_title: str = Field(..., max_length=255)
    meeting_type: str | None = Field(None, max_length=50)
    category_id: str | None = Field(None, max_length=50)
    priority: Priority | None = None
    status_id: str | None = Field(None, max_length=50)
    meeting_date: date
    mode: MeetingMode | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    ramco_rep: int | None = None
    customer_rep: int | None = None
    meet_agenda: str | None = Field(None, max_length=255)

    @model_validator(mode="after")
    def time_order(self) -> "MeetingCreate":
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time.")
        return self


class MeetingUpdate(BaseModel):
    status_id: str | None = Field(None, max_length=50)
    meeting_summary: str | None = Field(None, max_length=255)
    decisions_taken: str | None = Field(None, max_length=255)
    outcome_notes: str | None = Field(None, max_length=255)
    start_time: datetime | None = None
    end_time: datetime | None = None


class MeetingOut(MeetingCreate):
    meeting_id: str
    customer_id: str

    model_config = {"from_attributes": True}


# ── Strategic Planning ────────────────────────────────────────────────────────

class StrategicPlanningCreate(BaseModel):
    opportunity_details: str | None = Field(None, max_length=150)
    currency_id: int | None = None
    value_amount: Decimal | None = None
    revenue_head_type: str | None = Field(None, max_length=150)
    responsible_user_id: int | None = None
    status_id: str | None = Field(None, max_length=50)
    probability_percent: Decimal | None = Field(None, ge=0, le=100)
    expected_closure_date: date | None = None
    remarks: str | None = Field(None, max_length=2000)


class StrategicPlanningUpdate(BaseModel):
    status_id: str | None = Field(None, max_length=50)
    probability_percent: Decimal | None = Field(None, ge=0, le=100)
    remarks: str | None = None


class StrategicPlanningOut(StrategicPlanningCreate):
    opportunity_id: str
    customer_id: str

    model_config = {"from_attributes": True}


# ── Initiative ────────────────────────────────────────────────────────────────

class InitiativeCreate(BaseModel):
    initiative_name: str = Field(..., max_length=255)
    category_id: str | None = Field(None, max_length=100)
    source_id: str | None = Field(None, max_length=100)
    business_driver: str = Field(..., max_length=30)
    requested_by: str = Field(..., max_length=150)
    responsibility_user: str = Field(..., max_length=150)
    priority: InitiativePriority | None = None
    status_id: str | None = Field(None, max_length=50)
    progress_percent: Decimal | None = Field(None, ge=0, le=100)
    planned_start_date: date
    planned_end_date: date
    current_rag: RagColor | None = None
    remarks: str | None = Field(None, max_length=2000)
    wrike_link: str | None = Field(None, max_length=155)
    year_end_targets: str | None = Field(None, max_length=255)

    @model_validator(mode="after")
    def date_order(self) -> "InitiativeCreate":
        if self.planned_end_date < self.planned_start_date:
            raise ValueError("planned_end_date must be on or after planned_start_date.")
        return self


class InitiativeUpdate(BaseModel):
    status_id: str | None = Field(None, max_length=50)
    progress_percent: Decimal | None = Field(None, ge=0, le=100)
    actual_start_date: date | None = None
    actual_end_date: date | None = None
    current_rag: RagColor | None = None
    previous_rag: RagColor | None = None
    remarks: str | None = None
    is_active: bool | None = None


class InitiativeOut(InitiativeCreate):
    initiative_id: str
    customer_id: str
    actual_start_date: date | None
    actual_end_date: date | None
    previous_rag: RagColor | None
    is_active: bool | None

    model_config = {"from_attributes": True}


# ── Risk ──────────────────────────────────────────────────────────────────────

class RiskCreate(BaseModel):
    meeting_id: str | None = None
    risk_type: str | None = Field(None, max_length=20)
    priority: RiskPriority | None = None
    risk_title: str | None = Field(None, max_length=200)
    risk_description: str | None = Field(None, max_length=255)
    date_identified: datetime | None = None
    impact: RiskPriority | None = None
    risk_score: Decimal | None = None
    probability_pct: Decimal | None = None
    affect_description: str | None = Field(None, max_length=255)
    mitigation_plan: str | None = Field(None, max_length=200)
    contingency_plan: str | None = Field(None, max_length=200)
    responsibility_user_id: int | None = None
    status_id: str | None = Field(None, max_length=50)
    comments: str | None = Field(None, max_length=255)


class RiskUpdate(BaseModel):
    status_id: str | None = Field(None, max_length=50)
    mitigation_plan: str | None = None
    date_closed: date | None = None
    comments: str | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def closed_date_required(self) -> "RiskUpdate":
        if self.status_id == "Closed" and not self.date_closed:
            raise ValueError("date_closed is required when status is Closed.")
        return self


class RiskOut(RiskCreate):
    risk_id: str
    customer_id: str
    is_active: bool | None

    model_config = {"from_attributes": True}


# ── Action Item ───────────────────────────────────────────────────────────────

class ActionItemCreate(BaseModel):
    source_id: str | None = Field(None, max_length=50)
    action_title: str = Field(..., max_length=20)
    responsibility: int | None = None
    status: str | None = Field(None, max_length=20)
    action_description: str = Field(..., max_length=255)
    priority: Priority | None = None
    remarks: str | None = Field(None, max_length=150)
    due_date: datetime | None = None


class ActionItemUpdate(BaseModel):
    status: str | None = Field(None, max_length=20)
    remarks: str | None = None
    due_date: datetime | None = None


class ActionItemOut(ActionItemCreate):
    action_id: str
    customer_id: str
    is_active: bool | None
    created_date: datetime | None

    model_config = {"from_attributes": True}


# ── Meeting Participants ───────────────────────────────────────────────────────

ParticipantType = Literal["Ramco Rep", "Customer Rep"]


class MeetingParticipantCreate(BaseModel):
    participant_id: str = Field(..., max_length=10)
    type: ParticipantType
    name: str = Field(..., max_length=150)
    designation: str | None = Field(None, max_length=100)


class MeetingParticipantUpdate(BaseModel):
    type: ParticipantType | None = None
    name: str | None = Field(None, max_length=150)
    designation: str | None = None


class MeetingParticipantOut(MeetingParticipantCreate):
    meeting_id: str

    model_config = {"from_attributes": True}


# ── Initiative Sub-Tasks ──────────────────────────────────────────────────────

SubTaskStatus = Literal["PLANNED", "INPROG", "HOLD", "COMPLETED"]


class SubTaskCreate(BaseModel):
    subtask_id: str = Field(..., max_length=10)
    subtask: str = Field(..., max_length=255)
    assigned_to: str = Field(..., max_length=150)
    status: SubTaskStatus | None = None
    due_date: date | None = None
    notes: str | None = Field(None, max_length=500)


class SubTaskUpdate(BaseModel):
    status: SubTaskStatus | None = None
    assigned_to: str | None = None
    due_date: date | None = None
    notes: str | None = None


class SubTaskOut(SubTaskCreate):
    initiative_id: str

    model_config = {"from_attributes": True}
