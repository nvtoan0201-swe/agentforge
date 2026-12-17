"""Endpoints of `accounts` (api/openapi.yaml, tag `accounts`)."""

from typing import Annotated
from urllib.parse import urlparse
from uuid import UUID

from fastapi import APIRouter, Cookie, Depends, Response
from sqlalchemy.orm import Session

from app.modules.accounts.schemas import (
    AuthResultOut,
    BuilderProfileInput,
    BuilderProfileOut,
    ForgotPasswordInput,
    LoginInput,
    MeOut,
    RegisterInput,
    ResetPasswordInput,
    UpdateMeInput,
)
from app.modules.accounts.service import AuthService, BuilderService, UserService
from app.shared.auth import CurrentUser, CurrentUserDep, require_roles
from app.shared.config import get_settings
from app.shared.db import get_db
from app.shared.rate_limit import AUTH_PER_IP, limit_per_ip
from app.shared.schemas import DataResponse

router = APIRouter(tags=["accounts"])

REFRESH_COOKIE_NAME = "af_refresh"
REFRESH_COOKIE_PATH = "/api/v1/auth"

SessionDep = Annotated[Session, Depends(get_db, scope="function")]
BuilderDep = Annotated[CurrentUser, Depends(require_roles("BUILDER"))]
RefreshCookieDep = Annotated[str | None, Cookie(alias=REFRESH_COOKIE_NAME)]


def _is_secure_cookie() -> bool:
    settings = get_settings()
    if settings.app_env == "production":
        return True
    parsed = urlparse(settings.frontend_url)
    is_local_http = parsed.scheme == "http" and parsed.hostname in (
        "localhost",
        "127.0.0.1",
        "::1",
    )
    return not is_local_http


def _set_refresh_cookie(response: Response, raw_token: str) -> None:
    settings = get_settings()
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=raw_token,
        max_age=settings.jwt_refresh_ttl_days * 24 * 60 * 60,
        path=REFRESH_COOKIE_PATH,
        httponly=True,
        secure=_is_secure_cookie(),
        samesite="strict",
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        path=REFRESH_COOKIE_PATH,
        httponly=True,
        secure=_is_secure_cookie(),
        samesite="strict",
    )


@router.post(
    "/auth/register",
    status_code=201,
    response_model=DataResponse[AuthResultOut],
    dependencies=[Depends(limit_per_ip(AUTH_PER_IP))],
)
def register(
    body: RegisterInput,
    response: Response,
    db: SessionDep,
) -> DataResponse[AuthResultOut]:
    issued = AuthService().register(db, body)
    _set_refresh_cookie(response, issued.refresh_token)
    return DataResponse(data=issued.auth_result)


@router.post(
    "/auth/login",
    response_model=DataResponse[AuthResultOut],
    dependencies=[Depends(limit_per_ip(AUTH_PER_IP))],
)
def login(
    body: LoginInput,
    response: Response,
    db: SessionDep,
) -> DataResponse[AuthResultOut]:
    issued = AuthService().login(db, body)
    _set_refresh_cookie(response, issued.refresh_token)
    return DataResponse(data=issued.auth_result)


@router.post("/auth/refresh", response_model=DataResponse[AuthResultOut])
def refresh_token(
    response: Response,
    db: SessionDep,
    af_refresh: RefreshCookieDep = None,
) -> DataResponse[AuthResultOut]:
    issued = AuthService().refresh(db, af_refresh)
    _set_refresh_cookie(response, issued.refresh_token)
    return DataResponse(data=issued.auth_result)


@router.post("/auth/logout", status_code=204, response_class=Response)
def logout(
    db: SessionDep,
    af_refresh: RefreshCookieDep = None,
) -> Response:
    AuthService().logout(db, af_refresh)
    response = Response(status_code=204)
    _clear_refresh_cookie(response)
    return response


@router.post(
    "/auth/forgot-password",
    status_code=204,
    response_class=Response,
    dependencies=[Depends(limit_per_ip(AUTH_PER_IP))],
)
def forgot_password(body: ForgotPasswordInput, db: SessionDep) -> Response:
    AuthService().forgot_password(db, body)
    return Response(status_code=204)


@router.post("/auth/reset-password", status_code=204, response_class=Response)
def reset_password(body: ResetPasswordInput, db: SessionDep) -> Response:
    AuthService().reset_password(db, body)
    return Response(status_code=204)


@router.get("/users/me", response_model=DataResponse[MeOut])
def get_me(user: CurrentUserDep, db: SessionDep) -> DataResponse[MeOut]:
    return DataResponse(data=UserService().get_me(db, user.id))


@router.patch("/users/me", response_model=DataResponse[MeOut])
def update_me(
    body: UpdateMeInput,
    user: CurrentUserDep,
    db: SessionDep,
) -> DataResponse[MeOut]:
    return DataResponse(data=UserService().update_me(db, user.id, body))


@router.put("/builders/me/profile", response_model=DataResponse[BuilderProfileOut])
def upsert_my_builder_profile(
    body: BuilderProfileInput,
    builder: BuilderDep,
    db: SessionDep,
) -> DataResponse[BuilderProfileOut]:
    profile = BuilderService().upsert_my_profile(db, builder.id, body)
    return DataResponse(data=profile)


@router.get("/builders/{userId}", response_model=DataResponse[BuilderProfileOut])
def get_builder_profile(
    userId: UUID,  # noqa: N803  # path name from the contract
    viewer: CurrentUserDep,
    db: SessionDep,
) -> DataResponse[BuilderProfileOut]:
    profile = BuilderService().get_profile_for_viewer(db, viewer, userId)
    return DataResponse(data=profile)
