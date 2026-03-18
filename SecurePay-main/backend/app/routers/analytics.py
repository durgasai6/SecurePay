from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.analytics import AnalyticsDashboard
from app.services.analytics_service import analytics_service


router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=AnalyticsDashboard)
async def get_dashboard(db: AsyncSession = Depends(get_db)):

    return await analytics_service.get_dashboard(db)
