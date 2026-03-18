from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime


# ─────────────────────────────────────────
# Dashboard Statistics
# ─────────────────────────────────────────

class DashboardStats(BaseModel):

    total_transactions_today: int

    fraud_detected_today: int

    fraud_rate_today: float

    total_alerts_open: int

    critical_alerts: int

    avg_risk_score: float

    total_amount_at_risk: float

    model_auc_roc: float

    model_f1_score: float


# ─────────────────────────────────────────
# Fraud Trend Chart Data
# ─────────────────────────────────────────

class FraudTrendPoint(BaseModel):

    timestamp: datetime

    total: int

    fraud: int

    fraud_rate: float


# ─────────────────────────────────────────
# Risk Tier Distribution
# ─────────────────────────────────────────

class RiskDistribution(BaseModel):

    LOW: int

    MEDIUM: int

    HIGH: int

    CRITICAL: int


# ─────────────────────────────────────────
# Risk Factor Schema
# ─────────────────────────────────────────

class RiskFactor(BaseModel):

    feature: str

    impact: float

    direction: str


# ─────────────────────────────────────────
# Recent Alert Schema (Dashboard Table)
# ─────────────────────────────────────────

class RecentAlert(BaseModel):

    alert_id: str

    transaction_id: str

    user_id: str

    severity: str

    risk_score: float

    message: str

    created_at: datetime


# ─────────────────────────────────────────
# Full Dashboard Response
# ─────────────────────────────────────────

class AnalyticsDashboard(BaseModel):

    stats: DashboardStats

    fraud_trend: List[FraudTrendPoint]

    risk_distribution: RiskDistribution

    top_risk_factors: List[RiskFactor]

    recent_alerts: List[RecentAlert]

    model_config = {
        "from_attributes": True
    }