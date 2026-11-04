"""Every limit of data-model.md, Section 5 has at least one failing case."""

from typing import Any

import pytest
from pydantic import ValidationError

from app.modules.agents.config_schema import AgentConfig
from tests.modules.agents.helpers import action, config, skill


def _errors(data: dict[str, Any]) -> list[tuple[str, str]]:
    with pytest.raises(ValidationError) as error:
        AgentConfig.model_validate(data)
    return [
        (".".join(str(part) for part in err["loc"]), str(err["msg"]))
        for err in error.value.errors()
    ]


def test_a_complete_configuration_is_valid() -> None:
    parsed = AgentConfig.model_validate(config(skills=[skill()]))

    assert parsed.to_json()["apiActions"][0]["mockResponse"] == {"slots": ["09:00", "14:30"]}
    assert parsed.to_json()["skills"][0]["whenToUse"].startswith("Questions")


def test_a_draft_may_have_empty_instructions() -> None:
    assert AgentConfig.model_validate(config(instructions="")).instructions == ""


@pytest.mark.parametrize(
    ("data", "field"),
    [
        (config(schemaVersion=2), "schemaVersion"),
        (config(name=""), "name"),
        (config(name="x" * 81), "name"),
        (config(instructions="x" * 8001), "instructions"),
        (config(sampleAnswers=[{"question": "q", "answer": "a"}] * 21), "sampleAnswers"),
        (
            config(sampleAnswers=[{"question": "q" * 1001, "answer": "a"}]),
            "sampleAnswers.0.question",
        ),
        (
            config(handoffRules=[{"key": "x", "condition": "c", "message": "m"}] * 11),
            "handoffRules",
        ),
        (config(apiActions=[action(key=f"a{i}") for i in range(11)]), "apiActions"),
        (config(skills=[skill(key=f"s{i}") for i in range(11)]), "skills"),
        (config(skills=[skill(whenToUse="")]), "skills.0.whenToUse"),
        (config(skills=[skill(whenToUse="x" * 501)]), "skills.0.whenToUse"),
        (
            config(skills=[skill(apiActions=[action(key=f"a{i}") for i in range(11)])]),
            "skills.0.apiActions",
        ),
        (config(unknown=True), "unknown"),
    ],
    ids=[
        "schema-version",
        "empty-name",
        "long-name",
        "long-instructions",
        "too-many-sample-answers",
        "long-sample-question",
        "too-many-handoff-rules",
        "too-many-actions",
        "too-many-skills",
        "empty-when-to-use",
        "long-when-to-use",
        "too-many-skill-actions",
        "unknown-field",
    ],
)
def test_limits(data: dict[str, Any], field: str) -> None:
    assert field in [path for path, _ in _errors(data)]


@pytest.mark.parametrize(
    "url",
    ["http://api.example.com/slots", "ftp://api.example.com", "https://", "/slots"],
)
def test_action_url_must_be_https(url: str) -> None:
    assert ("apiActions.0.url", "Value error, must be an absolute URL starting with https://") in (
        _errors(config(apiActions=[action(url=url)]))
    )


def test_mock_response_is_at_most_20_kb() -> None:
    within = action(mockResponse={"text": "x" * 20_000})
    over = action(mockResponse={"text": "x" * 20_481})

    AgentConfig.model_validate(config(apiActions=[within]))
    assert "apiActions.0.mockResponse" in [path for path, _ in _errors(config(apiActions=[over]))]


@pytest.mark.parametrize(
    ("data", "field"),
    [
        (
            config(handoffRules=[{"key": "same", "condition": "c", "message": "m"}] * 2),
            "handoffRules",
        ),
        (config(apiActions=[action(), action()]), "apiActions"),
        (config(skills=[skill(), skill()]), "skills"),
        (
            config(
                apiActions=[
                    action(parameters=[{"name": "d", "type": "string", "required": True}] * 2)
                ]
            ),
            "apiActions.0.parameters",
        ),
        (config(skills=[skill(apiActions=[action(), action()])]), "skills.0.apiActions"),
    ],
    ids=["handoff", "action", "skill", "parameter", "skill-action"],
)
def test_keys_are_unique(data: dict[str, Any], field: str) -> None:
    assert any(path == field and "duplicate" in msg for path, msg in _errors(data))


@pytest.mark.parametrize("key", ["Medical", "medical_advice", "-medical", "a" * 41])
def test_keys_are_lower_case_kebab_case(key: str) -> None:
    rules = [{"key": key, "condition": "c", "message": "m"}]
    assert "handoffRules.0.key" in [path for path, _ in _errors(config(handoffRules=rules))]


@pytest.mark.parametrize("parameter_type", ["integer", "object"])
def test_parameter_types_are_string_number_or_boolean(parameter_type: str) -> None:
    parameters = [{"name": "d", "type": parameter_type, "required": True}]
    paths = [path for path, _ in _errors(config(apiActions=[action(parameters=parameters)]))]
    assert "apiActions.0.parameters.0.type" in paths


def test_method_is_get_or_post() -> None:
    assert "apiActions.0.method" in [
        path for path, _ in _errors(config(apiActions=[action(method="DELETE")]))
    ]
