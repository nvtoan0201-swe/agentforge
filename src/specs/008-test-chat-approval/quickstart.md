# Quickstart: Test Chat and Approval

## Development
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Follow the [development setup](../../../docs/analysis-and-design/dev-setup.md). Use a local test database and `AI_MODE=fake`. In `src/backend`, run `uv run alembic upgrade head` and use a demo client and builder on a project with held escrow and a submitted agent version.

## Walkthrough
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

1. As the client, open Test Chat and start a session on the submitted version.
2. Ask a question with a known source and inspect the excerpt. Trigger a configured mock action and a handoff.
3. Request changes and verify the feedback appears in the notes. Submit the next version as the builder and verify the older session is read-only.
4. Approve as the client and verify the escrow is released and the sessions close. Verify the delivery handoff when 009 is present.

## Verification
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

From `src/backend`, run `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy app`, and `uv run pytest`. From `src/frontend`, run `npm run lint`, `npm test` and `npm run build`. Compare a 1440 px screenshot with the approved TestChat board after AF-77.
