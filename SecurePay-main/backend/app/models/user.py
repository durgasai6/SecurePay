import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Float, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    # ───────── Primary Identity ─────────

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String(100), unique=True, nullable=False, index=True)

    email = Column(String(255), unique=True, nullable=True)
    full_name = Column(String(255), nullable=True)

    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)

    # ───────── Behavioral Baseline (Fraud Detection) ─────────

    avg_transaction_amount = Column(Float, default=0.0)
    max_transaction_amount = Column(Float, default=0.0)

    total_transactions = Column(Integer, default=0)
    fraud_count = Column(Integer, default=0)

    risk_score_avg = Column(Float, default=0.0)

    # ───────── Behavioral Profile ─────────

    typical_hour_start = Column(Integer, default=8)
    typical_hour_end = Column(Integer, default=22)

    # JSON arrays (better than Text)
    known_locations = Column(JSON, default=list)
    known_devices = Column(JSON, default=list)

    # ───────── Device / Transaction Behavior ─────────

    last_transaction_amount = Column(Float, default=0.0)
    last_transaction_time = Column(DateTime, nullable=True)

    last_location = Column(String(255), nullable=True)
    last_device = Column(String(255), nullable=True)

    # ───────── Audit Fields ─────────

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    # ───────── Relationships ─────────

    transactions = relationship(
        "Transaction",
        back_populates="user",
        lazy="select"
    )