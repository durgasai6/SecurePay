import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Boolean,
    DateTime,
    Float,
    Text,
    ForeignKey,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.session import Base


class Alert(Base):
    __tablename__ = "alerts"

    # ───────── Primary Key ─────────

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    alert_id = Column(String(100), unique=True, nullable=False, index=True)

    # ───────── Linked Transaction ─────────

    transaction_id = Column(
        String(100),
        ForeignKey("transactions.transaction_id"),
        nullable=False,
        index=True
    )

    user_id = Column(String(100), nullable=False, index=True)

    # ───────── Alert Details ─────────

    alert_type = Column(String(100), nullable=False)
    severity = Column(
        String(20),
        nullable=False,
        index=True
    )  # LOW | MEDIUM | HIGH | CRITICAL

    risk_score = Column(Float, nullable=False, index=True)

    message = Column(Text, nullable=False)

    rules_fired = Column(JSONB, default=list)
    top_risk_factors = Column(JSONB, default=list)

    # ───────── Workflow Status ─────────

    status = Column(
        String(50),
        default="OPEN",
        index=True
    )  # OPEN | ACKNOWLEDGED | RESOLVED | DISMISSED

    acknowledged_by = Column(String(100), nullable=True)
    acknowledged_at = Column(DateTime, nullable=True)

    resolved_by = Column(String(100), nullable=True)
    resolved_at = Column(DateTime, nullable=True)

    resolution_notes = Column(Text, nullable=True)

    # ───────── Notification ─────────

    email_sent = Column(Boolean, default=False)
    email_sent_at = Column(DateTime, nullable=True)

    # ───────── Audit Fields ─────────

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        index=True
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    # ───────── Relationships ─────────

    transaction = relationship(
        "Transaction",
        back_populates="alert"
    )