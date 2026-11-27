"""Creates the FastAPI application and registers every module.

Each module is registered with one line in MODULES; a feature only adds endpoints to its own
`router.py` and handlers to its own `events.py` (conventions.md, Section 6.1).
"""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from types import ModuleType

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool

from app.modules.accounts import events as accounts_events
from app.modules.accounts import router as accounts_router
from app.modules.admin import events as admin_events
from app.modules.admin import router as admin_router
from app.modules.agents import events as agents_events
from app.modules.agents import router as agents_router
from app.modules.agents.document_service import documents_left_processing, resume_processing
from app.modules.delivery import events as delivery_events
from app.modules.delivery import router as delivery_router
from app.modules.proposals import events as proposals_events
from app.modules.proposals import router as proposals_router
from app.modules.requests import events as requests_events
from app.modules.requests import router as requests_router
from app.modules.testchat import events as testchat_events
from app.modules.testchat import router as testchat_router
from app.modules.wallet import events as wallet_events
from app.modules.wallet import router as wallet_router
from app.shared.config import get_settings
from app.shared.errors import register_error_handlers
from app.shared.logging import TraceIdMiddleware, configure_logging

API_PREFIX = "/api/v1"

MODULES: tuple[tuple[ModuleType, ModuleType], ...] = (
    (accounts_router, accounts_events),
    (requests_router, requests_events),
    (proposals_router, proposals_events),
    (agents_router, agents_events),
    (testchat_router, testchat_events),
    (wallet_router, wallet_events),
    (delivery_router, delivery_events),
    (admin_router, admin_events),
)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # Only the IDs are read before serving; embedding them runs in the background afterwards.
    left = await run_in_threadpool(documents_left_processing)
    resumed = asyncio.create_task(run_in_threadpool(resume_processing, left)) if left else None
    yield
    if resumed is not None:
        await resumed


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)
    app = FastAPI(title="AgentForge API", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_url],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Trace-Id", "Retry-After", "Content-Disposition"],
    )
    app.add_middleware(TraceIdMiddleware)
    register_error_handlers(app)
    for router_module, events_module in MODULES:
        app.include_router(router_module.router, prefix=API_PREFIX)
        events_module.register_handlers()
    return app


app = create_app()
