from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Alert
from app.schemas.alert import AlertResponse, AlertStatusUpdate

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("/", response_model=list[AlertResponse])
async def get_alerts(db: AsyncSession = Depends(get_db)):

    result = await db.execute(
        select(Alert).order_by(desc(Alert.created_at))
    )

    return result.scalars().all()


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: str, db: AsyncSession = Depends(get_db)):

    result = await db.execute(
        select(Alert).where(Alert.alert_id == alert_id)
    )
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return alert


@router.patch("/{alert_id}", response_model=AlertResponse)
async def update_alert_status(
    alert_id: str,
    payload: AlertStatusUpdate,
    db: AsyncSession = Depends(get_db),
):

    result = await db.execute(
        select(Alert).where(Alert.alert_id == alert_id)
    )
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    status = payload.status.upper()
    if status not in {"ACKNOWLEDGED", "RESOLVED", "DISMISSED"}:
        raise HTTPException(status_code=400, detail="Invalid alert status")

    alert.status = status
    alert.updated_at = datetime.utcnow()

    if status == "ACKNOWLEDGED":
        alert.acknowledged_by = payload.actor
        alert.acknowledged_at = datetime.utcnow()
    else:
        alert.resolved_by = payload.actor
        alert.resolved_at = datetime.utcnow()
        alert.resolution_notes = payload.resolution_notes

    await db.flush()

    return alert
