"""Reading a JSON object out of a model reply (architecture.md, Section 5, "JSON answers").

Imports only the standard library, so the exported runner can reuse it.
"""

import json
from typing import Any

JSON_ONLY_INSTRUCTION = (
    "Reply with exactly one JSON object and nothing else: no explanation, no Markdown fences."
)
JSON_REPAIR_INSTRUCTION = (
    "Your previous reply was not a valid JSON object. "
    "Reply again with only the corrected JSON object and nothing else."
)


def extract_first_json_object(text: str) -> dict[str, Any] | None:
    """Return the first JSON object found in `text`, even when it is surrounded by other text or
    Markdown fences; return None when there is none."""
    decoder = json.JSONDecoder()
    start = text.find("{")
    while start != -1:
        try:
            value, _ = decoder.raw_decode(text, start)
        except json.JSONDecodeError:
            start = text.find("{", start + 1)
            continue
        if isinstance(value, dict):
            return value
        start = text.find("{", start + 1)
    return None
