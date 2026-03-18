from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


# ─────────────────────────────────────────
# Admin User Creation (Register Admin)
# ─────────────────────────────────────────

class AdminUserCreate(BaseModel):

    username: str = Field(..., min_length=3, max_length=100)

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
        description="Password must be at least 8 characters"
    )

    full_name: Optional[str] = None

    role: str = Field(
        default="analyst",
        description="analyst | investigator | admin"
    )


# ─────────────────────────────────────────
# Login Request
# ─────────────────────────────────────────

class LoginRequest(BaseModel):

    username: str
    password: str


# ─────────────────────────────────────────
# JWT Token Response
# ─────────────────────────────────────────

class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"

    username: str
    role: str

    expires_in: int  # seconds until expiration


# ─────────────────────────────────────────
# Admin User API Response
# ─────────────────────────────────────────

class AdminUserResponse(BaseModel):

    id: UUID

    username: str
    email: EmailStr
    full_name: Optional[str]

    role: str
    is_active: bool

    last_login: Optional[datetime]

    created_at: datetime

    model_config = {
        "from_attributes": True
    }