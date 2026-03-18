from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class AlertResponse(BaseModel):
    id: Any
    alert_id: str
    transaction_id: str
    user_id: str
    alert_type: str
    severity: str
    risk_score: float
    message: str
    rules_fired: list[str]
    top_risk_factors: list[dict[str, Any]]
    status: str
    email_sent: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AlertStatusUpdate(BaseModel):
    status: str = Field(..., description="ACKNOWLEDGED | RESOLVED | DISMISSED")
    actor: Optional[str] = None
    resolution_notes: Optional[str] = None
