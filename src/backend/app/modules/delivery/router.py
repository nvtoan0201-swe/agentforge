"""Endpoints of `delivery`. Phase AF-78 adds the client and review endpoints here; the public
hosted chat (AF-79) is included from `public_router.py` and the package download (AF-81) from
`package_router.py`."""

from fastapi import APIRouter

from app.modules.delivery import package_router, public_router

router = APIRouter(tags=["delivery"])
router.include_router(public_router.router)
router.include_router(package_router.router)
