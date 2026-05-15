from app.db.session import Base  # noqa: F401 – imported for Alembic discovery

# Import all models so Base.metadata is fully populated
from app.models.admin import User, Role, Activity, UserRole, RoleActivity, UserSession  # noqa: F401
from app.models.meta import CSParameter  # noqa: F401
from app.models.customer import CustomerMaster, RoleCustomer, UserCustomer, RamcoContact, CustomerContact  # noqa: F401
from app.models.customer_profile_subscription import (  # noqa: F401
    CsatNpsSummary, BusinessOutlook, OperationalData,
    Contract, ContractPaymentHistory, ContractRenewal,
    Sow, SowPaymentHistory, ServiceCredit, RevenueBreakdown,
)
from app.models.account_management import (  # noqa: F401
    Attachment, Qbr, QbrTalkingPoint, Meeting, MeetingParticipant,
    StrategicPlanning, Initiative, SubTask, Risk, ActionItem,
)
