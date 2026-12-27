"""
RivalWatch — API Router

Mounts all API route modules.
"""

from fastapi import APIRouter

from app.api.alerts import router as alerts_router
from app.api.analytics import router as analytics_router
from app.api.chat import router as chat_router
from app.api.competitors import router as competitors_router
from app.api.snapshots import router as snapshots_router
from app.api.system import router as system_router

api_router = APIRouter(prefix="/api")

api_router.include_router(competitors_router, prefix="/competitors", tags=["Competitors"])
api_router.include_router(snapshots_router, prefix="/snapshots", tags=["Snapshots"])
api_router.include_router(alerts_router, prefix="/alerts", tags=["Alerts"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(chat_router, prefix="/chat", tags=["AI Chat"])
api_router.include_router(system_router, prefix="/system", tags=["System"])
