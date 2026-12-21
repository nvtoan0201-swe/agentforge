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
    Markdown fences; return None when there is none.

    An inner object of a broken object is never returned: a reply that only lost its final brace
    gives None, so the caller asks the model to repair it.
    """
    decoder = json.JSONDecoder()
    start = text.find("{")
    while start != -1:
        try:
            value, _ = decoder.raw_decode(text, start)
        except json.JSONDecodeError:
            start = text.find("{", _end_of_braces(text, start))
            continue
        if isinstance(value, dict):
            return value
        start = text.find("{", start + 1)
    return None


def _end_of_braces(text: str, start: int) -> int:
    """Index just after the `}` that closes the `{` at `start`, or len(text) when none does.
    Braces inside JSON strings are ignored."""
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return index + 1
    return len(text)
