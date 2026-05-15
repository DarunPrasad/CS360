"""Account Management router — QBR, Meetings, Initiatives, Risks, Action Items, Attachments."""
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import get_current_active_user, require_roles
from app.models.admin import User
from app.models.account_management import (
    Attachment, Qbr, QbrTalkingPoint, Meeting, MeetingParticipant,
    StrategicPlanning, Initiative, SubTask, Risk, ActionItem,
)
from app.schemas.account_management import (
    QbrCreate, QbrUpdate, QbrOut,
    TalkingPointCreate, TalkingPointUpdate, TalkingPointOut,
    MeetingCreate, MeetingUpdate, MeetingOut,
    MeetingParticipantCreate, MeetingParticipantUpdate, MeetingParticipantOut,
    StrategicPlanningCreate, StrategicPlanningUpdate, StrategicPlanningOut,
    InitiativeCreate, InitiativeUpdate, InitiativeOut,
    SubTaskCreate, SubTaskUpdate, SubTaskOut,
    RiskCreate, RiskUpdate, RiskOut,
    ActionItemCreate, ActionItemUpdate, ActionItemOut,
    AttachmentOut,
)
from app.schemas.common import PaginatedResponse, MessageResponse

router = APIRouter(tags=["Account Management"])
# ===== AUTHENTICATION DISABLED FOR TESTING =====
# Auth = Depends(get_current_active_user)
# CSMOrAdmin = require_roles("Admin", "CSM")
# AdminOnly = require_roles("Admin")

_PREFIX = "/customers/{customer_id}"


async def _get_or_404(db: AsyncSession, model, pk_col, pk_val, name: str):
    result = await db.execute(select(model).where(pk_col == pk_val))
    obj = result.scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{name} not found.")
    return obj


# ── Attachments ───────────────────────────────────────────────────────────────

@router.post("/attachments", response_model=AttachmentOut, status_code=status.HTTP_201_CREATED)
async def upload_attachment(
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...),
    attachment_source: str = Form(...),
    att_source_id: int | None = Form(None),
):
    ALLOWED_TYPES = {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                     "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                     "image/png", "image/jpeg"}
    MAX_SIZE = 20 * 1024 * 1024  # 20 MB

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File type not allowed.")

    contents = await file.read()
    if len(contents) > MAX_SIZE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File exceeds 20 MB limit.")

    # In production: upload `contents` to S3/GCS and get back a secure URL
    file_url = f"/uploads/{file.filename}"  # placeholder — replace with object storage URL

    obj = Attachment(
        attachment_source=attachment_source,
        att_source_id=att_source_id,
        file_name=file.filename,
        file_url=file_url,
        uploaded_by=0,
    )
    db.add(obj)
    await db.flush()
    return obj


@router.get("/attachments/{attachment_id}", response_model=AttachmentOut)
async def get_attachment(attachment_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    return await _get_or_404(db, Attachment, Attachment.attachment_id, attachment_id, "Attachment")


@router.delete("/attachments/{attachment_id}", response_model=MessageResponse)
async def delete_attachment(attachment_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Attachment, Attachment.attachment_id, attachment_id, "Attachment")
    await db.delete(obj)
    return MessageResponse(message="Attachment deleted.")


# ── QBR ───────────────────────────────────────────────────────────────────────

@router.get(_PREFIX + "/qbr", response_model=PaginatedResponse[QbrOut])
async def get_qbrs(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)], page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), quarter: str | None = None, qbr_status: str | None = Query(None, alias="status_id")):
    q = select(Qbr).where(Qbr.customer_id == customer_id)
    if quarter:
        q = q.where(Qbr.quarter == quarter)
    if qbr_status:
        q = q.where(Qbr.status_id == qbr_status)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post(_PREFIX + "/qbr", response_model=QbrOut, status_code=status.HTTP_201_CREATED)
