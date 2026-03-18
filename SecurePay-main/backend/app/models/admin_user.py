import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer
from sqlalchemy.dialects.postgresql import UUID
from app.db.session import Base


class AdminUser(Base):
    """
    Dashboard authentication users.

    Used by:
    - Fraud analysts
    - Fraud investigators
    - System administrators
    """

    __tablename__ = "admin_users"

    # ───────── Primary Key ─────────

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    username = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    hashed_password = Column(String(255), nullable=False)

    full_name = Column(String(255), nullable=True)

    # ───────── Role Based Access ─────────

    role = Column(
        String(50),
        default="analyst",
        index=True
    )  # analyst | investigator | admin

    is_active = Column(Boolean, default=True, index=True)

    # ───────── Login Security ─────────

    last_login = Column(DateTime, nullable=True)

    failed_login_attempts = Column(Integer, default=0)
    last_failed_login = Column(DateTime, nullable=True)

    # ───────── Audit Fields ─────────

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )