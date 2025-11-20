from app.schemas.auth import UserRegister, UserLogin, TokenResponse
from app.schemas.user import UserResponse
from app.schemas.organization import OrganizationResponse, OrganizationListResponse
from app.schemas.contact import ContactCreate, ContactUpdate, ContactResponse, ContactListResponse
from app.schemas.deal import DealCreate, DealUpdate, DealResponse, DealListResponse
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse, TaskListResponse
from app.schemas.activity import ActivityCreate, ActivityResponse, ActivityListResponse
from app.schemas.analytics import DealSummaryResponse, DealFunnelResponse

__all__ = [
    "UserRegister",
    "UserLogin",
    "TokenResponse",
    "UserResponse",
    "OrganizationResponse",
    "OrganizationListResponse",
    "ContactCreate",
    "ContactUpdate",
    "ContactResponse",
    "ContactListResponse",
    "DealCreate",
    "DealUpdate",
    "DealResponse",
    "DealListResponse",
    "TaskCreate",
    "TaskUpdate",
    "TaskResponse",
    "TaskListResponse",
    "ActivityCreate",
    "ActivityResponse",
    "ActivityListResponse",
    "DealSummaryResponse",
    "DealFunnelResponse",
]

