from fastapi import APIRouter

from app.api.v1 import auth, organizations, contacts, deals, tasks, activities, analytics

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(organizations.router)
api_router.include_router(contacts.router)
api_router.include_router(deals.router)
api_router.include_router(tasks.router)
api_router.include_router(activities.router)
api_router.include_router(analytics.router)

