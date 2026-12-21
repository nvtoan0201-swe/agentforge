import pytest

from app.shared.ai.json_output import extract_first_json_object


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('{"skillKey": null}', {"skillKey": None}),
        (
            'Sure! Here it is:\n```json\n{"type": "answer", "answer": "Hi"}\n```',
            {
                "type": "answer",
                "answer": "Hi",
            },
        ),
        ('Use {braces} carefully. {"a": {"b": [1, 2]}} trailing', {"a": {"b": [1, 2]}}),
        ('[1, 2] then {"ok": true}', {"ok": True}),
    ],
)
def test_extracts_the_first_object_from_mixed_text(text: str, expected: dict[str, object]) -> None:
    assert extract_first_json_object(text) == expected


@pytest.mark.parametrize("text", ["", "no json here", '{"broken": ', "[1, 2, 3]"])
def test_returns_none_when_there_is_no_object(text: str) -> None:
    assert extract_first_json_object(text) is None


@pytest.mark.parametrize(
    "text",
    [
        # BUG-003-02: the model dropped the final brace of the brief reply
        '{"suggestedTitle": "Bakery assistant", "brief": {"goal": "Answer customers"}',
        '{"a": "text with } inside", "b": {"c": 1}',
    ],
)
def test_does_not_return_an_inner_object_of_an_unclosed_object(text: str) -> None:
    assert extract_first_json_object(text) is None
