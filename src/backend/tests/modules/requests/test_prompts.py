from app.modules.requests.prompts import brief_messages


def test_brief_prompt_keeps_work_other_than_the_agent_out_of_scope() -> None:
    # BUG-003-03: a need that also asked for a mobile app got a brief promising the app
    system = brief_messages("Build an app and a chatbot.", ["Q?", "Q2?"], ["A", "A2"])[0].content

    assert "only configure AI agents" in system
    assert "mobile app" in system
    assert "list that other work in outOfScope" in system.replace("\n", " ")
