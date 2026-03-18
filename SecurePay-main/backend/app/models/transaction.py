import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Boolean,
    DateTime,
    Float,
    Integer,
    Text,
    ForeignKey,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.session import Base


class Transaction(Base):
    __tablename__ = "transactions"

    # ───────── Primary Keys ─────────

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    transaction_id = Column(String(100), unique=True, nullable=False, index=True)

    # ───────── User Reference ─────────

    user_id = Column(
        String(100),
        ForeignKey("users.user_id"),
        nullable=False,
        index=True
    )

    # ───────── Transaction Details ─────────

    amount = Column(Float, nullable=False, index=True)
    txn_type = Column(String(50), nullable=False)

    merchant = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True)
    device_id = Column(String(255), nullable=True)

    # PCA features (for credit card datasets)
    pca_features = Column(JSONB, nullable=True)

    # ───────── Balance Information ─────────

    balance_before = Column(Float, default=0.0)
    balance_after = Column(Float, default=0.0)

    dest_id = Column(String(100), nullable=True)

    dest_balance_before = Column(Float, default=0.0)
    dest_balance_after = Column(Float, default=0.0)

    # ───────── Fraud Detection Results ─────────

    risk_score = Column(Float, default=0.0, index=True)
    risk_tier = Column(String(20), default="LOW", index=True)

    is_fraud = Column(Boolean, default=False, index=True)
    is_confirmed_fraud = Column(Boolean, nullable=True)

    ml_score = Column(Float, default=0.0)
    rule_score_boost = Column(Float, default=0.0)

    rules_fired = Column(JSONB, default=list)
    sub_scores = Column(JSONB, default=dict)
    top_risk_factors = Column(JSONB, default=list)

    # ───────── Workflow Status ─────────

    status = Column(
        String(50),
        default="COMPLETED"
    )  # COMPLETED | BLOCKED | REVIEWING

    reviewed_by = Column(String(100), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    review_notes = Column(Text, nullable=True)

    # ───────── Time Features ─────────

    hour = Column(Integer, default=12)

    transaction_time = Column(
        DateTime,
        default=datetime.utcnow,
        index=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    # ───────── Relationships ─────────

    user = relationship(
        "User",
        back_populates="transactions"
    )

    alert = relationship(
        "Alert",
        back_populates="transaction",
        uselist=False
    )