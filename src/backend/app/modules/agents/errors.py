"""Business error codes of `agents` (api-conventions.md, Section 5.2).

Raise them as `AppError(CODE, status=..., message=...)` with the HTTP status from that table; the
functions below build the errors this module raises.
"""

from pydantic import ValidationError

from app.shared.errors import AppError, ErrorDetail

AGENT_CONFIG_INVALID = "AGENT_CONFIG_INVALID"
AGENT_DOCUMENT_LIMIT = "AGENT_DOCUMENT_LIMIT"
AGENT_DOCUMENT_NOT_READY = "AGENT_DOCUMENT_NOT_READY"
AGENT_DOCUMENT_IN_USE = "AGENT_DOCUMENT_IN_USE"
AGENT_NO_VERSION = "AGENT_NO_VERSION"
AI_KEY_MISSING = "AI_KEY_MISSING"
SKILL_NAME_TAKEN = "SKILL_NAME_TAKEN"
TEMPLATE_NAME_TAKEN = "TEMPLATE_NAME_TAKEN"
# Owned by `proposals`; the agent endpoints return it when the project's status forbids the action.
PROJECT_INVALID_STATE = "PROJECT_INVALID_STATE"


def config_invalid(details: list[ErrorDetail]) -> AppError:
    return AppError(
        AGENT_CONFIG_INVALID,
        status=400,
        message="The agent configuration is not valid. Check the highlighted fields.",
        details=details,
    )


def config_invalid_from(error: ValidationError, prefix: str) -> AppError:
    """`AGENT_CONFIG_INVALID` with one detail per Pydantic error, e.g. "config.skills[0].key"."""
    return config_invalid(
        [ErrorDetail(_field_path(prefix, err["loc"]), str(err["msg"])) for err in error.errors()]
    )


def document_limit() -> AppError:
    return AppError(
        AGENT_DOCUMENT_LIMIT,
        status=409,
        message="The project already has 20 documents. Remove one before adding another.",
    )


def document_not_ready() -> AppError:
    return AppError(
        AGENT_DOCUMENT_NOT_READY,
        status=409,
        message="Some documents are still processing or failed. Wait or remove them first.",
    )


def no_version() -> AppError:
    return AppError(
        AGENT_NO_VERSION, status=404, message="No version of this agent has been submitted yet."
    )


def ai_key_missing() -> AppError:
    return AppError(
        AI_KEY_MISSING,
        status=409,
        message="Add your AI provider key in your settings before using the preview.",
    )


def skill_name_taken() -> AppError:
    return AppError(
        SKILL_NAME_TAKEN, status=409, message="Your library already has a skill with this name."
    )


def template_name_taken() -> AppError:
    return AppError(
        TEMPLATE_NAME_TAKEN, status=409, message="A template with this name already exists."
    )


def project_invalid_state(message: str) -> AppError:
    return AppError(PROJECT_INVALID_STATE, status=409, message=message)


def _field_path(prefix: str, location: tuple[int | str, ...]) -> str:
    path = prefix
    for part in location:
        if isinstance(part, int):
            path += f"[{part}]"
        else:
            path += f".{part}" if path else str(part)
    return path or "config"
