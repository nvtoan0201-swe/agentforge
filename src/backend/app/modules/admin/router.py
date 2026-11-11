"""Endpoints of `admin`: users and builders (`users_router`), reports and transactions
(`reports_router`). `app.main` registers the combined `router`."""

from fastapi import APIRouter

from app.modules.admin.reports_router import router as reports_router
from app.modules.admin.users_router import router as users_router

router = APIRouter()
router.include_router(users_router)
router.include_router(reports_router)
