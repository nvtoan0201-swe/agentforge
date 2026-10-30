from app.shared.ai import task_header
from app.shared.ai.fake import (
    FAKE_BRIEF,
    FAKE_BRIEF_RESPONSE,
    FAKE_NO_KNOWLEDGE_ANSWER,
    FakeChatModel,
    FakeEmbedder,
)
from app.shared.ai.protocol import ACTION_RESULT_PREFIX, EMBEDDING_DIMENSIONS, ChatMessage


def _ask(task: str, *messages: ChatMessage) -> dict[str, object]:
    system = ChatMessage("system", f"{task_header(task)}\nInstructions.")  # type: ignore[arg-type]
    result = FakeChatModel().complete([system, *messages], response_format="json")
    assert result.data is not None
    return result.data


def test_follow_up_questions_are_three_fixed_questions() -> None:
    data = _ask("follow-up-questions", ChatMessage("user", "I need a clinic assistant."))

    questions = data["questions"]
    assert isinstance(questions, list) and len(questions) == 3


def test_brief_response_has_a_title_suggestion_and_every_brief_field() -> None:
    data = _ask("brief", ChatMessage("user", "Answers: ..."))

    assert data == FAKE_BRIEF_RESPONSE
    assert data["suggestedTitle"] == "Customer support assistant"
    assert data["brief"] == FAKE_BRIEF
    assert {"goal", "requiredDocuments", "sampleQuestions", "scope", "outOfScope"} <= set(
        FAKE_BRIEF
    )


def test_skill_routing_returns_null_or_the_marked_skill() -> None:
    assert _ask("skill-routing", ChatMessage("user", "Hello"))["skillKey"] is None
    marked = _ask("skill-routing", ChatMessage("user", "Price? [skill:billing]"))
    assert marked["skillKey"] == "billing"


def test_agent_answer_uses_the_first_knowledge_chunk() -> None:
    knowledge = ChatMessage("system", "Knowledge:\n[K1] Open 8:00-17:00.\n[K2] Closed Sunday.")

    data = _ask("agent-answer", knowledge, ChatMessage("user", "When are you open?"))

    assert data["type"] == "answer"
    assert data["usedChunks"] == ["K1"]
    assert "Open 8:00-17:00." in str(data["answer"])
    assert data["handoffKey"] is None


def test_agent_answer_without_knowledge_says_so() -> None:
    data = _ask("agent-answer", ChatMessage("user", "When are you open?"))

    assert data == {
        "type": "answer",
        "answer": FAKE_NO_KNOWLEDGE_ANSWER,
        "usedChunks": [],
        "handoffKey": None,
    }


def test_agent_requests_the_marked_action_then_answers_with_its_result() -> None:
    question = ChatMessage("user", "Any free slot tomorrow? [action:check-slots]")

    first = _ask("agent-answer", question)
    second = _ask(
        "agent-answer",
        question,
        ChatMessage("assistant", '{"type": "action", "actionKey": "check-slots"}'),
        ChatMessage("user", f'{ACTION_RESULT_PREFIX} check-slots: {{"slots": ["09:00"]}}'),
    )

    assert first == {"type": "action", "actionKey": "check-slots", "parameters": {}}
    assert second["type"] == "answer"


def test_agent_answer_names_the_marked_handoff_rule() -> None:
    data = _ask("agent-answer", ChatMessage("user", "Diagnose me [handoff:medical-advice]"))

    assert data["handoffKey"] == "medical-advice"


def test_text_mode_returns_fixed_text() -> None:
    result = FakeChatModel().complete([ChatMessage("user", "Hi")])

    assert result.data is None
    assert result.content


def test_fake_embedder_is_deterministic_and_has_384_dimensions() -> None:
    first, second, other = FakeEmbedder().embed(["a", "a", "b"])

    assert len(first) == EMBEDDING_DIMENSIONS
    assert first == second
    assert first != other
