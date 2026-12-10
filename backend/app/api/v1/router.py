from fastapi import APIRouter
from app.api.v1 import (
    admin,
    auth,
    batch,
    business_value,
    capacity,
    dashboard,
    impact,
    incidents,
    ingestion,
    intelligence,
    knowledge,
    modernization,
    reports,
)

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(admin.router)
api_router.include_router(dashboard.router)
api_router.include_router(intelligence.router)
api_router.include_router(batch.router)
api_router.include_router(incidents.router)
api_router.include_router(capacity.router)
api_router.include_router(business_value.router)
api_router.include_router(modernization.router)
api_router.include_router(knowledge.router)
api_router.include_router(reports.router)
api_router.include_router(ingestion.router)
api_router.include_router(impact.router)
