"""Prompts of the two AI calls of `requests` (architecture.md, Section 5).

Every prompt starts with `task_header`, so the fake model knows which fixed answer to return. The
prompts ask for one JSON object, but the service validates the result before storing anything.
"""

from app.shared.ai import ChatMessage, task_header


def follow_up_messages(description: str) -> list[ChatMessage]:
    return [
        ChatMessage(
            "system",
            "\n".join(
                [
                    task_header("follow-up-questions"),
                    "You help a small business owner describe an AI agent project.",
                    "Read the need and ask two or three short follow-up questions about what is",
                    "missing: who will use the agent, which documents it should answer from, and",
                    "when a human should take over. Ask only questions whose answers change the",
                    "project brief. Write the questions in the same language as the client's need.",
                    'Reply with exactly one JSON object: {"questions": ["...", "..."]}.',
                    "Do not add explanations or Markdown fences.",
                ]
            ),
        ),
        ChatMessage("user", description),
    ]


def brief_messages(description: str, questions: list[str], answers: list[str]) -> list[ChatMessage]:
    question_block = "\n".join(
        f"Q: {question}\nA: {answer}" for question, answer in zip(questions, answers, strict=True)
    )
    return [
        ChatMessage(
            "system",
            "\n".join(
                [
                    task_header("brief"),
                    "You turn a small business owner's need into a clear project brief for an AI",
                    "agent builder. Write the title and the brief in the same language as the",
                    "client's need. The goal and scope must be actionable. requiredDocuments lists",
                    "the documents the client should provide. sampleQuestions lists one to twenty",
                    "questions the agent must answer. outOfScope lists work the agent should not",
                    "do.",
                    "Builders on this platform only configure AI agents that answer questions",
                    "from documents, call simple actions and hand over to a person. If the need",
                    "also asks for other software, such as a mobile app, a website or a payment",
                    "system, do not promise it: keep the title, goal, scope and requiredDocuments",
                    "about the agent only, and list that other work in outOfScope.",
                    "Reply with exactly one JSON object in this shape:",
                    '{"suggestedTitle": "short title", "brief": {"goal": "...",',
                    ' "requiredDocuments": ["..."], "sampleQuestions": ["..."],',
                    ' "scope": "...", "outOfScope": ["..."]}}.',
                    "Do not add explanations or Markdown fences.",
                ]
            ),
        ),
        ChatMessage(
            "user",
            (
                "Client's need:\n"
                f"{description}\n\n"
                "Follow-up questions and answers:\n"
                f"{question_block}"
            ),
        ),
    ]