async def add_qbr(customer_id: str, data: QbrCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = Qbr(customer_id=customer_id, **data.model_dump())
    db.add(obj)
    await db.flush()
    return obj


@router.get(_PREFIX + "/qbr/{qbr_id}", response_model=QbrOut)
async def get_qbr(customer_id: str, qbr_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    return await _get_or_404(db, Qbr, Qbr.qbr_id, qbr_id, "QBR")


@router.put(_PREFIX + "/qbr/{qbr_id}", response_model=QbrOut)
async def update_qbr(customer_id: str, qbr_id: str, data: QbrUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Qbr, Qbr.qbr_id, qbr_id, "QBR")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete(_PREFIX + "/qbr/{qbr_id}", response_model=MessageResponse)
async def delete_qbr(customer_id: str, qbr_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Qbr, Qbr.qbr_id, qbr_id, "QBR")
    await db.delete(obj)
    return MessageResponse(message="QBR cancelled.")


# ── QBR Talking Points ────────────────────────────────────────────────────────

@router.get(_PREFIX + "/qbr/{qbr_id}/talking-points", response_model=list[TalkingPointOut])
async def get_talking_points(customer_id: str, qbr_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(QbrTalkingPoint).where(QbrTalkingPoint.qbr_id == qbr_id))
    return result.scalars().all()


@router.post(_PREFIX + "/qbr/{qbr_id}/talking-points", response_model=TalkingPointOut, status_code=status.HTTP_201_CREATED)
async def add_talking_point(customer_id: str, qbr_id: str, data: TalkingPointCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = QbrTalkingPoint(qbr_id=qbr_id, **data.model_dump())
    db.add(obj)
    await db.flush()
    return obj


@router.put(_PREFIX + "/qbr/{qbr_id}/talking-points/{talk_pt_id}", response_model=TalkingPointOut)
async def update_talking_point(customer_id: str, qbr_id: str, talk_pt_id: str, data: TalkingPointUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, QbrTalkingPoint, QbrTalkingPoint.talk_pt_id, talk_pt_id, "Talking Point")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete(_PREFIX + "/qbr/{qbr_id}/talking-points/{talk_pt_id}", response_model=MessageResponse)
async def delete_talking_point(customer_id: str, qbr_id: str, talk_pt_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, QbrTalkingPoint, QbrTalkingPoint.talk_pt_id, talk_pt_id, "Talking Point")
    await db.delete(obj)
    return MessageResponse(message="Talking point deleted.")



@router.get(_PREFIX + "/meetings", response_model=PaginatedResponse[MeetingOut])
async def get_meetings(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)], page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), meeting_status: str | None = Query(None, alias="status_id"), meeting_type: str | None = None, category_id: str | None = None, from_date: str | None = None, to_date: str | None = None):
    q = select(Meeting).where(Meeting.customer_id == customer_id)
    if meeting_status:
        q = q.where(Meeting.status_id == meeting_status)
    if meeting_type:
        q = q.where(Meeting.meeting_type == meeting_type)
    if category_id:
        q = q.where(Meeting.category_id == category_id)
    if from_date:
        q = q.where(Meeting.meeting_date >= from_date)
    if to_date:
        q = q.where(Meeting.meeting_date <= to_date)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post(_PREFIX + "/meetings", response_model=MeetingOut, status_code=status.HTTP_201_CREATED)
async def add_meeting(customer_id: str, data: MeetingCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = Meeting(customer_id=customer_id, **data.model_dump())
    db.add(obj)
    await db.flush()
    return obj


@router.get(_PREFIX + "/meetings/{meeting_id}", response_model=MeetingOut)
async def get_meeting(customer_id: str, meeting_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    return await _get_or_404(db, Meeting, Meeting.meeting_id, meeting_id, "Meeting")


@router.put(_PREFIX + "/meetings/{meeting_id}", response_model=MeetingOut)
async def update_meeting(customer_id: str, meeting_id: str, data: MeetingUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Meeting, Meeting.meeting_id, meeting_id, "Meeting")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete(_PREFIX + "/meetings/{meeting_id}", response_model=MessageResponse)
async def delete_meeting(customer_id: str, meeting_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Meeting, Meeting.meeting_id, meeting_id, "Meeting")
    await db.delete(obj)
    return MessageResponse(message="Meeting cancelled.")


# ── Strategic Planning ────────────────────────────────────────────────────────

@router.get(_PREFIX + "/strategic-planning", response_model=PaginatedResponse[StrategicPlanningOut])
async def get_opportunities(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)], page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), opp_status: str | None = Query(None, alias="status_id")):
    q = select(StrategicPlanning).where(StrategicPlanning.customer_id == customer_id)
    if opp_status:
        q = q.where(StrategicPlanning.status_id == opp_status)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post(_PREFIX + "/strategic-planning", response_model=StrategicPlanningOut, status_code=status.HTTP_201_CREATED)
