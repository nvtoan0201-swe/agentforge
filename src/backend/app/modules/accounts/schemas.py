"""Pydantic request and response models of `accounts`, based on `app.shared.schemas.CamelModel`."""

import re
from datetime import datetime
from typing import Annotated, Literal
from urllib.parse import urlparse
from uuid import UUID

from pydantic import AfterValidator, ConfigDict, Field, StringConstraints, model_validator

from app.shared.schemas import CamelModel

UserRole = Literal["CLIENT", "BUILDER", "ADMIN"]
RegistrableRole = Literal["CLIENT", "BUILDER"]
UserStatus = Literal["ACTIVE", "BLOCKED"]
ApprovalStatus = Literal["PENDING", "APPROVED", "REJECTED"]

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _normalize_email(value: str) -> str:
    normalized = value.strip().lower()
    if not normalized or len(normalized) > 254 or not _EMAIL_RE.fullmatch(normalized):
        raise ValueError("must be a valid email address")
    return normalized


def _validate_password(value: str) -> str:
    if len(value) < 8 or len(value) > 128:
        raise ValueError("must be between 8 and 128 characters")
    if not any(ch.isalpha() for ch in value) or not any(ch.isdigit() for ch in value):
        raise ValueError("must contain at least one letter and one digit")
    return value


def _validate_https_url(value: str | None) -> str | None:
    if value is None:
        return None
    trimmed = value.strip()
    if not trimmed:
        raise ValueError("must be an https:// URL or null")
    parsed = urlparse(trimmed)
    if parsed.scheme != "https" or not parsed.netloc or any(ch.isspace() for ch in trimmed):
        raise ValueError("must be a valid https:// URL")
    if len(trimmed) > 500:
        raise ValueError("must be at most 500 characters")
    return trimmed


EmailField = Annotated[str, AfterValidator(_normalize_email)]
PasswordField = Annotated[str, AfterValidator(_validate_password)]
DisplayNameField = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=80)
]
SkillTag = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]


class RegisterInput(CamelModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailField
    password: PasswordField
    display_name: DisplayNameField
    role: RegistrableRole


class LoginInput(CamelModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailField
    password: str = Field(min_length=1, max_length=128)


class ForgotPasswordInput(CamelModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailField


class ResetPasswordInput(CamelModel):
    model_config = ConfigDict(extra="forbid")

    token: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=512)]
    new_password: PasswordField


class UpdateMeInput(CamelModel):
    model_config = ConfigDict(extra="forbid")

    display_name: DisplayNameField | None = None
    current_password: str | None = Field(default=None, max_length=128)
    new_password: PasswordField | None = None

    @model_validator(mode="after")
    def validate_update_fields(self) -> "UpdateMeInput":
        fields = self.model_fields_set
        if not fields:
            raise ValueError("at least one field must be provided")
        if "display_name" in fields and self.display_name is None:
            raise ValueError("displayName must not be null")
        has_current = "current_password" in fields and self.current_password is not None
        has_new = "new_password" in fields and self.new_password is not None
        if ("current_password" in fields or "new_password" in fields) and not (
            has_current and has_new
        ):
            raise ValueError("currentPassword and newPassword must both be provided")
        if has_current and not self.current_password:
            raise ValueError("currentPassword must not be empty")
        return self


class PortfolioItemSchema(CamelModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    description: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
    ]
    url: Annotated[str | None, AfterValidator(_validate_https_url)] = None


class BuilderProfileInput(CamelModel):
    model_config = ConfigDict(extra="forbid")

    headline: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    bio: Annotated[str | None, StringConstraints(strip_whitespace=True, max_length=2000)] = None
    skills: list[SkillTag] = Field(min_length=1, max_length=20)
    portfolio: list[PortfolioItemSchema] = Field(max_length=10)


class UserSummaryOut(CamelModel):
    id: UUID
    display_name: str
    role: UserRole


class MeOut(CamelModel):
    id: UUID
    email: str
    display_name: str
    role: UserRole
    status: UserStatus
    builder_approval_status: ApprovalStatus | None
    created_at: datetime


class AuthResultOut(CamelModel):
    access_token: str
    expires_in: int
    user: MeOut


class PortfolioItemOut(CamelModel):
    title: str
    description: str
    url: str | None = None


class BuilderProfileOut(CamelModel):
    user: UserSummaryOut
    headline: str
    bio: str | None
    skills: list[str]
    portfolio: list[PortfolioItemOut]
    approval_status: ApprovalStatus
    rating_avg: float
    rating_count: int
    updated_at: datetime
