"""Seed data of `agents` (data-model.md, Section 6).

Two templates; a draft agent for the `IN_PROGRESS` project; and for the `APPROVED` project an
`APPROVED` version with one `READY` document whose chunks are embedded with the real `Embedder`
(the model is downloaded on the first run). IDs are deterministic UUIDv5 values; the project IDs
use the keys documented for the `proposals` seed.
"""

import hashlib
from datetime import UTC, datetime
from uuid import NAMESPACE_URL, UUID, uuid5

from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_ADMIN_ID
from app.modules.agents import documents, repository
from app.modules.agents.config_schema import AgentConfig
from app.modules.agents.models import (
    Agent,
    AgentTemplate,
    AgentVersion,
    Document,
    DocumentChunk,
)
from app.modules.proposals.service import ProjectService
from app.shared.ai import Embedder, get_embedder
from app.shared.storage import get_storage

PROJECT_IN_PROGRESS_ID = uuid5(NAMESPACE_URL, "agentforge:project:client2-builder1")
PROJECT_APPROVED_ID = uuid5(NAMESPACE_URL, "agentforge:project:client1-builder2")

TEMPLATE_FAQ_ID = uuid5(NAMESPACE_URL, "agentforge:template:faq-assistant")
TEMPLATE_SUPPORT_ID = uuid5(NAMESPACE_URL, "agentforge:template:customer-support-agent")
AGENT_IN_PROGRESS_ID = uuid5(NAMESPACE_URL, "agentforge:agent:client2-builder1")
AGENT_APPROVED_ID = uuid5(NAMESPACE_URL, "agentforge:agent:client1-builder2")
VERSION_APPROVED_ID = uuid5(NAMESPACE_URL, "agentforge:agent-version:client1-builder2:1")
DOCUMENT_APPROVED_ID = uuid5(NAMESPACE_URL, "agentforge:document:client1-builder2:bakery-faq")

FAQ_TEMPLATE = AgentConfig.model_validate(
    {
        "name": "FAQ Assistant",
        "description": "Answers frequently asked questions from the business's documents.",
        "instructions": (
            "You are a friendly assistant for a small business. Answer customers' questions "
            "briefly and politely, using only the business's documents."
        ),
        "sampleAnswers": [
            {
                "question": "When are you open?",
                "answer": "Please check our opening hours in the documents I was given.",
            }
        ],
        "handoffRules": [
            {
                "key": "complaint",
                "condition": "The customer is unhappy or wants to make a complaint.",
                "message": "I am sorry to hear that. A member of our team will contact you soon.",
            }
        ],
    }
)

SUPPORT_TEMPLATE = AgentConfig.model_validate(
    {
        "name": "Customer Support Agent",
        "description": "Answers support questions, checks orders and hands over to a person.",
        "instructions": (
            "You help customers with orders, delivery and returns. Be precise and ask for the "
            "order number when it is needed."
        ),
        "handoffRules": [
            {
                "key": "refund",
                "condition": "The customer asks for a refund.",
                "message": "A support agent will review your refund request and reply by email.",
            }
        ],
        "apiActions": [
            {
                "key": "order-status",
                "name": "Check order status",
                "description": "Use when the customer asks where their order is.",
                "method": "GET",
                "url": "https://api.example.com/orders/status",
                "parameters": [
                    {
                        "name": "orderNumber",
                        "type": "string",
                        "description": "The order number, for example A-1001",
                        "required": True,
                    }
                ],
                "mockResponse": {"status": "SHIPPED", "expectedDelivery": "2026-11-10"},
            }
        ],
    }
)

BAKERY_FAQ_FILE_NAME = "bakery-faq.md"
BAKERY_FAQ = """# Sunrise Bakery FAQ

Opening hours: we are open from 7:00 to 19:00, Monday to Saturday, and closed on Sunday.

Prices: a birthday cake for 8 people costs $35. Cupcakes cost $3 each.

Delivery: we deliver within 5 km of the shop for $4. Orders must be placed one day ahead.

Giờ mở cửa: tiệm mở cửa từ 7 giờ đến 19 giờ, thứ Hai đến thứ Bảy, nghỉ Chủ nhật.
"""


def seed(db: Session, embedder: Embedder | None = None) -> None:
    """Create the module's seed rows. Must be idempotent."""
    _add_template(db, TEMPLATE_FAQ_ID, FAQ_TEMPLATE)
    _add_template(db, TEMPLATE_SUPPORT_ID, SUPPORT_TEMPLATE)
    db.flush()
    if repository.get_agent(db, PROJECT_IN_PROGRESS_ID) is None:
        draft = FAQ_TEMPLATE.model_copy(update={"name": "Dental clinic assistant"})
        db.add(
            Agent(
                id=AGENT_IN_PROGRESS_ID,
                project_id=PROJECT_IN_PROGRESS_ID,
                template_id=TEMPLATE_FAQ_ID,
                draft_config=draft.to_json(),
            )
        )
    if repository.get_agent(db, PROJECT_APPROVED_ID) is None:
        _seed_approved_agent(db, embedder or get_embedder())
    db.flush()


def _add_template(db: Session, template_id: UUID, config: AgentConfig) -> None:
    if repository.get_template(db, template_id) is None:
        db.add(
            AgentTemplate(
                id=template_id,
                name=config.name,
                description=config.description,
                config=config.to_json(),
                created_by=STUB_ADMIN_ID,
            )
        )


def _seed_approved_agent(db: Session, embedder: Embedder) -> None:
    builder_id = ProjectService().get_project(db, PROJECT_APPROVED_ID).builder_id
    _seed_document(db, builder_id, embedder)
    config = FAQ_TEMPLATE.model_copy(
        update={"name": "Sunrise Bakery assistant", "document_ids": [DOCUMENT_APPROVED_ID]}
    ).to_json()
    db.add(
        Agent(
            id=AGENT_APPROVED_ID,
            project_id=PROJECT_APPROVED_ID,
            template_id=TEMPLATE_FAQ_ID,
            draft_config=config,
            latest_version_no=1,
        )
    )
    db.flush()
    db.add(
        AgentVersion(
            id=VERSION_APPROVED_ID,
            agent_id=AGENT_APPROVED_ID,
            version_no=1,
            config=config,
            status="APPROVED",
            submitted_at=datetime.now(UTC),
        )
    )


def _seed_document(db: Session, builder_id: UUID, embedder: Embedder) -> None:
    content = BAKERY_FAQ.encode()
    storage_key = f"projects/{PROJECT_APPROVED_ID}/{DOCUMENT_APPROVED_ID}.md"
    get_storage().save(storage_key, content)
    db.add(
        Document(
            id=DOCUMENT_APPROVED_ID,
            project_id=PROJECT_APPROVED_ID,
            uploaded_by=builder_id,
            file_name=BAKERY_FAQ_FILE_NAME,
            content_type=documents.MARKDOWN,
            size_bytes=len(content),
            sha256=hashlib.sha256(content).hexdigest(),
            storage_key=storage_key,
            status="READY",
        )
    )
    db.flush()
    texts = documents.split_into_chunks(BAKERY_FAQ)
    db.add_all(_chunks(texts, embedder.embed(texts)))


def _chunks(texts: list[str], vectors: list[list[float]]) -> list[DocumentChunk]:
    return [
        DocumentChunk(
            document_id=DOCUMENT_APPROVED_ID, chunk_index=index, content=text, embedding=vector
        )
        for index, (text, vector) in enumerate(zip(texts, vectors, strict=True))
    ]
