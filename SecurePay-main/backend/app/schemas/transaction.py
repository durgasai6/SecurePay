from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


# ─────────────────────────────────────────
# Create Transaction (API Input)
# ─────────────────────────────────────────

class TransactionCreate(BaseModel):

    transaction_id: str
    user_id: str

    amount: float = Field(..., gt=0)

    txn_type: str = Field(
        default="PAYMENT",
        description="PAYMENT | TRANSFER | CASH_OUT | CASH_IN"
    )

    merchant: Optional[str] = None
    location: Optional[str] = None
    device_id: Optional[str] = None

    balance_before: float = 0.0
    balance_after: float = 0.0

    dest_id: Optional[str] = None
    dest_balance_before: float = 0.0
    dest_balance_after: float = 0.0

    hour: int = Field(default=12, ge=0, le=23)

    # PCA features from credit card dataset (V1-V28)
    pca_features: Optional[Dict[str, float]] = None


# ─────────────────────────────────────────
# Transaction Response (API Output)
# ─────────────────────────────────────────

class TransactionResponse(BaseModel):

    id: UUID
    transaction_id: str
    user_id: str

    amount: float
    txn_type: str

    merchant: Optional[str]
    location: Optional[str]

    risk_score: float
    risk_tier: str

    is_fraud: bool
    is_confirmed_fraud: Optional[bool] = None

    ml_score: float
    rule_score_boost: float

    rules_fired: List[str]
    top_risk_factors: List[Dict[str, Any]]

    sub_scores: Dict[str, float]

    status: str

    hour: int

    transaction_time: datetime
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────
# Paginated Transaction List
# ─────────────────────────────────────────

class TransactionListResponse(BaseModel):

    total: int
    page: int
    page_size: int

    transactions: List[TransactionResponse]