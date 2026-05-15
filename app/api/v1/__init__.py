"""API v1 router aggregator."""
from fastapi import APIRouter

from app.api.v1 import auth, users, roles, meta, customers, customer_profile_subscription, account_management, params

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(roles.router)
api_router.include_router(meta.router)
api_router.include_router(customers.router)
api_router.include_router(customer_profile_subscription.router)
api_router.include_router(account_management.router)
api_router.include_router(params.router)