async def add_opportunity(customer_id: str, data: StrategicPlanningCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = StrategicPlanning(customer_id=customer_id, **data.model_dump())
    db.add(obj)
    await db.flush()
    return obj


@router.get(_PREFIX + "/strategic-planning/{opportunity_id}", response_model=StrategicPlanningOut)
async def get_opportunity(customer_id: str, opportunity_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    return await _get_or_404(db, StrategicPlanning, StrategicPlanning.opportunity_id, opportunity_id, "Opportunity")


@router.put(_PREFIX + "/strategic-planning/{opportunity_id}", response_model=StrategicPlanningOut)
async def update_opportunity(customer_id: str, opportunity_id: str, data: StrategicPlanningUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, StrategicPlanning, StrategicPlanning.opportunity_id, opportunity_id, "Opportunity")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete(_PREFIX + "/strategic-planning/{opportunity_id}", response_model=MessageResponse)
async def delete_opportunity(customer_id: str, opportunity_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, StrategicPlanning, StrategicPlanning.opportunity_id, opportunity_id, "Opportunity")
    await db.delete(obj)
    return MessageResponse(message="Opportunity deleted.")


# ── Initiatives ───────────────────────────────────────────────────────────────

@router.get(_PREFIX + "/initiatives", response_model=PaginatedResponse[InitiativeOut])
async def get_initiatives(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)], page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), initiative_status: str | None = Query(None, alias="status_id"), category: str | None = Query(None, alias="category_id"), is_active: bool | None = None):
    q = select(Initiative).where(Initiative.customer_id == customer_id)
    if initiative_status:
        q = q.where(Initiative.status_id == initiative_status)
    if category:
        q = q.where(Initiative.category_id == category)
    if is_active is not None:
        q = q.where(Initiative.is_active == is_active)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post(_PREFIX + "/initiatives", response_model=InitiativeOut, status_code=status.HTTP_201_CREATED)
async def add_initiative(customer_id: str, data: InitiativeCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = Initiative(customer_id=customer_id, created_by="system", **data.model_dump())
    db.add(obj)
    await db.flush()
    return obj


@router.get(_PREFIX + "/initiatives/{initiative_id}", response_model=InitiativeOut)
async def get_initiative(customer_id: str, initiative_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    return await _get_or_404(db, Initiative, Initiative.initiative_id, initiative_id, "Initiative")


@router.put(_PREFIX + "/initiatives/{initiative_id}", response_model=InitiativeOut)
async def update_initiative(customer_id: str, initiative_id: str, data: InitiativeUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Initiative, Initiative.initiative_id, initiative_id, "Initiative")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete(_PREFIX + "/initiatives/{initiative_id}", response_model=MessageResponse)
async def delete_initiative(customer_id: str, initiative_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Initiative, Initiative.initiative_id, initiative_id, "Initiative")
    obj.is_active = False
    return MessageResponse(message="Initiative deactivated.")


# ── Risks ─────────────────────────────────────────────────────────────────────

@router.get(_PREFIX + "/risks", response_model=PaginatedResponse[RiskOut])
async def get_risks(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)], page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), meeting_id: int | None = None, risk_status: str | None = Query(None, alias="status_id"), priority: str | None = None, is_active: bool | None = None):
    q = select(Risk).where(Risk.customer_id == customer_id)
    if meeting_id:
        q = q.where(Risk.meeting_id == meeting_id)  # DB column is meeting_id
    if risk_status:
        q = q.where(Risk.status_id == risk_status)
    if priority:
        q = q.where(Risk.priority == priority)
    if is_active is not None:
        q = q.where(Risk.is_active == is_active)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post(_PREFIX + "/risks", response_model=RiskOut, status_code=status.HTTP_201_CREATED)
async def add_risk(customer_id: str, data: RiskCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = Risk(customer_id=customer_id, **data.model_dump())
    db.add(obj)
    await db.flush()
    return obj


@router.get(_PREFIX + "/risks/{risk_id}", response_model=RiskOut)
async def get_risk(customer_id: str, risk_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    return await _get_or_404(db, Risk, Risk.risk_id, risk_id, "Risk")


@router.put(_PREFIX + "/risks/{risk_id}", response_model=RiskOut)
async def update_risk(customer_id: str, risk_id: str, data: RiskUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Risk, Risk.risk_id, risk_id, "Risk")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete(_PREFIX + "/risks/{risk_id}", response_model=MessageResponse)
async def delete_risk(customer_id: str, risk_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, Risk, Risk.risk_id, risk_id, "Risk")
    obj.is_active = False
    return MessageResponse(message="Risk deactivated.")


# ── Action Items ──────────────────────────────────────────────────────────────

@router.get(_PREFIX + "/action-items", response_model=PaginatedResponse[ActionItemOut])
async def get_action_items(customer_id: str, db: Annotated[AsyncSession, Depends(get_db)], page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), source_id: str | None = None, action_status: str | None = Query(None, alias="status"), is_active: bool | None = None):
    q = select(ActionItem).where(ActionItem.customer_id == customer_id)
    if source_id:
        q = q.where(ActionItem.source_id == source_id)
    if action_status:
        q = q.where(ActionItem.status == action_status)
    if is_active is not None:
        q = q.where(ActionItem.is_active == is_active)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    items = (await db.execute(q.offset((page - 1) * size).limit(size))).scalars().all()
    return PaginatedResponse(items=items, total=total, page=page, size=size)


@router.post(_PREFIX + "/action-items", response_model=ActionItemOut, status_code=status.HTTP_201_CREATED)
async def add_action_item(customer_id: str, data: ActionItemCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = ActionItem(customer_id=customer_id, **data.model_dump())
    db.add(obj)
    await db.flush()
    return obj


@router.get(_PREFIX + "/action-items/{action_id}", response_model=ActionItemOut)
async def get_action_item(customer_id: str, action_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    return await _get_or_404(db, ActionItem, ActionItem.action_id, action_id, "Action Item")


@router.put(_PREFIX + "/action-items/{action_id}", response_model=ActionItemOut)
async def update_action_item(customer_id: str, action_id: str, data: ActionItemUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, ActionItem, ActionItem.action_id, action_id, "Action Item")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete(_PREFIX + "/action-items/{action_id}", response_model=MessageResponse)
async def delete_action_item(customer_id: str, action_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, ActionItem, ActionItem.action_id, action_id, "Action Item")
    obj.is_active = False
    return MessageResponse(message="Action item deactivated.")


# ── Meeting Participants ───────────────────────────────────────────────────────

@router.get(_PREFIX + "/meetings/{meeting_id}/participants", response_model=list[MeetingParticipantOut])
async def get_participants(customer_id: str, meeting_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(MeetingParticipant).where(MeetingParticipant.meeting_id == meeting_id))
    return result.scalars().all()


@router.post(_PREFIX + "/meetings/{meeting_id}/participants", response_model=MeetingParticipantOut, status_code=status.HTTP_201_CREATED)
async def add_participant(customer_id: str, meeting_id: str, data: MeetingParticipantCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = MeetingParticipant(meeting_id=meeting_id, **data.model_dump())
    db.add(obj)
    await db.flush()
    return obj


@router.put(_PREFIX + "/meetings/{meeting_id}/participants/{participant_id}", response_model=MeetingParticipantOut)
async def update_participant(customer_id: str, meeting_id: str, participant_id: str, data: MeetingParticipantUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, MeetingParticipant, MeetingParticipant.participant_id, participant_id, "Participant")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete(_PREFIX + "/meetings/{meeting_id}/participants/{participant_id}", response_model=MessageResponse)
async def remove_participant(customer_id: str, meeting_id: str, participant_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, MeetingParticipant, MeetingParticipant.participant_id, participant_id, "Participant")
    await db.delete(obj)
    return MessageResponse(message="Participant removed.")


# ── Initiative Sub-Tasks ──────────────────────────────────────────────────────

@router.get(_PREFIX + "/initiatives/{initiative_id}/sub-tasks", response_model=list[SubTaskOut])
async def get_subtasks(customer_id: str, initiative_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(SubTask).where(SubTask.initiative_id == initiative_id))
    return result.scalars().all()


@router.post(_PREFIX + "/initiatives/{initiative_id}/sub-tasks", response_model=SubTaskOut, status_code=status.HTTP_201_CREATED)
async def add_subtask(customer_id: str, initiative_id: str, data: SubTaskCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = SubTask(initiative_id=initiative_id, **data.model_dump())
    db.add(obj)
    await db.flush()
    return obj


@router.put(_PREFIX + "/initiatives/{initiative_id}/sub-tasks/{subtask_id}", response_model=SubTaskOut)
async def update_subtask(customer_id: str, initiative_id: str, subtask_id: str, data: SubTaskUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, SubTask, SubTask.subtask_id, subtask_id, "Sub-task")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return obj


@router.delete(_PREFIX + "/initiatives/{initiative_id}/sub-tasks/{subtask_id}", response_model=MessageResponse)
async def delete_subtask(customer_id: str, initiative_id: str, subtask_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    obj = await _get_or_404(db, SubTask, SubTask.subtask_id, subtask_id, "Sub-task")
    await db.delete(obj)
    return MessageResponse(message="Sub-task deleted.")
